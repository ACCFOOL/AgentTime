"""Synthetic local API fixture for the real CLI; no provider or benchmark scoring."""

import http.server
import json
import subprocess
import threading
import time
from pathlib import Path

REQUESTS = []


class Handler(http.server.BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_POST(self):
        data = json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        REQUESTS.append(data)
        tools = [x["function"]["name"] for x in data.get("tools", [])]
        shell = next((n for n in tools if n in ("run_shell_command", "shell")), None)
        if shell and not any(x.get("role") == "tool" for x in data["messages"]):
            delta = {
                "role": "assistant",
                "content": None,
                "tool_calls": [
                    {
                        "index": 0,
                        "id": "fixture-call-1",
                        "type": "function",
                        "function": {
                            "name": shell,
                            "arguments": json.dumps(
                                {
                                    "command": "printf 'QWEN_FIXTURE_OK\\n' > /workspace/qwen_fixture.txt",
                                    "description": "Write the synthetic fixture file",
                                }
                            ),
                        },
                    }
                ],
            }
            reason = "tool_calls"
        else:
            delta = {"role": "assistant", "content": "QWEN_FIXTURE_OK"}
            reason = "stop"
        self.send_response(200)
        self.send_header(
            "Content-Type",
            "text/event-stream" if data.get("stream") else "application/json",
        )
        self.end_headers()
        base = {
            "id": "fixture-response",
            "object": "chat.completion.chunk",
            "created": int(time.time()),
            "model": data["model"],
        }
        if data.get("stream"):
            for choices in [
                [{"index": 0, "delta": delta, "finish_reason": None}],
                [{"index": 0, "delta": {}, "finish_reason": reason}],
            ]:
                self.wfile.write(
                    (
                        "data: " + json.dumps({**base, "choices": choices}) + "\n\n"
                    ).encode()
                )
            self.wfile.write(b"data: [DONE]\n\n")
        else:
            self.wfile.write(
                json.dumps(
                    {
                        **base,
                        "object": "chat.completion",
                        "choices": [
                            {"index": 0, "message": delta, "finish_reason": reason}
                        ],
                    }
                ).encode()
            )


def main():
    root = "/opt/lhtb-qca"
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 18765), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    proc = subprocess.Popen(
        ["python3", root + "/supervisor.py"],
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    proc.stdin.write(
        json.dumps(
            {
                "model": "qwen3.8-max-0902",
                "prompt": "Use the shell tool to write QWEN_FIXTURE_OK into /workspace/qwen_fixture.txt, then finish with QWEN_FIXTURE_OK.",
            }
        )
        + "\n"
    )
    proc.stdin.close()
    events = []
    identity = None
    exit_event = None
    for line in proc.stdout:
        event = json.loads(line)
        events.append(event)
        if event.get("kind") == "qwen_supervisor_start":
            identity = {"pid": event["pid"], "start": event["start"]}
        if event.get("kind") == "qwen_supervisor_exit":
            exit_event = event
            break
    result = subprocess.run(
        ["python3", root + "/process_control.py", "freeze", json.dumps(identity)],
        capture_output=True,
        text=True,
        check=True,
    )
    frozen = json.loads(result.stdout)
    subprocess.run(
        ["python3", root + "/process_control.py", "terminate", json.dumps(frozen)],
        check=True,
        capture_output=True,
    )
    proc.wait(timeout=5)
    Path("/logs/agent/qwen-fixture-stream.jsonl").write_text(
        "".join(json.dumps(e) + "\n" for e in events)
    )
    Path("/logs/agent/qwen-fixture-request-shapes.json").write_text(
        json.dumps(
            [
                {
                    "model": r["model"],
                    "roles": [m["role"] for m in r["messages"]],
                    "tools": [t["function"]["name"] for t in r.get("tools", [])],
                }
                for r in REQUESTS
            ],
            indent=2,
        )
    )
    evidence = {
        "fixture_only": True,
        "external_api_called": False,
        "cli_returncode": exit_event["returncode"],
        "file_written": Path("/workspace/qwen_fixture.txt").read_text().strip()
        == "QWEN_FIXTURE_OK"
        if Path("/workspace/qwen_fixture.txt").exists()
        else False,
        "result_success": any(
            e.get("type") == "result" and e.get("subtype") == "success" for e in events
        ),
        "model_requests": len(REQUESTS),
        "process_tree_stopped": bool(frozen),
    }
    print(json.dumps(evidence))
    server.shutdown()
    if (
        not all(
            evidence[k]
            for k in ("file_written", "result_success", "process_tree_stopped")
        )
        or evidence["cli_returncode"]
    ):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
