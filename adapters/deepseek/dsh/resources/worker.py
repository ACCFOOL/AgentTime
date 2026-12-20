"""Persistent SDK bridge; runs in a dedicated SDK Python, not Harbor Python."""

import importlib.metadata
import json
import os
import sys
import time
from pathlib import Path


def emit(kind, **payload):
    print(
        json.dumps(dict(kind=kind, observed_unix_sec=time.time(), **payload)),
        flush=True,
    )


def main():
    if importlib.metadata.version("deepseek-harness-sdk") != "0.1.5rc1":
        raise RuntimeError("Unaccepted SDK version")
    # Deliberately optional dependency, installed only in the SDK virtualenv.
    from deepseek_harness import DeepSeekHarness  # ty: ignore[unresolved-import]

    request = json.loads(sys.stdin.readline())
    with DeepSeekHarness(
        provider="deepseek-official",
        model="deepseek-v4-pro",
        cwd=request["cwd"],
        runtime_cwd=str(Path(os.environ["LHTB_DSH_WRAPPER"]).parent),
        dsh_bin=os.environ["LHTB_DSH_WRAPPER"],
        dsh_home="/logs/agent/dsh-home",
        profile="sdk",
        patches=("/opt/lhtb-dsh/lhtb.patch.yml",),
        initialize_timeout_seconds=30,
        shutdown_timeout_seconds=5,
    ) as harness:
        session_id = request["session_id"]
        while True:
            if request["session_id"] != session_id:
                raise RuntimeError("Session identity changed")
            result = harness.run(
                request["instruction"],
                session_id=session_id,
                on_notification=lambda n: emit(
                    "notification", method=n.method, payload=n.payload
                ),
            )
            emit(
                "result",
                session_id=result.session_id,
                final_response=result.final_response,
                finish_reason=result.finish_reason,
            )
            line = sys.stdin.readline()
            if not line:
                break
            request = json.loads(line)


if __name__ == "__main__":
    main()
