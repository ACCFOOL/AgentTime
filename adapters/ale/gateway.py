"""Host-only Qwen gateway: one Unix socket, fixed HTTPS upstream, no key in guest."""

import http.client
import json
import os
import socket
import socketserver
import ssl
import threading
import time
from http.server import BaseHTTPRequestHandler
from pathlib import Path

from setup_credentials import load_key, load_config

MODEL = "qwen3.8-flash"
MAX_BODY = 32 * 1024 * 1024
MODEL_PATHS = ("/chat/completions", "/v1/chat/completions")
OFFLINE_NOTICE = (
    "Network access denied: this task environment is offline. "
    "External internet access is disabled. "
    "Use the files, tools, and dependencies already available locally. "
    "Do not retry this external network request."
)


class ExternalNetworkDenied(ValueError):
    """An external endpoint/search/fetch is forbidden by the offline policy."""


def reject_endpoint(method, path):
    if method == 'CONNECT' or path not in MODEL_PATHS:
        raise ExternalNetworkDenied(OFFLINE_NOTICE)
    if method != 'POST':
        raise ValueError('model endpoint requires POST')

def safe_upstream_error(raw, secret):
    try:
        data = json.loads(raw)
        error = data.get('error', data)
        if not isinstance(error, dict):
            return {'code': 'unstructured_error'}
        return {k: str(error[k]).replace(secret, '[REDACTED]')[:1000]
                for k in ('code', 'type', 'message') if k in error}
    except (ValueError, AttributeError):
        return {'code': 'non_json_error'}


def validate_request(method, path, body):
    reject_endpoint(method, path)
    data = json.loads(body)
    if not isinstance(data, dict) or data.get("model") != MODEL:
        raise ValueError("selected model only")
    if not isinstance(data.get("messages"), list) or not data["messages"]:
        raise ValueError("messages required")
    if data.get('enable_search') or data.get('search_options'):
        raise ExternalNetworkDenied(OFFLINE_NOTICE)
    tools = data.get("tools", [])
    if not isinstance(tools, list) or any(
        not isinstance(t, dict) or t.get("type") != "function" for t in tools
    ):
        raise ValueError("function tools only")

    def check(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key in {"url", "image_url", "file_url"}
                    and isinstance(item, str)
                    and not item.startswith("data:")
                ):
                    raise ExternalNetworkDenied(OFFLINE_NOTICE)
                check(item)
        elif isinstance(value, list):
            for item in value:
                check(item)

    check(data)
    return data


class Gateway(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True
    block_on_close = False

    def __init__(
        self,
        directory: Path,
        credentials: Path,
        *,
        probe_token_cap=None,
        quota_stop_file=None,
    ):
        if directory.is_symlink() or directory.exists():
            raise ValueError("fresh gateway directory required")
        load_key(credentials)  # Fail before VM boot; key stays on host.
        directory.mkdir(mode=0o700)
        self.path = directory / "model.sock"
        self.credentials = credentials
        self.closed = False
        self.probe_token_cap = probe_token_cap
        self.quota_stop_file = quota_stop_file
        self.counters = {"forwarded": 0, "blocked": 0, "upstream_errors": 0}
        self.slots = threading.BoundedSemaphore(16)
        self.active = set()
        self.lock = threading.Lock()
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, *_args):
                pass

            def reply(self, code, message):
                body = json.dumps({"error": {"message": message}}).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def do_GET(self):
                owner.counters["blocked"] += 1
                try:
                    reject_endpoint(self.command, self.path)
                except ExternalNetworkDenied:
                    self.reply(403, OFFLINE_NOTICE)
                except ValueError:
                    self.reply(403, "Model endpoint only")

            do_CONNECT = do_GET
            do_PUT = do_GET
            do_DELETE = do_GET
            do_OPTIONS = do_GET
            do_HEAD = do_GET
            do_PATCH = do_GET

            def do_POST(self):
                upstream = None
                responded = False
                self.connection.settimeout(30)
                try:
                    if owner.closed or self.headers.get("Transfer-Encoding"):
                        raise ValueError("channel unavailable")
                    lengths = self.headers.get_all("Content-Length", [])
                    if len(lengths) != 1:
                        raise ValueError("one content length required")
                    size = int(lengths[0])
                    if not 0 < size <= MAX_BODY:
                        raise ValueError("invalid body size")
                    body = self.rfile.read(size)
                    if len(body) != size:
                        raise ValueError("incomplete body")
                    data = validate_request("POST", self.path, body)
                    if owner.probe_token_cap is not None:
                        # Only offline/small smoke probes use this cap, never formal trials.
                        data["max_tokens"] = min(
                            data.get("max_tokens", owner.probe_token_cap),
                            owner.probe_token_cap,
                        )
                        body = json.dumps(data).encode()
                    key = load_key(owner.credentials)
                    upstream_config = load_config(owner.credentials)
                    upstream = http.client.HTTPSConnection(
                        upstream_config['host'],
                        443,
                        timeout=180,
                        context=ssl.create_default_context(),
                    )
                    with owner.lock:
                        if owner.closed:
                            raise ValueError("channel closed")
                        owner.active.add(upstream)
                    upstream.request(
                        "POST",
                        "/compatible-mode/v1/chat/completions",
                        body=body,
                        headers={
                            "Authorization": "Bearer " + key,
                            "Content-Type": "application/json",
                            "Connection": "close",
                        },
                    )
                    response = upstream.getresponse()
                    if response.status != 200:
                        owner.counters["upstream_errors"] += 1
                        diagnostic = safe_upstream_error(response.read(16384), key)
                        with owner.lock:
                            with (owner.path.parent / 'upstream-errors.jsonl').open('a') as log:
                                json.dump({'at':time.time(), 'http_status':response.status,
                                           'error':diagnostic,
                                           'request_parameters':{k:data.get(k) for k in ('model','max_tokens','stream','enable_thinking')},
                                           'message_count':len(data['messages'])}, log)
                                log.write('\n')
                        del key
                        if response.status == 402 and owner.quota_stop_file is not None:
                            try:
                                with owner.quota_stop_file.open("x") as marker:
                                    json.dump(
                                        {
                                            "reason": "model_balance_exhausted",
                                            "http_status": 402,
                                        },
                                        marker,
                                    )
                                    marker.flush()
                                    os.fsync(marker.fileno())
                            except FileExistsError:
                                pass
                        self.reply(
                            response.status if response.status >= 400 else 502,
                            "Model upstream unavailable",
                        )
                        return
                    del key
                    owner.counters["forwarded"] += 1
                    self.send_response(200)
                    self.send_header(
                        "Content-Type",
                        "text/event-stream"
                        if data.get("stream")
                        else "application/json",
                    )
                    self.end_headers()
                    responded = True
                    while chunk := response.read1(65536):
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except ExternalNetworkDenied:
                    owner.counters["blocked"] += 1
                    if not responded:
                        self.reply(403, OFFLINE_NOTICE)
                except (ValueError, TypeError, RecursionError):
                    owner.counters["blocked"] += 1
                    if not responded:
                        self.reply(403, "Request rejected by model-only policy")
                except (OSError, http.client.HTTPException):
                    owner.counters["upstream_errors"] += 1
                    if not responded:
                        self.reply(503, "Model channel unavailable")
                finally:
                    if upstream:
                        upstream.close()
                        with owner.lock:
                            owner.active.discard(upstream)

        fd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            super().__init__(f"/proc/self/fd/{fd}/model.sock", Handler)
        finally:
            os.close(fd)
        self.path.chmod(0o600)
        self.thread = threading.Thread(target=self.serve_forever, daemon=True)
        self.thread.start()

    def process_request(self, request, client_address):
        if not self.slots.acquire(blocking=False):
            self.shutdown_request(request)
            return
        super().process_request(request, client_address)

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self.slots.release()

    def handle_error(self, request, client_address):
        self.counters["upstream_errors"] += 1  # No exception/body/header logging.

    def stop(self):
        with self.lock:
            self.closed = True
            active = list(self.active)
        for upstream in active:
            if upstream.sock:
                try:
                    upstream.sock.shutdown(socket.SHUT_RDWR)
                except OSError:
                    pass
            upstream.close()
        self.shutdown()
        self.server_close()
        self.thread.join(timeout=5)
        self.path.unlink(missing_ok=True)
