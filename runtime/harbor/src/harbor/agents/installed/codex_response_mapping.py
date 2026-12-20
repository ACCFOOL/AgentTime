"""Map native Codex inference outputs to session items; compare, never reuse, time assignments.

Input is the opt-in CODEX_ROLLOUT_TRACE_ROOT bundle observed in Codex 0.153.4.
Only inference response payloads are read. Request/protocol payloads may contain
prompts and secrets and are deliberately never copied into the derived artifact.
The temporary full bundle must be removed with CODEX_HOME after finalization.

This module is standard-library-only because Harbor uploads it into the agent
container. Missing/changed native schemas fail closed into diagnostics/unmapped
records, not a purported exact mapping produced from timestamps.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

OUTPUT_TYPES = {
    "reasoning",
    "function_call",
    "custom_tool_call",
    "web_search_call",
    "file_search_call",
    "computer_call",
    "code_interpreter_call",
    "image_generation_call",
}
CALL_TYPES = {"function_call", "custom_tool_call"}
RESULT_TYPES = {"function_call_output", "custom_tool_call_output"}


def _id(value: Any) -> str | None:
    return value if isinstance(value, str) and value.strip() else None


def _json(path: Path, diagnostics: Counter[str]) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, ValueError):
        diagnostics["unreadable_json_files"] += 1
        return None


def _rows(path: Path, diagnostics: Counter[str]):
    try:
        with path.open(encoding="utf-8") as handle:
            for line, raw in enumerate(handle, 1):
                if not raw.strip():
                    continue
                try:
                    value = json.loads(raw)
                except ValueError:
                    diagnostics["malformed_jsonl_rows"] += 1
                    continue
                if not isinstance(value, dict):
                    diagnostics["malformed_jsonl_rows"] += 1
                    continue
                yield line, value
    except (OSError, UnicodeError):
        diagnostics["unreadable_jsonl_files"] += 1


def _is_output(payload: dict[str, Any]) -> bool:
    return payload.get("type") in OUTPUT_TYPES or (
        payload.get("type") == "message" and payload.get("role") == "assistant"
    )


def _sessions(directory: Path, diagnostics: Counter[str]) -> list[dict[str, Any]]:
    items = []
    for path in sorted(directory.rglob("*.jsonl")):
        rows = list(_rows(path, diagnostics))
        threads = {
            value
            for _, row in rows
            if row.get("type") == "session_meta"
            and isinstance(row.get("payload"), dict)
            if (value := _id(row["payload"].get("id")))
        }
        thread = next(iter(threads)) if len(threads) == 1 else None
        if thread is None:
            diagnostics["session_files_without_unique_thread"] += 1
        for line, row in rows:
            payload = row.get("payload")
            if row.get("type") != "response_item" or not isinstance(payload, dict):
                continue
            role = payload.get("role")
            kind = payload.get("type")
            relation = (
                "generated"
                if _is_output(payload)
                else "tool_result"
                if kind in RESULT_TYPES
                else "input_context"
                if kind == "message" and role in {"user", "developer", "system"}
                else "unsupported"
            )
            items.append(
                {
                    "session_file": str(path.relative_to(directory.parent)),
                    "line": line,
                    "conversation_id": thread,
                    "item_id": _id(payload.get("id")),
                    "call_id": _id(payload.get("call_id")),
                    "item_type": kind,
                    "relation": relation,
                }
            )
    return items


def _response_payload(
    bundle: Path, ref: Any, diagnostics: Counter[str]
) -> dict[str, Any] | None:
    if not isinstance(ref, dict) or not isinstance(ref.get("path"), str):
        diagnostics["missing_response_payload_reference"] += 1
        return None
    kind = ref.get("kind")
    if not isinstance(kind, dict) or kind.get("type") != "inference_response":
        diagnostics["unexpected_payload_kind"] += 1
        return None
    relative = Path(ref["path"])
    target = (bundle / relative).resolve()
    if relative.is_absolute() or not target.is_relative_to(
        (bundle / "payloads").resolve()
    ):
        diagnostics["unsafe_payload_reference"] += 1
        return None
    # Do not follow a symlinked payload directory outside the bundle either.
    if not target.is_relative_to(bundle.resolve()):
        diagnostics["unsafe_payload_reference"] += 1
        return None
    value = _json(target, diagnostics)
    if not isinstance(value, dict):
        diagnostics["invalid_response_payload"] += 1
        return None
    return value


def _native_loops(directory: Path, diagnostics: Counter[str]) -> list[dict[str, Any]]:
    events: dict[tuple[str, str, str], list[dict[str, Any]]] = defaultdict(list)
    files = sorted(directory.glob("*/trace.jsonl"))
    if (directory / "trace.jsonl").is_file():
        files.append(directory / "trace.jsonl")
    diagnostics["trace_files"] = len(files)
    for path in files:
        for line, row in _rows(path, diagnostics):
            payload = row.get("payload")
            if not isinstance(payload, dict):
                continue
            kind = payload.get("type")
            if not isinstance(kind, str) or not kind.startswith("inference_"):
                continue
            diagnostics["inference_events"] += 1
            if row.get("schema_version") != 1:
                diagnostics["unsupported_trace_schema"] += 1
                continue
            thread = _id(row.get("thread_id"))
            inference = _id(payload.get("inference_call_id"))
            if not thread or not inference:
                diagnostics["inference_events_without_identity"] += 1
                continue
            time = row.get("wall_time_unix_ms")
            time = (
                time
                if isinstance(time, int) and not isinstance(time, bool) and time > 0
                else None
            )
            event = {
                "kind": kind,
                "time": time,
                "payload": payload,
                "bundle": path.parent,
                "reference": {
                    "trace_file": str(path.relative_to(directory)),
                    "line": line,
                },
            }
            events[(str(path), thread, inference)].append(event)

    loops: list[dict[str, Any]] = []
    for (_, thread, inference), rows in events.items():
        starts = [r for r in rows if r["kind"] == "inference_started"]
        ends = [r for r in rows if r["kind"] == "inference_completed"]
        issues = []
        if any(_id(r["payload"].get("thread_id")) not in {None, thread} for r in rows):
            issues.append("native_thread_identity_conflict")
        response = None
        response_id = None
        if len(starts) != 1:
            issues.append("missing_or_duplicate_start")
        if len(ends) > 1:
            issues.append("duplicate_completion")
        elif ends:
            response = _response_payload(
                ends[0]["bundle"],
                ends[0]["payload"].get("response_payload"),
                diagnostics,
            )
            event_id = _id(ends[0]["payload"].get("response_id"))
            payload_id = _id(response.get("response_id")) if response else None
            if event_id and payload_id and event_id != payload_id:
                issues.append("response_id_conflict")
            else:
                response_id = event_id or payload_id
            if not response_id:
                issues.append("missing_response_id")
        else:
            issues.append("no_completed_response_payload")
        outputs = []
        if response and isinstance(response.get("output_items"), list):
            for item in response["output_items"]:
                if not isinstance(item, dict) or not _is_output(item):
                    diagnostics["unsupported_native_output_items"] += 1
                    issues.append("unsupported_output_item")
                    continue
                outputs.append(
                    {
                        "item_id": _id(item.get("id")),
                        "call_id": _id(item.get("call_id")),
                        "item_type": item["type"],
                    }
                )
        elif ends:
            issues.append("missing_output_items")
        if any(not item["item_id"] for item in outputs):
            issues.append("output_item_without_id")
        if (
            len(starts) == 1
            and len(ends) == 1
            and starts[0]["time"]
            and ends[0]["time"]
            and starts[0]["time"] > ends[0]["time"]
        ):
            issues.append("reversed_native_time")
        loops.append(
            {
                "conversation_id": thread,
                "inference_call_id": inference,
                "response_id": response_id,
                "native_status": "completed"
                if len(ends) == 1
                else "incomplete_or_ambiguous",
                "started_at_unix_ms": starts[0]["time"] if len(starts) == 1 else None,
                "completed_at_unix_ms": ends[0]["time"] if len(ends) == 1 else None,
                "outputs": outputs,
                "issues": sorted(set(issues)),
                "evidence": [r["reference"] for r in rows],
            }
        )
    loops.sort(
        key=lambda x: (
            x["started_at_unix_ms"] is None,
            x["started_at_unix_ms"] or 0,
            x["conversation_id"],
            x["inference_call_id"],
        )
    )
    response_counts = Counter(
        (x["conversation_id"], x["response_id"]) for x in loops if x["response_id"]
    )
    for index, loop in enumerate(loops, 1):
        loop["loop_id"] = f"id-loop-{index:04d}"
        if (
            loop["response_id"]
            and response_counts[(loop["conversation_id"], loop["response_id"])] != 1
        ):
            loop["issues"].append("response_id_reused_across_inferences")
    return loops


def _key(item: dict[str, Any]) -> tuple[str, int]:
    return item["session_file"], item["line"]


def build_response_mapping(
    trace_dir: Path, sessions_dir: Path, timing: dict[str, Any] | None = None
) -> dict[str, Any]:
    """Return ID-first mappings and an independent partition-set comparison.

    Temporal assignments are never consulted while assigning identity. Comparison
    matches whole sets of canonical session row references (not loop order or
    timestamps). Thus splits/merges/missing rows cannot masquerade as agreement.
    """
    diagnostics: Counter[str] = Counter()
    loops = _native_loops(trace_dir, diagnostics)
    items = _sessions(sessions_dir, diagnostics)
    outputs: dict[tuple[str, str], list[tuple[dict[str, Any], dict[str, Any]]]] = (
        defaultdict(list)
    )
    calls: dict[tuple[str, str], list[tuple[dict[str, Any], dict[str, Any]]]] = (
        defaultdict(list)
    )
    blocking = {
        "duplicate_completion",
        "response_id_conflict",
        "missing_response_id",
        "response_id_reused_across_inferences",
        "native_thread_identity_conflict",
    }
    for loop in loops:
        # Index even ambiguous identities so another inference cannot steal them.
        for item in loop["outputs"]:
            if item["item_id"]:
                outputs[(loop["conversation_id"], item["item_id"])].append((loop, item))
            if item["item_type"] in CALL_TYPES and item["call_id"]:
                calls[(loop["conversation_id"], item["call_id"])].append((loop, item))
    occurrences = Counter(
        (x["conversation_id"], x["item_id"])
        for x in items
        if x["relation"] == "generated" and x["item_id"]
    )
    mapped = []
    for item in items:
        row = {
            **item,
            "id_loop_id": None,
            "response_id": None,
            "mapping_status": "unmapped",
            "reason": None,
        }
        thread = item["conversation_id"]
        relation = item["relation"]
        if relation == "input_context":
            row.update(mapping_status="input_context", reason="not_model_output")
        elif not thread:
            row["reason"] = "missing_conversation_identity"
        elif relation == "generated":
            candidates = (
                outputs.get((thread, item["item_id"]), []) if item["item_id"] else []
            )
            if item["item_id"] and occurrences[(thread, item["item_id"])] > 1:
                row.update(
                    mapping_status="ambiguous", reason="duplicate_session_output_id"
                )
            elif len(candidates) > 1:
                row.update(
                    mapping_status="ambiguous", reason="multiple_native_item_owners"
                )
            elif not candidates:
                row["reason"] = "no_native_output_identity"
            else:
                loop, native = candidates[0]
                if blocking.intersection(loop["issues"]) or not loop["response_id"]:
                    row.update(
                        mapping_status="ambiguous", reason="ambiguous_response_identity"
                    )
                elif (
                    native["item_type"] != item["item_type"]
                    or native["call_id"] != item["call_id"]
                ):
                    row.update(
                        mapping_status="ambiguous",
                        reason="native_session_identity_conflict",
                    )
                else:
                    row.update(
                        id_loop_id=loop["loop_id"],
                        response_id=loop["response_id"],
                        mapping_status="direct_item_id",
                        reason="native_response_output_membership",
                    )
        elif relation == "tool_result":
            candidates = (
                calls.get((thread, item["call_id"]), []) if item["call_id"] else []
            )
            expected = (
                "function_call"
                if item["item_type"] == "function_call_output"
                else "custom_tool_call"
            )
            if len(candidates) > 1:
                row.update(
                    mapping_status="ambiguous", reason="multiple_native_call_owners"
                )
            elif candidates:
                loop, native = candidates[0]
                if (
                    blocking.intersection(loop["issues"])
                    or not loop["response_id"]
                    or native["item_type"] != expected
                ):
                    row.update(
                        mapping_status="ambiguous", reason="ambiguous_call_identity"
                    )
                else:
                    row.update(
                        id_loop_id=loop["loop_id"],
                        response_id=loop["response_id"],
                        mapping_status="call_id_link",
                        reason="result_of_native_response_call",
                    )
            else:
                row["reason"] = "no_native_call_identity"
        else:
            row["reason"] = "unsupported_session_item_type"
        mapped.append(row)

    time_loops = timing.get("loops", []) if isinstance(timing, dict) else []
    time_id_counts = Counter(
        loop.get("loop_id")
        for loop in time_loops
        if isinstance(loop, dict) and isinstance(loop.get("loop_id"), str)
    )
    temporal_sets: dict[str, set[tuple[str, int]]] = {}
    time_owners: dict[tuple[str, int], list[str]] = defaultdict(list)
    for loop in time_loops:
        loop_id = loop.get("loop_id")
        if not isinstance(loop_id, str):
            continue
        refs = loop.get("item_alignment", {}).get("references", [])
        keys = {
            (r["session_file"], r["line"])
            for r in refs
            if isinstance(r, dict)
            and isinstance(r.get("session_file"), str)
            and isinstance(r.get("line"), int)
        }
        temporal_sets.setdefault(loop_id, set()).update(keys)
        for key in keys:
            time_owners[key].append(loop_id)
    # Reconstruct time-method tool-result links independently from its mapped calls.
    time_calls: dict[tuple[str | None, str], set[str]] = defaultdict(set)
    for item in items:
        if item["item_type"] in CALL_TYPES and item["call_id"]:
            time_calls[(item["conversation_id"], item["call_id"])].update(
                time_owners.get(_key(item), [])
            )
    identity_sets: dict[str, set[tuple[str, int]]] = defaultdict(set)
    for row in mapped:
        if row["relation"] == "generated" and row["id_loop_id"]:
            identity_sets[row["id_loop_id"]].add(_key(row))
    comparisons = []
    comparable_loops = {}
    for loop in loops:
        keys = identity_sets.get(loop["loop_id"], set())
        fully_mapped = (
            bool(loop["outputs"])
            and len(keys) == len(loop["outputs"])
            and not loop["issues"]
        )
        overlaps = sorted(k for k, values in temporal_sets.items() if keys & values)
        exact = (
            [k for k in overlaps if keys == temporal_sets[k]] if fully_mapped else []
        )
        if not timing:
            status = "time_method_unavailable"
        elif not fully_mapped:
            status = "not_comparable"
        elif len(exact) == 1 and len(overlaps) == 1 and time_id_counts[exact[0]] == 1:
            status = "agree"
            comparable_loops[loop["loop_id"]] = exact[0]
        elif not overlaps:
            status = "missing_from_time_method"
        else:
            status = "partition_conflict"
        comparisons.append(
            {
                "id_loop_id": loop["loop_id"],
                "status": status,
                "time_loop_ids": overlaps,
                "matched_output_items": len(keys),
                "native_output_items": len(loop["outputs"]),
            }
        )
    comparison_by_loop = {x["id_loop_id"]: x["status"] for x in comparisons}
    for row in mapped:
        owners = (
            time_owners.get(_key(row), [])
            if row["relation"] == "generated"
            else sorted(time_calls.get((row["conversation_id"], row["call_id"]), set()))
            if row["relation"] == "tool_result"
            else []
        )
        row["time_loop_ids"] = sorted(owners)
        row["cross_validation"] = "not_comparable"
        if row["id_loop_id"]:
            status = comparison_by_loop[row["id_loop_id"]]
            row["cross_validation"] = status
            if status == "agree" and owners != [comparable_loops[row["id_loop_id"]]]:
                row["cross_validation"] = "association_conflict"
    statuses = Counter(x["mapping_status"] for x in mapped)
    validation = Counter(x["status"] for x in comparisons)
    return {
        "schema_version": "codex-response-item-mapping-v1",
        "method": "native_inference_response_output_item_id",
        "capture_status": "available"
        if any(x["response_id"] for x in loops)
        else "no_usable_response_identity",
        "native_trace_contract": "CODEX_ROLLOUT_TRACE_ROOT schema_version=1; observed with codex-cli 0.153.4",
        "loops": loops,
        "items": mapped,
        "loop_cross_validation": comparisons,
        "unmatched_time_loop_ids": sorted(
            set(temporal_sets) - set(comparable_loops.values())
        ),
        "summary": {
            "native_inferences": len(loops),
            "response_ids": sum(bool(x["response_id"]) for x in loops),
            "session_items": len(items),
            "mapping_status_counts": dict(statuses),
            "loop_comparison_counts": dict(validation),
        },
        "diagnostics": dict(diagnostics),
        "limitations": [
            "Timing results never supply identity assignments.",
            "No completed native payload means no asserted output identity; interrupted responses can remain unmapped.",
            "Agreement is partition consistency, not a calibrated accuracy estimate.",
            "Raw CLI item_N IDs are not native session payload IDs.",
            "Native evidence paths refer to a temporary bundle removed after Harbor finalization; identity metadata is retained here.",
            "Request, protocol, prompt, tool output and encrypted reasoning bodies are not included.",
        ],
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace-dir", type=Path, required=True)
    parser.add_argument("--sessions-dir", type=Path, required=True)
    parser.add_argument("--timing", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    diagnostics: Counter[str] = Counter()
    timing = _json(args.timing, diagnostics)
    result = build_response_mapping(args.trace_dir, args.sessions_dir, timing)
    if diagnostics:
        result["diagnostics"]["time_artifact_unreadable"] = True
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
