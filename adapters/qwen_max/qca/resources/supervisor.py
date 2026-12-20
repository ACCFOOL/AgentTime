"""Run the official CLI, preserving a live root for process-tree quiescence."""

import json
import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = "/opt/lhtb-qca"


def main():
    request = json.loads(sys.stdin.readline())
    if request["model"] != "qwen3.8-max-0902":
        raise ValueError("Unexpected model")
    start = Path("/proc/self/stat").read_text().rsplit(")", 1)[1].split()[19]
    print(
        json.dumps(
            {"kind": "qwen_supervisor_start", "pid": os.getpid(), "start": start}
        ),
        flush=True,
    )
    home = Path("/logs/agent/qwen-home")
    (home / ".qwen").mkdir(parents=True, exist_ok=True)
    (home / ".qwen/settings.json").write_text(
        json.dumps(
            {
                "security": {"auth": {"selectedType": "openai"}},
                "model": {"name": request["model"]},
                "telemetry": {"enabled": False},
            }
        )
    )
    env = dict(
        os.environ,
        HOME=str(home),
        PATH=ROOT + "/node/bin:" + os.environ.get("PATH", "/usr/bin:/bin"),
        OPENAI_API_KEY="task-local-relay-placeholder",
        OPENAI_BASE_URL="http://127.0.0.1:18765/v1",
        OPENAI_MODEL=request["model"],
        NO_PROXY="127.0.0.1,localhost",
        no_proxy="127.0.0.1,localhost",
        QWEN_CODE_TELEMETRY_ENABLED="false",
    )
    cmd = [
        ROOT + "/node/bin/node",
        ROOT + "/qwen/node_modules/@qwen-code/qwen-code/cli-entry.js",
        "--yolo",
        "--output-format",
        "stream-json",
        "--model",
        request["model"],
        "--prompt",
        request["prompt"],
    ]
    with open("/logs/agent/qwen-cli.stderr", "xb") as err:
        proc = subprocess.Popen(
            cmd, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=err, env=env
        )
        for line in proc.stdout:
            sys.stdout.buffer.write(line)
            sys.stdout.buffer.flush()
        code = proc.wait()
    print(json.dumps({"kind": "qwen_supervisor_exit", "returncode": code}), flush=True)
    # Harbor freezes this root and any remaining descendant tools before grading.
    while True:
        time.sleep(3600)


if __name__ == "__main__":
    main()
