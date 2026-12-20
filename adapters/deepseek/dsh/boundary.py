"""Accept only a task container on its single, internal experiment network."""

import json
import subprocess


def check_container(info):
    if not info["State"]["Running"] or info["HostConfig"].get("Privileged"):
        raise RuntimeError("Task is stopped or privileged")
    networks = list(info["NetworkSettings"]["Networks"])
    if len(networks) != 1:
        raise RuntimeError("Expected exactly one internal network")
    network = json.loads(
        subprocess.check_output(["docker", "network", "inspect", networks[0]])
    )[0]
    if not network["Internal"]:
        raise RuntimeError("Agent network is not internal")
    if any(
        m["Destination"] in ("/var/run/docker.sock", "/logs/verifier")
        for m in info["Mounts"]
    ):
        raise RuntimeError("Agent has a forbidden host/verifier mount")
