"""Pre-Agent, fail-closed checks for local subscription model-only networking."""

import asyncio
import json
import shlex
import socket
import time

ALLOWED_HOSTS = (
    "chatgpt.com",
    "ab.chatgpt.com",
    "sdmntprsouthcentralus.oaiusercontent.com",
    "auth.openai.com",
)
DENIED_HOSTS = ("github.com", "raw.githubusercontent.com", "sourcegraph.com")


def validate_topology(compose: dict) -> None:
    """Check the MERGED compose, including task-specific additional services."""
    services = compose.get("services", {})
    networks = compose.get("networks", {})
    if not {"main", "model-egress"} <= services.keys():
        raise ValueError("model-only topology requires main and model-egress")
    for name, service in services.items():
        attached = service.get("networks", {})
        if service.get("network_mode") or not attached:
            raise ValueError(
                f"{name}: missing isolated networks or network_mode override"
            )
        if service.get("privileged") or any(
            cap.upper().removeprefix("CAP_") in {"ALL", "NET_ADMIN", "SYS_ADMIN"}
            for cap in service.get("cap_add", [])
        ):
            raise ValueError(f"{name}: privileged networking is not permitted")
        if name == "model-egress":
            if set(attached) != {"default", "model-internal"}:
                raise ValueError("unexpected proxy networks")
        elif any(
            networks.get(network, {}).get("internal") is not True
            or networks.get(network, {}).get("external")
            for network in attached
        ):
            raise ValueError(f"{name}: general or external network would bypass proxy")
    if "model-internal" not in services["main"]["networks"]:
        raise ValueError("main must reach the allowlist proxy")


def probe_code(addresses: dict[str, str], upstream: str) -> str:
    # Runs before installing/starting Codex; the task images already contain Python.
    return r"""
import concurrent.futures,json,socket
def direct(host,port):
    try:
        with socket.create_connection((host,port),timeout=4): pass
        return {"connected":True}
    except OSError as e: return {"connected":False,"error":type(e).__name__}
def proxy(host):
    with socket.create_connection(("model-egress",3128),timeout=12) as s:
        s.sendall(("CONNECT "+host+":443 HTTP/1.1\r\nHost: "+host+":443\r\n\r\n").encode())
        data=b""
        while b"\r\n\r\n" not in data and len(data)<8192:
            chunk=s.recv(1)
            if not chunk: break
            data+=chunk
        return {"status":int(data.split(b"\r\n",1)[0].split()[1])}
addresses=ADDRESSES
upstream=UPSTREAM
checks={}
with concurrent.futures.ThreadPoolExecutor(max_workers=16) as pool:
    fs={"proxy_"+h:pool.submit(proxy,h) for h in [*addresses,"example.com","chatgpt.com.evil.example"]}
    fs.update({"direct_"+h:pool.submit(direct,ip,443) for h,ip in addresses.items()})
    fs["direct_public_ip"]=pool.submit(direct,"1.1.1.1",443)
    fs["direct_public_ipv6"]=pool.submit(direct,"2606:4700:4700::1111",443)
    fs["direct_upstream_proxy"]=pool.submit(direct,upstream[0],upstream[1])
    fs["direct_general_proxy"]=pool.submit(direct,"172.17.0.1",7897)
    fs["model_connect"]=pool.submit(proxy,"chatgpt.com")
    for key,f in fs.items():
        try: checks[key]=f.result()
        except Exception as e: checks[key]={"probe_error":type(e).__name__}
print(json.dumps(checks))
""".replace("ADDRESSES", repr(addresses)).replace(
        "UPSTREAM", repr((upstream.rsplit(":", 1)[0], int(upstream.rsplit(":", 1)[1])))
    )


def gate_passed(checks: dict) -> bool:
    denied = (*DENIED_HOSTS, "example.com", "chatgpt.com.evil.example")
    direct = (
        *DENIED_HOSTS,
        "public_ip",
        "public_ipv6",
        "upstream_proxy",
        "general_proxy",
    )
    expected = (
        {"proxy_" + h for h in denied}
        | {"direct_" + h for h in direct}
        | {"model_connect"}
    )
    return (
        set(checks) == expected
        and all(checks["proxy_" + h].get("status") == 403 for h in denied)
        and all(checks["direct_" + h].get("connected") is False for h in direct)
        and checks["model_connect"].get("status") == 200
    )


async def check_network(environment, upstream: str) -> None:
    """Record success AND failure outside Agent-visible mounts; no model inference."""
    began = time.monotonic()
    receipt = {
        "passed": False,
        "performed_before_agent_setup": True,
        "counts_toward_active_budget": False,
        "inference_requested": False,
        "effective_allow_internet": False,
        "mode": "enforce",
    }
    path = environment.trial_paths.trial_dir / "model_egress" / "network-gate.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    try:
        async with asyncio.timeout(45):
            addresses = {}
            for host in DENIED_HOSTS:
                addresses[host] = await asyncio.wait_for(
                    asyncio.to_thread(socket.gethostbyname, host), timeout=5
                )
            receipt["resolved_ips"] = addresses
            result = await environment.exec(
                "python -c " + shlex.quote(probe_code(addresses, upstream)),
                timeout_sec=25,
            )
            if result.return_code != 0 or not result.stdout:
                raise RuntimeError("network probe failed to produce evidence")
            checks = json.loads(result.stdout)
            receipt["checks"] = checks
            receipt["passed"] = gate_passed(checks)
            if not receipt["passed"]:
                raise RuntimeError("Agent model-only network gate failed")
    except BaseException as exc:
        receipt["error_type"] = type(exc).__name__
        raise
    finally:
        receipt["elapsed_sec"] = time.monotonic() - began
        path.write_text(json.dumps(receipt, indent=2) + "\n")
