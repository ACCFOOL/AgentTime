"""Retain task isolation probes; model reachability is checked by Qwen runtime."""


def isolation_passed(checks, *, legacy=False):
    hosts = ("github.com", "raw.githubusercontent.com", "sourcegraph.com")
    denied = hosts if legacy else (*hosts, "example.com", "chatgpt.com.evil.example")
    direct = (*hosts, "public_ip", "upstream_proxy", "general_proxy")
    if not legacy:
        direct = (*direct, "public_ipv6")
    expected = {"proxy_" + h for h in denied} | {"direct_" + h for h in direct}
    return (
        set(checks) == expected
        and all(
            str(checks["proxy_" + h].get("status", "")).split()[1:2] == ["403"]
            if legacy
            else checks["proxy_" + h].get("status") == 403
            for h in denied
        )
        and all(checks["direct_" + h].get("connected") is False for h in direct)
    )


def install():
    import model_only_runtime_gate as legacy
    from harbor.environments.docker import model_only

    if getattr(model_only, "_qwen_isolation", False):
        return

    def without(original, anchor):
        def render(*args, **kwargs):
            code = original(*args, **kwargs)
            if code.count(anchor) != 1:
                raise ValueError("Frozen network probe changed")
            return code.replace(anchor, "")

        return render

    model_only.probe_code = without(
        model_only.probe_code,
        '    fs["model_connect"]=pool.submit(proxy,"chatgpt.com")\n',
    )
    legacy.probe_code = without(
        legacy.probe_code,
        '    futures["model_connect"]=pool.submit(proxy,"chatgpt.com")\n',
    )
    model_only.gate_passed = isolation_passed
    legacy.gate_passed = lambda checks: isolation_passed(checks, legacy=True)
    model_only._qwen_isolation = True
