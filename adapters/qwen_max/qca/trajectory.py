"""Convert public root Qwen stream events to the APEX native trajectory format."""

import hashlib
import json


def convert(events, elapsed=0):
    messages = []
    final = None
    root = next(
        (
            e.get("session_id")
            for e in events
            if e.get("type") == "system" and e.get("session_id")
        ),
        None,
    )
    seen = set()
    calls_seen = set()
    for event in events:
        if event.get("kind") == "harbor_prompt":
            messages.append({"role": "user", "content": event["text"]})
        if event.get("parent_tool_use_id"):
            continue
        if (
            root
            and event.get("session_id")
            and event.get("type")
            and event["session_id"] != root
        ):
            continue
        if event.get("uuid"):
            if event["uuid"] in seen:
                continue
            seen.add(event["uuid"])
        if event.get("kind") == "harbor_submission":
            final = event.get("text")
        msg = event.get("message") or {}
        content = msg.get("content", [])
        if event.get("type") == "assistant":
            text = "\n".join(
                b.get("text", "") for b in content if b.get("type") == "text"
            )
            calls = [
                {
                    "id": b["id"],
                    "type": "function",
                    "function": {
                        "name": b["name"],
                        "arguments": json.dumps(b.get("input", {})),
                    },
                }
                for b in content
                if b.get("type") == "tool_use"
            ]
            row = {"role": "assistant", "content": text}
            if calls:
                row["tool_calls"] = calls
                calls_seen.update(c["id"] for c in calls)
            messages.append(row)
        if event.get("type") == "user" and isinstance(content, list):
            for block in content:
                if block.get("type") == "tool_result":
                    if block["tool_use_id"] not in calls_seen:
                        raise ValueError("Tool result without a root call")
                    value = block.get("content", "")
                    messages.append(
                        {
                            "role": "tool",
                            "tool_call_id": block["tool_use_id"],
                            "content": value
                            if isinstance(value, str)
                            else json.dumps(value),
                        }
                    )
    if final is None:
        final = next(
            (
                m["content"]
                for m in reversed(messages)
                if m["role"] == "assistant" and m["content"]
            ),
            "",
        )
    return {
        "messages": messages,
        "output": {"final_answer": final} if final else None,
        "status": "completed",
        "time_elapsed": float(elapsed),
    }


def export(logs, elapsed):
    source = (logs / "harness-native.jsonl").read_bytes()
    events = [json.loads(line) for line in source.decode().split("\n") if line.strip()]
    target = logs / "trajectory.json"
    target.write_text(json.dumps(convert(events, elapsed), ensure_ascii=False) + "\n")
    (logs / "trajectory-export.json").write_text(
        json.dumps(
            {
                "format": "apex_native_from_qwen_root_stream",
                "native_sha256": hashlib.sha256(source).hexdigest(),
                "trajectory_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                "reasoning_excluded": True,
                "subagent_events_not_flattened_into_root": True,
            },
            indent=2,
        )
        + "\n"
    )


def install():
    import apex_verifier
    from harbor.trial.trial import Trial

    original = apex_verifier.install
    if getattr(original, "_qwen_export", False):
        return

    def register(*args, **kwargs):
        original(*args, **kwargs)
        verify = Trial._verify_with_retry

        async def wrapped(trial):
            from native_host_verifier import budget_verdict

            elapsed = budget_verdict(trial.result.agent_result.metadata or {})[
                "active_seconds"
            ]
            export(trial._trial_paths.agent_dir, elapsed)
            return await verify(trial)

        Trial._verify_with_retry = wrapped

    register._qwen_export = True
    apex_verifier.install = register
