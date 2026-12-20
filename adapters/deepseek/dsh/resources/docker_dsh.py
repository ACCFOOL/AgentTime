"""Exec only the pinned runtime inside one offline task container."""

import json
import os
import re
import subprocess
import sys

# boundary.py is copied beside this host wrapper at setup.
from boundary import check_container  # ty: ignore[unresolved-import]


def main():
    container = os.environ["LHTB_DSH_CONTAINER"]
    user = os.environ["LHTB_DSH_USER"]
    if not re.fullmatch(r"[a-f0-9]{64}", container):
        raise ValueError("Expected exact container ID")
    if not re.fullmatch(r"[a-zA-Z0-9_-]+(?::[a-zA-Z0-9_-]+)?", user):
        raise ValueError("Invalid container user")
    info = json.loads(subprocess.check_output(["docker", "inspect", container]))[0]
    check_container(info)
    if sys.argv[1:] != ["--profile", "sdk", "--patch", "/opt/lhtb-dsh/lhtb.patch.yml"]:
        raise ValueError("Unexpected runtime arguments")
    if os.environ.get("DSH_HOME") != "/logs/agent/dsh-home":
        raise ValueError("Unexpected session storage")
    args = [
        "docker",
        "exec",
        "-i",
        "--user",
        user,
        "--workdir",
        os.environ["LHTB_DSH_WORKDIR"],
    ]
    for key in ("DSH_HOME", "DEEPSEEK_API_KEY", "DEEPSEEK_BASE_URL"):
        if key in os.environ:
            args += ["-e", key]
    args += [
        "-e",
        "DSH_PERMISSION_MODE=danger-full-access",
        "-e",
        "DSH_TELEMETRY_MODE=OFF",
        container,
        "/opt/lhtb-dsh/deepseek-harness-sdk-runtime-linux-x64",
        *sys.argv[1:],
    ]
    os.execvp(args[0], args)


if __name__ == "__main__":
    main()
