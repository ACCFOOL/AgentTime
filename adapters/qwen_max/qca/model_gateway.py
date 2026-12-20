"""Host-only, fixed DeepSeek API relay over a per-trial Unix socket.

No TCP listener, CONNECT, arbitrary URL, redirect following or Agent API key.
The task container stays on its existing internal Docker network.
"""

import http.client
import json
import os
import socketserver
import ssl
import stat
import threading
import time
from pathlib import Path

CREDENTIALS = Path("/opt/lhtb-config/qwen-code/credentials.json")
MODEL = "qwen3.8-max-0902"
MAX_BODY = 32 * 1024 * 1024


def load_key(path=CREDENTIALS):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
    with os.fdopen(fd) as handle:
        info = os.fstat(handle.fileno())
        if (
            not stat.S_ISREG(info.st_mode)
            or info.st_uid != 0
            or stat.S_IMODE(info.st_mode) != 0o600
        ):
            raise RuntimeError("Credential file must be regular, root owned, mode 0600")
        key = json.load(handle).get("api_key")
    if not isinstance(key, str) or not key or any(c.isspace() for c in key):
        raise RuntimeError("Missing or malformed API key")
    return key


def validate_request(method, path, body):
    if method != "POST" or path not in ("/chat/completions", "/v1/chat/completions"):
        raise ValueError("Only the selected chat-completions endpoint is permitted")
    data = json.loads(body)
    if not isinstance(data, dict) or data.get("model") != MODEL:
        raise ValueError("Only qwen3.8-max-0902 is permitted")
    if not isinstance(data.get("messages"), list) or not data["messages"]:
        raise ValueError("Messages required")

    # Do not let a model API fetch arbitrary external image/file URLs for Agent.
    def check(value):
        if isinstance(value, dict):
            for key, item in value.items():
                if (
                    key in ("url", "image_url", "file_url")
                    and isinstance(item, str)
                    and not item.startswith("data:")
                ):
                    raise ValueError("Remote content URLs are not permitted")
                check(item)
        elif isinstance(value, list):
            for item in value:
                check(item)

    check(data["messages"])
    return data


class RelayServer(socketserver.ThreadingMixIn, socketserver.UnixStreamServer):
    daemon_threads = True
    block_on_close = False

    def __init__(self, logs_dir, credentials=CREDENTIALS, budget_audit=None):
        from http.server import BaseHTTPRequestHandler

        self.credentials = credentials
        self.closed = False
        self.suspended = False
        self.counters = {"accepted": 0, "blocked": 0, "upstream_errors": 0}
        self._lock = threading.Lock()
        self._upstream = set()
        self._budget_notice = None
        self._budget_audit = budget_audit
        self.socket_path = Path(logs_dir) / "model-channel.sock"
        if self.socket_path.exists() or self.socket_path.is_symlink():
            raise RuntimeError("Refusing to replace model socket")
        owner = self

        class Handler(BaseHTTPRequestHandler):
            protocol_version = "HTTP/1.0"

            def log_message(self, format, *args):
                pass  # Never log request bodies, auth headers or provider errors.

            def reject(self, code, message):
                data = json.dumps({"error": {"message": message}}).encode()
                self.send_response(code)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)

            def do_GET(self):
                owner.counters["blocked"] += 1
                self.reject(403, "Model endpoint only")

            do_CONNECT = do_GET
            do_PUT = do_GET
            do_DELETE = do_GET
            do_OPTIONS = do_GET

            def do_POST(self):
                self.connection.settimeout(30)
                upstream = None
                responded = False
                try:
                    if self.headers.get("Transfer-Encoding"):
                        raise ValueError("Chunked requests are not supported")
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= MAX_BODY:
                        raise ValueError("Invalid request size")
                    body = self.rfile.read(size)
                    if len(body) != size:
                        raise ValueError("Truncated request")
                    data = validate_request("POST", self.path, body)
                    with owner._lock:
                        if owner.closed or owner.suspended:
                            raise ValueError("Session channel closed")
                    key = load_key(owner.credentials)
                    upstream = http.client.HTTPSConnection(
                        "dashscope.aliyuncs.com",
                        443,
                        timeout=180,
                        context=ssl.create_default_context(),
                    )
                    with owner._lock:
                        if owner.closed or owner.suspended:
                            raise ValueError("Session channel paused")
                        owner._upstream.add(upstream)
                        notice = owner._budget_notice
                        if notice:
                            messages = data["messages"]
                            if messages[0].get("role") == "system" and isinstance(
                                messages[0].get("content"), str
                            ):
                                messages[0] = {
                                    **messages[0],
                                    "content": messages[0]["content"]
                                    + "\n\n"
                                    + notice["text"],
                                }
                            else:
                                messages.insert(
                                    0, {"role": "system", "content": notice["text"]}
                                )
                            body = json.dumps(data, ensure_ascii=False).encode()
                    # Caller headers, Host and Authorization are NOT forwarded.
                    upstream.request(
                        "POST",
                        "/compatible-mode/v1/chat/completions",
                        body=body,
                        headers={
                            "Content-Type": "application/json",
                            "Authorization": "Bearer " + key,
                            "Accept": "text/event-stream, application/json",
                            "Connection": "close",
                        },
                    )
                    response = upstream.getresponse()
                    if notice:
                        owner.record_budget_delivery(response.status)
                    owner.counters["accepted"] += 1
                    if response.status != 200:
                        owner.counters["upstream_errors"] += 1
                        # No raw provider error body: it may echo authentication data.
                        self.reject(
                            response.status if response.status >= 400 else 502,
                            "Model upstream returned HTTP " + str(response.status),
                        )
                        return
                    self.send_response(200)
                    self.send_header(
                        "Content-Type",
                        response.getheader("Content-Type", "application/json"),
                    )
                    self.send_header("Connection", "close")
                    self.end_headers()
                    responded = True
                    while chunk := response.read1(65536):
                        self.wfile.write(chunk)
                        self.wfile.flush()
                except (ValueError, json.JSONDecodeError):
                    owner.counters["blocked"] += 1
                    if not responded:
                        self.reject(403, "Request rejected by model-only policy")
                except (OSError, RuntimeError, http.client.HTTPException):
                    owner.counters["upstream_errors"] += 1
                    if not responded:
                        self.reject(
                            503, "Model channel unavailable; check host configuration"
                        )
                finally:
                    if upstream:
                        upstream.close()
                        with owner._lock:
                            owner._upstream.discard(upstream)

        # AF_UNIX paths are limited to 108 bytes; /proc/self/fd keeps the host
        # binding short even when the trial directory has a long name.
        fd = os.open(logs_dir, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
        try:
            super().__init__(f"/proc/self/fd/{fd}/model-channel.sock", Handler)
        finally:
            os.close(fd)
        self.socket_path.chmod(0o666)  # only within this task's existing logs mount
        self.thread = threading.Thread(target=self.serve_forever, daemon=True)
        self.thread.start()

    def update_budget(self, record):
        with self._lock:
            if self.closed or self.suspended or self._budget_notice is not None:
                raise RuntimeError(
                    "Budget update requires an active, unchanged channel"
                )
            if self._budget_audit is None:
                raise RuntimeError("Budget update requires host-owned evidence")
            self._budget_notice = dict(record)

    def record_budget_delivery(self, status):
        with self._lock:
            if self._budget_audit is None or self._budget_notice is None:
                raise RuntimeError("Missing budget notification evidence")
            with Path(self._budget_audit).open("a") as stream:
                stream.write(
                    json.dumps(
                        {
                            "event": "budget_notice_model_request",
                            "upstream_status": status,
                            "unix_sec": time.time(),
                            "text": self._budget_notice["text"],
                        }
                    )
                    + "\n"
                )

    def stop(self):
        with self._lock:
            self.closed = True
            connections = list(self._upstream)
        for connection in connections:
            connection.close()
        self.shutdown()
        self.server_close()
        self.thread.join(timeout=2)
        self.socket_path.unlink(missing_ok=True)

    def suspend(self):
        with self._lock:
            self.suspended = True
            connections = list(self._upstream)
        for connection in connections:
            connection.close()

    def resume(self):
        with self._lock:
            if self.closed:
                raise RuntimeError("Model channel closed")
            self.suspended = False
