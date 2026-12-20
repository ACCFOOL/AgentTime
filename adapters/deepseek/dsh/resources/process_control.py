"""Fixture process-tree stop/resume, not a cgroup or adversarial safety proof.

Runs in the exact task container. Resume identities are kept on the host.
Reparented/detached processes are NOT covered; production stays blocked.
"""

import json
import os
import signal
import sys
import time
from pathlib import Path

BINARY = "/opt/lhtb-dsh/deepseek-harness-sdk-runtime-linux-x64"


def identity(pid):
    try:
        # comm may contain spaces or parentheses; split after its final ')'.
        fields = (
            (Path("/proc") / str(pid) / "stat").read_text().rsplit(")", 1)[1].split()
        )
        return {
            "pid": pid,
            "start": fields[19],
            "ppid": int(fields[1]),
            "state": fields[0],
        }
    except FileNotFoundError:
        return None


def signal_same(record, sig):
    current = identity(record["pid"])
    if current is None:
        return
    if current["start"] != record["start"]:
        raise RuntimeError("PID identity changed; refusing signal")
    try:
        os.kill(record["pid"], sig)
    except ProcessLookupError:
        pass


def freeze():
    marked = {}
    for entry in Path("/proc").iterdir():
        if not entry.name.isdigit():
            continue
        try:
            target = os.readlink(entry / "exe")
        except FileNotFoundError:
            continue
        except PermissionError:
            # A task may have a root-owned referee alongside the non-root SDK.
            # Ignore only other users' unreadable executable links. An opaque
            # process owned by the runtime user is still an unsafe condition.
            try:
                owner = entry.stat().st_uid
            except FileNotFoundError:
                continue
            if owner == os.geteuid():
                raise
            continue
        if target == BINARY:
            record = identity(int(entry.name))
            if record:
                signal_same(record, signal.SIGSTOP)
                marked[record["pid"]] = record
    if not marked:
        raise RuntimeError("Runtime root absent; cannot establish stop safety")
    while True:
        added = False
        for entry in Path("/proc").iterdir():
            if not entry.name.isdigit() or int(entry.name) in marked:
                continue
            record = identity(int(entry.name))
            if record and record["ppid"] in marked:
                signal_same(record, signal.SIGSTOP)
                marked[record["pid"]] = record
                added = True
        if not added:
            break
    for record in marked.values():
        deadline = time.monotonic() + 0.2
        while True:
            current = identity(record["pid"])
            if current is None:
                break
            if current["start"] != record["start"]:
                raise RuntimeError("Process identity changed during stop")
            if current["state"] in ("T", "t", "Z"):
                break
            if time.monotonic() >= deadline:
                raise RuntimeError("Process has not stopped")
            time.sleep(0.002)
    return list(marked.values())


def main():
    if sys.argv[1] == "freeze":
        print(json.dumps(freeze()))
    elif sys.argv[1] in ("resume", "terminate"):
        sig = signal.SIGCONT if sys.argv[1] == "resume" else signal.SIGKILL
        for record in reversed(json.loads(sys.argv[2])):
            signal_same(record, sig)
        print("[]")
    else:
        raise ValueError("Unknown process action")


if __name__ == "__main__":
    main()
