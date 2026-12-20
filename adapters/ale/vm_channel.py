"""Replace one VM's CONNECT proxy with a credential-free, model-only socket bridge.

No global monkeypatch: only this provider instance's Docker runner is wrapped.
The existing pre-boot firewall, DNAT, acquisition and exact-ID cleanup are retained.
"""

import os
import re
from pathlib import Path


def proxy_command(args, *, channel: Path, code: Path, image: str, network: str):
    if not args or args[0] != "run" or "--entrypoint" not in args:
        return args
    if args[args.index("--entrypoint") + 1] != "/harbor-model-egress-proxy":
        return args
    name = args[args.index("--name") + 1]
    if not re.fullmatch(r"ale-qemu-[a-z0-9-]+-egress", name):
        raise ValueError("unexpected proxy identity")
    if not re.fullmatch(r"sha256:[0-9a-f]{64}", image):
        raise ValueError("local bridge image must be content pinned")
    if not re.fullmatch(r"[0-9a-f]{64}", network):
        raise ValueError("exact task network ID required")
    return (
        "run",
        "-d",
        "--pull=never",
        "--name",
        name,
        "--network",
        network,
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges=true",
        "--init",
        "--user",
        f"{os.getuid()}:{os.getgid()}",
        "--pids-limit",
        "128",
        "--memory",
        "256m",
        "--memory-swap",
        "256m",
        "--cpus",
        "0.5",
        "--log-driver",
        "json-file",
        "--log-opt",
        "max-size=2m",
        "--log-opt",
        "max-file=1",
        "--mount",
        f"type=bind,src={channel},dst=/channel,readonly",
        "--mount",
        f"type=bind,src={code},dst=/bridge.py,readonly",
        "--entrypoint",
        "python3",
        image,
        "-B",
        "/bridge.py",
        "--unix",
        "/channel/model.sock",
    )


def attach_vm_channel(environment, channel: Path, image: str):
    if environment.manifest["role"] != "agent" or getattr(
        environment, "_started", False
    ):
        raise ValueError("Qwen channel only accepts a not-yet-started Agent VM")
    if channel.is_symlink() or not (channel / "model.sock").is_socket():
        raise ValueError("gateway must be started before VM boot")
    provider = environment._get_provider()
    if getattr(provider, "_qwen_channel_attached", False):
        raise ValueError("channel already attached")
    original = provider._controlled_run_docker
    code = Path(__file__).with_name("channel_bridge.py").resolve(strict=True)
    identities = {}

    async def wrapped(*args, **kwargs):
        if args[:2] == ("network", "connect") and args[-2:] == (
            identities.get("network"),
            identities.get("proxy"),
        ):
            # Already joined this exact network by docker run; provider inspects it next.
            return 0, "", ""
        rewritten = proxy_command(
            args,
            channel=channel,
            code=code,
            image=image,
            network=identities.get("network", ""),
        )
        result = await original(*rewritten, **kwargs)
        if args[:2] == ("network", "create") and result[0] == 0:
            identities["network"] = result[1].strip()
        if rewritten != args and result[0] == 0:
            identities["proxy"] = result[1].strip()
        return result

    provider._controlled_run_docker = wrapped
    provider._qwen_channel_attached = True
