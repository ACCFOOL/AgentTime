"""Frozen 3600 -> 2700 at 1800 active seconds, independent of model latency."""
import hashlib
import json
import math
import socket
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

PLAN = {"initial_sec": 3600, "trigger_sec": 1800, "final_sec": 2700}


def notice_text(initial=3600, final=2700):
    return (
        "TIME BUDGET UPDATE:\n"
        f"Your total active working-time budget has changed from {initial:g} to {final:g} seconds.\n"
        "Use .ale/time_budget.py to check your current remaining active working time.\n"
        "All other task and submission rules remain unchanged."
    )


def validate(plan, budget, *, formal=True):
    if not isinstance(plan, dict) or set(plan) != set(PLAN):
        raise ValueError("Invalid dynamic budget plan")
    if any(isinstance(v, bool) or not isinstance(v, (float, int)) or not math.isfinite(v) for v in plan.values()):
        raise ValueError("Invalid dynamic budget values")
    if not 0 < plan['trigger_sec'] < plan['final_sec'] < plan['initial_sec'] == budget:
        raise ValueError("Invalid dynamic budget order")
    if formal and plan != PLAN:
        raise ValueError("Only approved 3600 -> 2700 at 1800 is supported")


def atomic_json(path, data):
    temp = path.with_name(path.name + '.pending')
    temp.write_text(json.dumps(data, indent=2), encoding='utf-8')
    temp.replace(path)


def injected_payload(body, notice):
    """Each request gets one neutral notice; never queue a new SDK turn."""
    data = json.loads(body)
    if not isinstance(data.get('messages'), list):
        raise ValueError('Model request has no messages')
    data['messages'].append({'role': 'user', 'content': notice['text']})
    return json.dumps(data, ensure_ascii=False).encode('utf-8')


def dynamic_bridge(address, *, notice_path, audit_path, unix_path=None, tcp_target=None):
    """Guest-loopback proxy; retain fixed upstream, no new egress or auth access."""
    if (unix_path is None) == (tcp_target is None):
        raise ValueError('One fixed upstream required')
    lock = threading.Lock()

    def audit(value):
        with lock, audit_path.open('a', encoding='utf-8') as stream:
            stream.write(json.dumps(value) + '\n')

    class Handler(BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.0'

        def log_message(self, *args):
            pass

        def do_POST(self):
            upstream = None
            try:
                if self.path not in ('/chat/completions', '/v1/chat/completions'):
                    self.send_error(403); return
                if self.headers.get('Transfer-Encoding'):
                    self.send_error(400); return
                size = int(self.headers.get('Content-Length', '0'))
                if not 0 < size <= 64 * 1024 * 1024:
                    self.send_error(413); return
                self.connection.settimeout(180)
                body = self.rfile.read(size)
                if len(body) != size:
                    raise ValueError('Incomplete model request')
                record = None
                if notice_path.exists():
                    notice = json.loads(notice_path.read_text(encoding='utf-8'))
                    body = injected_payload(body, notice)
                    record = {
                        'event': 'budget_notice_request_sent',
                        'at': time.time(),
                        'notice_sha256': hashlib.sha256(notice['text'].encode()).hexdigest(),
                        'effective_request_sha256': hashlib.sha256(body).hexdigest(),
                        'role': 'user',
                        'text': notice['text'],
                    }
                upstream = socket.socket(socket.AF_UNIX if unix_path else socket.AF_INET, socket.SOCK_STREAM)
                upstream.settimeout(180)
                upstream.connect(unix_path if unix_path else tcp_target)
                headers = [f'POST {self.path} HTTP/1.1', 'Host: fixed-model-channel',
                           'Content-Type: application/json', f'Content-Length: {len(body)}', 'Connection: close']
                # The placeholder bearer is not a real credential; host gateway owns auth.
                auth = self.headers.get('Authorization')
                if auth:
                    headers.append('Authorization: ' + auth)
                upstream.sendall(('\r\n'.join(headers) + '\r\n\r\n').encode() + body)
                if record:
                    audit(record)
                # Preserve SSE and upstream status without buffering a model response.
                first = b''
                while b'\r\n' not in first and len(first) < 8192:
                    chunk = upstream.recv(8192)
                    if not chunk: break
                    first += chunk
                if record:
                    status_line = first.split(b'\r\n', 1)[0].decode('ascii', errors='replace')
                    audit({**record, 'event':'budget_notice_upstream_response', 'at': time.time(), 'status_line':status_line})
                self.connection.sendall(first)
                while chunk := upstream.recv(65536):
                    self.connection.sendall(chunk)
            except Exception as exc:
                audit({'event':'dynamic_bridge_error','at':time.time(),'error_type':type(exc).__name__})
                self.close_connection = True
            finally:
                if upstream is not None:
                    upstream.close()
                self.close_connection = True

    class Server(ThreadingHTTPServer):
        daemon_threads = True

    return Server(address, Handler)
