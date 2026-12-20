"""Collect and parse Codex native OTLP/HTTP JSON response-loop telemetry.

This file is intentionally self-contained and standard-library-only: Harbor uploads
it into the task environment and executes it with that environment's ``python3``.

Pairing semantics
-----------------
Each emitted loop is anchored by one native terminal response event. Eligible
``codex.api_request`` or ``codex.websocket_request`` records before that completion
are considered request attempts. The last request is the primary attempt; preceding
failed attempts are retained as retries. An earlier successful WebSocket request is
not attached, because Codex can issue a successful warmup request with no model
output. Request-event ``duration_ms`` covers request send/header completion only, so
the request start is reconstructed as ``event timestamp - duration_ms`` and the loop
duration ends at that terminal event. In particular, WebSocket request duration is
never reported as full generation duration.

Alignment semantics
-------------------
Codex session JSONL is authoritative for item references. Only output-side
``response_item`` records (reasoning, assistant message, function/custom tool call,
or web search call) from one request start up to (but excluding) the next request
start are aligned. The next-request boundary matters because Codex can persist a
session item shortly after its OTel ``response.completed`` event. Tool-result input
is deliberately excluded and remains between generations. Missing timestamps or
fields remain null; the parser records confidence and provenance instead of
inventing data.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import math
import os
import re
import signal
import threading
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

SCHEMA_VERSION = "codex-loop-timing-v1"
COLLECTOR_HOST = "127.0.0.1"
_REQUEST_NAMES = {"codex.api_request", "codex.websocket_request"}
_COMPLETION_NAMES = {
    "codex.sse_event",
    "codex.websocket_event",
    "codex.websocket.event",
}
_WEBSOCKET_COMPLETION_NAMES = {
    "codex.websocket_event",
    "codex.websocket.event",
}
_COMPLETION_COALESCE_WINDOW_NS = 2_000_000
_SUCCESS_TERMINAL_KINDS = {"response.completed"}
_FAILURE_TERMINAL_STATUSES = {
    "response.failed": "failed",
    "response.incomplete": "incomplete",
    "response.cancelled": "cancelled",
    "response.canceled": "cancelled",
    "response.error": "error",
    "error": "error",
}
_TERMINAL_KINDS = _SUCCESS_TERMINAL_KINDS | _FAILURE_TERMINAL_STATUSES.keys()
_OUTPUT_ITEM_TYPES = {
    "reasoning",
    "function_call",
    "custom_tool_call",
    "web_search_call",
}
_MAX_BODY_BYTES = 64 * 1024 * 1024
UTC = timezone.utc  # noqa: UP017 - uploaded helper must run on Python 3.10


@dataclass(frozen=True)
class TelemetryEvent:
    """One normalized OTLP log record."""

    name: str
    timestamp_ns: int | None
    timestamp: str | None
    attributes: dict[str, Any]
    source_path: str
    record_index: int


@dataclass(frozen=True)
class SessionItem:
    """One output-side native session JSONL item eligible for alignment."""

    conversation_id: str | None
    timestamp_ns: int | None
    timestamp: str | None
    source_file: str
    line: int
    item_type: str
    payload_id: str | None
    call_id: str | None


@dataclass(frozen=True)
class CompletionGroup:
    """Equivalent native terminal events coalesced into one response."""

    event: TelemetryEvent
    references: tuple[TelemetryEvent, ...]


def _decode_otlp_value(value: Any) -> Any:
    """Decode all OTLP JSON AnyValue scalar/container encodings."""
    if not isinstance(value, dict):
        return value

    scalar_keys = (
        ("stringValue", "string_value"),
        ("boolValue", "bool_value"),
        ("intValue", "int_value"),
        ("doubleValue", "double_value"),
        ("bytesValue", "bytes_value"),
    )
    for camel_key, snake_key in scalar_keys:
        if camel_key not in value and snake_key not in value:
            continue
        raw = value.get(camel_key, value.get(snake_key))
        if camel_key == "intValue":
            try:
                return int(raw)
            except (TypeError, ValueError):
                return raw
        if camel_key == "doubleValue":
            try:
                return float(raw)
            except (TypeError, ValueError):
                return raw
        return raw

    array = value.get("arrayValue", value.get("array_value"))
    if isinstance(array, dict):
        values = array.get("values", [])
        if isinstance(values, list):
            return [_decode_otlp_value(item) for item in values]

    kvlist = value.get("kvlistValue", value.get("kvlist_value"))
    if isinstance(kvlist, dict):
        values = kvlist.get("values", [])
        if isinstance(values, list):
            return _decode_attributes(values)

    return value


def _decode_attributes(raw: Any) -> dict[str, Any]:
    if not isinstance(raw, list):
        return {}
    decoded: dict[str, Any] = {}
    for item in raw:
        if not isinstance(item, dict):
            continue
        key = item.get("key")
        if isinstance(key, str):
            decoded[key] = _decode_otlp_value(item.get("value"))
    return decoded


def _first(attributes: dict[str, Any], *keys: str) -> Any:
    for key in keys:
        value = attributes.get(key)
        if value is not None:
            return value
    return None


def _number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        number = float(value)
        return number if math.isfinite(number) else None
    if isinstance(value, str):
        try:
            number = float(value)
        except ValueError:
            return None
        return number if math.isfinite(number) else None
    return None


def _integer(value: Any) -> int | None:
    number = _number(value)
    if number is None or not number.is_integer():
        return None
    return int(number)


def _text(value: Any) -> str | None:
    if value is None:
        return None
    if isinstance(value, str):
        return value
    if isinstance(value, (int, float, bool)):
        return str(value)
    return None


def _timestamp(
    value: Any, *, assume_nanoseconds: bool = False
) -> tuple[int | None, str | None]:
    """Return an epoch-nanosecond timestamp and normalized UTC display value."""
    if value is None:
        return None, None
    if isinstance(value, (int, float)) or (
        isinstance(value, str) and value.strip().lstrip("-").isdigit()
    ):
        try:
            numeric = int(value)
        except (TypeError, ValueError, OverflowError):
            return None, None
        if assume_nanoseconds or abs(numeric) >= 10**15:
            epoch_ns = numeric
        elif abs(numeric) >= 10**12:
            epoch_ns = numeric * 1_000_000
        else:
            epoch_ns = numeric * 1_000_000_000
        if epoch_ns <= 0:
            return None, None
        return epoch_ns, _format_timestamp(epoch_ns)

    if not isinstance(value, str):
        return None, None
    candidate = value.strip()
    # Python 3.10's ``datetime.fromisoformat`` does not accept the RFC 3339 ``Z``
    # suffix, while newer task images do. Normalize it so the uploaded collector
    # has identical behavior across supported task images.
    if candidate.endswith("Z"):
        candidate = f"{candidate[:-1]}+00:00"
    fraction_match = re.search(r"[T ]\d{2}:\d{2}:\d{2}(?:[.,](\d+))?", candidate)
    parse_candidate = candidate
    if fraction_match and (fraction := fraction_match.group(1)) and len(fraction) > 6:
        # Python 3.10 rejects more than six fractional digits.  ``datetime`` is
        # only used to resolve the integral UTC second; retain all nine digits
        # separately below.
        start, end = fraction_match.span(1)
        parse_candidate = f"{candidate[:start]}{fraction[:6]}{candidate[end:]}"
    try:
        parsed = datetime.fromisoformat(parse_candidate)
    except ValueError:
        return None, None
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=UTC)
    # Avoid ``datetime.timestamp()`` here: its float return value can shift
    # exact timestamps by sub-microsecond amounts. Derive the integral UTC
    # second and fractional nanoseconds independently instead.
    parsed_utc = parsed.astimezone(UTC)
    epoch = datetime(1970, 1, 1, tzinfo=UTC)
    whole_seconds_delta = parsed_utc.replace(microsecond=0) - epoch
    whole_seconds = whole_seconds_delta.days * 86_400 + whole_seconds_delta.seconds
    if fraction_match and fraction_match.group(1):
        fraction_ns = int(fraction_match.group(1)[:9].ljust(9, "0"))
    else:
        fraction_ns = parsed_utc.microsecond * 1_000
    epoch_ns = whole_seconds * 1_000_000_000 + fraction_ns
    if epoch_ns <= 0:
        return None, None
    return epoch_ns, _format_timestamp(epoch_ns)


def _format_timestamp(epoch_ns: int | None) -> str | None:
    if epoch_ns is None or epoch_ns <= 0:
        return None
    seconds, nanoseconds = divmod(epoch_ns, 1_000_000_000)
    try:
        stamp = datetime.fromtimestamp(seconds, tz=UTC).strftime("%Y-%m-%dT%H:%M:%S")
    except (OverflowError, OSError, ValueError):
        return None
    fraction = f"{nanoseconds:09d}".rstrip("0")
    return f"{stamp}.{fraction}Z" if fraction else f"{stamp}Z"


def _event_name(attributes: dict[str, Any], body: Any) -> str | None:
    candidate = _text(_first(attributes, "event.name", "otel.name", "name"))
    if candidate:
        return candidate
    body_text = _text(body)
    if body_text and body_text.startswith("codex."):
        return body_text.split()[0]
    return None


def _extract_events(payload: Any, source_path: str) -> list[TelemetryEvent]:
    if not isinstance(payload, dict):
        return []
    resource_logs = payload.get("resourceLogs", payload.get("resource_logs", []))
    if not isinstance(resource_logs, list):
        return []
    events: list[TelemetryEvent] = []
    record_index = 0
    for resource_log in resource_logs:
        if not isinstance(resource_log, dict):
            continue
        resource = resource_log.get("resource", {})
        resource_attributes = _decode_attributes(
            resource.get("attributes", []) if isinstance(resource, dict) else []
        )
        scope_logs = resource_log.get("scopeLogs", resource_log.get("scope_logs", []))
        if not isinstance(scope_logs, list):
            continue
        for scope_log in scope_logs:
            if not isinstance(scope_log, dict):
                continue
            records = scope_log.get("logRecords", scope_log.get("log_records", []))
            if not isinstance(records, list):
                continue
            for record in records:
                record_index += 1
                if not isinstance(record, dict):
                    continue
                attributes = dict(resource_attributes)
                attributes.update(_decode_attributes(record.get("attributes", [])))
                body = _decode_otlp_value(record.get("body"))
                name = _event_name(attributes, body)
                if not name:
                    continue
                event_timestamp = _first(
                    attributes, "event.timestamp", "event_timestamp", "timestamp"
                )
                timestamp_ns, timestamp = _timestamp(event_timestamp)
                if timestamp_ns is None:
                    time_unix_nano = record.get(
                        "timeUnixNano", record.get("time_unix_nano")
                    )
                    timestamp_ns, timestamp = _timestamp(
                        time_unix_nano, assume_nanoseconds=True
                    )
                events.append(
                    TelemetryEvent(
                        name=name,
                        timestamp_ns=timestamp_ns,
                        timestamp=timestamp,
                        attributes=attributes,
                        source_path=source_path,
                        record_index=record_index,
                    )
                )
    return events


def _event_fingerprint(event: TelemetryEvent) -> str:
    payload = {
        "name": event.name,
        "timestamp_ns": event.timestamp_ns,
        "attributes": event.attributes,
    }
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"), default=str)
    return hashlib.sha256(encoded.encode()).hexdigest()


def _accepted_payload_names(raw_dir: Path) -> tuple[set[str] | None, int, int]:
    """Return index-approved payload names, preserving index-free legacy fixtures.

    Once an index exists, unindexed or explicitly rejected bodies are audit evidence
    only and cannot become telemetry. Older indexes without an ``accepted`` field are
    treated as accepted for compatibility with artifacts produced by schema v1.
    """
    index_path = raw_dir / "requests.jsonl"
    if not index_path.is_file():
        return None, 0, 0
    accepted: set[str] = set()
    rejected = 0
    malformed_rows = 0
    try:
        lines = index_path.read_text(encoding="utf-8").splitlines()
    except (OSError, UnicodeDecodeError):
        return set(), 0, 1
    for line in lines:
        try:
            metadata = json.loads(line)
        except json.JSONDecodeError:
            malformed_rows += 1
            continue
        if not isinstance(metadata, dict) or not isinstance(metadata.get("path"), str):
            malformed_rows += 1
            continue
        if metadata.get("accepted") is False:
            rejected += 1
            continue
        accepted.add(metadata["path"])
    return accepted, rejected, malformed_rows


def _load_telemetry(raw_dir: Path) -> tuple[list[TelemetryEvent], dict[str, int]]:
    events: list[TelemetryEvent] = []
    malformed = 0
    payload_count = 0
    accepted_payload_count = 0
    accepted_names, rejected, malformed_index_rows = _accepted_payload_names(raw_dir)
    if raw_dir.is_dir():
        raw_paths = [
            path
            for path in raw_dir.glob("[0-9]*.json*")
            if path.name.endswith((".json", ".json.gz"))
        ]
        for path in sorted(raw_paths):
            payload_count += 1
            if accepted_names is not None and path.name not in accepted_names:
                continue
            accepted_payload_count += 1
            try:
                raw = path.read_bytes()
                if path.name.endswith(".gz") or raw.startswith(b"\x1f\x8b"):
                    raw = gzip.decompress(raw)
                payload = json.loads(raw)
            except (
                OSError,
                EOFError,
                gzip.BadGzipFile,
                UnicodeDecodeError,
                json.JSONDecodeError,
            ):
                malformed += 1
                continue
            events.extend(_extract_events(payload, str(Path(raw_dir.name) / path.name)))

    deduplicated: list[TelemetryEvent] = []
    fingerprints: set[str] = set()
    duplicates = 0
    for event in events:
        fingerprint = _event_fingerprint(event)
        if fingerprint in fingerprints:
            duplicates += 1
            continue
        fingerprints.add(fingerprint)
        deduplicated.append(event)
    deduplicated.sort(
        key=lambda event: (
            event.timestamp_ns is None,
            event.timestamp_ns or 0,
            event.source_path,
            event.record_index,
        )
    )
    return deduplicated, {
        "raw_payload_count": payload_count,
        "accepted_payload_count": accepted_payload_count,
        "rejected_payload_count": rejected,
        "malformed_request_index_row_count": malformed_index_rows,
        "malformed_payload_count": malformed,
        "log_record_count": len(events),
        "duplicate_log_record_count": duplicates,
    }


def _load_session_items(sessions_dir: Path) -> tuple[list[SessionItem], int]:
    items: list[SessionItem] = []
    malformed = 0
    if not sessions_dir.is_dir():
        return items, malformed
    for path in sorted(sessions_dir.rglob("*.jsonl")):
        conversation_id: str | None = None
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError):
            malformed += 1
            continue
        relative_path = str(path.relative_to(sessions_dir.parent))
        parsed_lines: list[tuple[int, dict[str, Any]]] = []
        for line_number, line in enumerate(lines, start=1):
            if not line.strip():
                continue
            try:
                event = json.loads(line)
            except json.JSONDecodeError:
                malformed += 1
                continue
            if not isinstance(event, dict):
                continue
            parsed_lines.append((line_number, event))
            if event.get("type") == "session_meta":
                payload = event.get("payload")
                if isinstance(payload, dict):
                    conversation_id = _text(payload.get("id")) or conversation_id

        for line_number, event in parsed_lines:
            if event.get("type") != "response_item":
                continue
            payload = event.get("payload")
            if not isinstance(payload, dict):
                continue
            item_type = _text(payload.get("type"))
            output_side = item_type in _OUTPUT_ITEM_TYPES or (
                item_type == "message" and payload.get("role") == "assistant"
            )
            if not output_side or item_type is None:
                continue
            timestamp_ns, timestamp = _timestamp(event.get("timestamp"))
            items.append(
                SessionItem(
                    conversation_id=conversation_id,
                    timestamp_ns=timestamp_ns,
                    timestamp=timestamp,
                    source_file=relative_path,
                    line=line_number,
                    item_type=item_type,
                    payload_id=_text(payload.get("id")),
                    call_id=_text(payload.get("call_id")),
                )
            )
    items.sort(
        key=lambda item: (
            item.timestamp_ns is None,
            item.timestamp_ns or 0,
            item.source_file,
            item.line,
        )
    )
    return items, malformed


def _conversation_id(event: TelemetryEvent) -> str | None:
    return _text(
        _first(event.attributes, "conversation.id", "conversation_id", "thread.id")
    )


def _terminal_kind(event: TelemetryEvent) -> str | None:
    if event.name not in _COMPLETION_NAMES:
        return None
    kind = _text(_first(event.attributes, "event.kind", "kind", "event.type"))
    return kind if kind in _TERMINAL_KINDS else None


def _is_terminal(event: TelemetryEvent) -> bool:
    return _terminal_kind(event) is not None


def _has_token_attributes(event: TelemetryEvent) -> bool:
    return any(
        _first(
            event.attributes,
            name,
            f"gen_ai.usage.{name.removesuffix('_count')}s",
        )
        is not None
        for name in (
            "input_token_count",
            "output_token_count",
            "cached_token_count",
            "reasoning_token_count",
            "tool_token_count",
        )
    )


def _completion_family(event: TelemetryEvent) -> str:
    return "websocket" if event.name in _WEBSOCKET_COMPLETION_NAMES else "sse"


def _response_id(event: TelemetryEvent) -> str | None:
    return (
        _text(
            _first(
                event.attributes,
                "response.id",
                "response_id",
                "gen_ai.response.id",
            )
        )
        or None
    )


def _can_coalesce_completion(first: TelemetryEvent, second: TelemetryEvent) -> bool:
    """Return whether two records have compatible terminal semantics.

    Codex can log the same WebSocket response twice: once as
    ``codex.websocket_event`` and again through its SSE-compatible event path. Two
    records from the same family are not merged, because they may be distinct model
    responses even when close together. Conflicting stable response IDs, terminal
    kinds, or conversations also make a pair incompatible. Time and ambiguity are
    handled separately by :func:`_coalesce_completions` so stable IDs are not bound
    by the ID-less fallback window.
    """
    if _completion_family(first) == _completion_family(second):
        return False
    if _terminal_kind(first) != _terminal_kind(second):
        return False
    conversations = {
        conversation
        for reference in (first, second)
        if (conversation := _conversation_id(reference)) is not None
    }
    if len(conversations) > 1:
        return False
    response_ids = {
        response_id
        for reference in (first, second)
        if (response_id := _response_id(reference)) is not None
    }
    return len(response_ids) <= 1


def _within_completion_fallback_window(
    first: TelemetryEvent, second: TelemetryEvent
) -> bool:
    first_ns = first.timestamp_ns
    second_ns = second.timestamp_ns
    return (
        first_ns is not None
        and second_ns is not None
        and abs(first_ns - second_ns) <= _COMPLETION_COALESCE_WINDOW_NS
    )


def _coalesce_completions(events: list[TelemetryEvent]) -> list[CompletionGroup]:
    """Coalesce dual WebSocket/SSE representations into logical completions.

    A matching stable response ID is used when both representations provide one.
    Without that identity, a pair must be adjacent among terminal events, have no
    relevant request between it, and be each other's only compatible candidate.
    Ambiguous sequences remain separate rather than risking cross-response pairing.

    Attributes are merged without overwriting useful values with nulls. SSE events
    are applied last, and a token-bearing SSE event is the preferred timestamp and
    primary reference because it carries the response usage fields.
    """
    terminal_entries = [
        (event_index, event)
        for event_index, event in enumerate(events)
        if _is_terminal(event)
    ]
    candidate_pairs = [
        (first_index, second_index)
        for first_index, (_, first) in enumerate(terminal_entries)
        for second_index, (_, second) in enumerate(
            terminal_entries[first_index + 1 :], first_index + 1
        )
        if _can_coalesce_completion(first, second)
    ]
    paired: dict[int, int] = {}

    identity_candidates = [
        (first_index, second_index)
        for first_index, second_index in candidate_pairs
        if (first_id := _response_id(terminal_entries[first_index][1])) is not None
        and first_id == _response_id(terminal_entries[second_index][1])
    ]
    identity_neighbors: dict[int, list[int]] = {}
    for first_index, second_index in identity_candidates:
        identity_neighbors.setdefault(first_index, []).append(second_index)
        identity_neighbors.setdefault(second_index, []).append(first_index)
    for first_index, second_index in identity_candidates:
        if (
            len(identity_neighbors[first_index]) == 1
            and len(identity_neighbors[second_index]) == 1
        ):
            paired[first_index] = second_index
            paired[second_index] = first_index

    remaining = {
        terminal_index
        for terminal_index in range(len(terminal_entries))
        if terminal_index not in paired
    }

    def has_intervening_request(first_index: int, second_index: int) -> bool:
        first_event_index = terminal_entries[first_index][0]
        second_event_index = terminal_entries[second_index][0]
        lower, upper = sorted((first_event_index, second_event_index))
        return any(_is_relevant_request(event) for event in events[lower + 1 : upper])

    fallback_candidates = [
        (first_index, second_index)
        for first_index, second_index in candidate_pairs
        if first_index in remaining
        and second_index in remaining
        and _response_id(terminal_entries[first_index][1]) is None
        and _response_id(terminal_entries[second_index][1]) is None
        and _within_completion_fallback_window(
            terminal_entries[first_index][1], terminal_entries[second_index][1]
        )
        and not has_intervening_request(first_index, second_index)
    ]
    fallback_neighbors: dict[int, list[int]] = {}
    for first_index, second_index in fallback_candidates:
        fallback_neighbors.setdefault(first_index, []).append(second_index)
        fallback_neighbors.setdefault(second_index, []).append(first_index)
    for first_index, second_index in fallback_candidates:
        if (
            second_index == first_index + 1
            and len(fallback_neighbors[first_index]) == 1
            and len(fallback_neighbors[second_index]) == 1
        ):
            paired[first_index] = second_index
            paired[second_index] = first_index

    reference_groups: list[list[TelemetryEvent]] = []
    consumed: set[int] = set()
    for terminal_index, (_, event) in enumerate(terminal_entries):
        if terminal_index in consumed:
            continue
        references = [event]
        if (partner_index := paired.get(terminal_index)) is not None:
            references.append(terminal_entries[partner_index][1])
            references.sort(
                key=lambda reference: (
                    reference.timestamp_ns is None,
                    reference.timestamp_ns or 0,
                    reference.source_path,
                    reference.record_index,
                )
            )
            consumed.add(partner_index)
        consumed.add(terminal_index)
        reference_groups.append(references)

    groups: list[CompletionGroup] = []
    for references in reference_groups:
        valid_boundary_references = [
            reference for reference in references if reference.timestamp_ns is not None
        ]
        boundary_reference = min(
            valid_boundary_references or references,
            key=lambda event: (
                event.timestamp_ns is None,
                event.timestamp_ns or 0,
                event.source_path,
                event.record_index,
            ),
        )
        attributes: dict[str, Any] = {}
        for reference in sorted(
            references,
            key=lambda event: (
                event.name == "codex.sse_event",
                event.name == "codex.sse_event" and _has_token_attributes(event),
            ),
        ):
            attributes.update(
                {
                    key: value
                    for key, value in reference.attributes.items()
                    if value is not None
                }
            )
        groups.append(
            CompletionGroup(
                event=TelemetryEvent(
                    # The earliest native terminal defines request partitioning and
                    # session-item alignment. Later SSE mirrors may enrich metadata,
                    # but must never move the logical response boundary.
                    name=boundary_reference.name,
                    timestamp_ns=boundary_reference.timestamp_ns,
                    timestamp=boundary_reference.timestamp,
                    attributes=attributes,
                    source_path=boundary_reference.source_path,
                    record_index=boundary_reference.record_index,
                ),
                references=tuple(references),
            )
        )
    groups.sort(
        key=lambda group: (
            group.event.timestamp_ns is None,
            group.event.timestamp_ns or 0,
            group.event.source_path,
            group.event.record_index,
        )
    )
    return groups


def _is_relevant_request(event: TelemetryEvent) -> bool:
    if event.name not in _REQUEST_NAMES:
        return False
    endpoint = (
        _text(_first(event.attributes, "endpoint", "url", "path")) or ""
    ).lower()
    if endpoint in {"", "unknown"}:
        return True
    if "models" in endpoint or "compact" in endpoint:
        return False
    return "response" in endpoint


def _extract_error_fields(attributes: dict[str, Any]) -> dict[str, Any] | None:
    """Normalize flattened or OTLP kvlist error attributes without losing shape."""
    raw_error = _first(attributes, "error", "response.error")
    error_mapping = raw_error if isinstance(raw_error, dict) else {}
    message = _text(
        _first(attributes, "error.message", "response.error.message")
    ) or _text(error_mapping.get("message"))
    if message is None and not isinstance(raw_error, dict):
        message = _text(raw_error)
    code = _text(_first(attributes, "error.code", "response.error.code")) or _text(
        error_mapping.get("code")
    )
    error_type = _text(
        _first(attributes, "error.type", "response.error.type")
    ) or _text(error_mapping.get("type"))
    if not error_mapping and all(
        value is None for value in (message, code, error_type)
    ):
        return None
    return {
        "message": message,
        "code": code,
        "type": error_type,
        "source": (
            "structured_error_mapping"
            if error_mapping
            else "flattened_error_attributes"
        ),
    }


def _request_error_details(event: TelemetryEvent) -> dict[str, Any] | None:
    fields = _extract_error_fields(event.attributes)
    if fields is None:
        return None
    return {
        "message": fields["message"],
        "code": fields["code"],
        "type": fields["type"],
        "provenance": f"otel_request_{fields['source']}",
    }


def _request_success(event: TelemetryEvent) -> bool | None:
    if _request_error_details(event) is not None:
        return False
    status = _integer(
        _first(event.attributes, "http.response.status_code", "status_code")
    )
    if status is not None and not 200 <= status < 300:
        return False
    reported = _first(event.attributes, "success")
    if isinstance(reported, bool):
        return reported
    if isinstance(reported, str):
        normalized = reported.strip().lower()
        if normalized == "true":
            return True
        if normalized == "false":
            return False
    if status is not None:
        return True
    return None


def _request_failed(event: TelemetryEvent) -> bool:
    return _request_success(event) is False


def _select_attempts(candidates: list[TelemetryEvent]) -> list[TelemetryEvent]:
    """Select the primary request plus contiguous failed retry attempts.

    Stopping at an earlier successful request prevents a successful WebSocket warmup
    from extending the next model generation's measured interval.
    """
    if not candidates:
        return []
    selected = [candidates[-1]]
    for candidate in reversed(candidates[:-1]):
        if not _request_failed(candidate):
            break
        selected.append(candidate)
    return list(reversed(selected))


def _request_record(event: TelemetryEvent) -> dict[str, Any]:
    attrs = event.attributes
    error_details = _request_error_details(event)
    duration_ms = _number(_first(attrs, "duration_ms", "request.duration_ms"))
    if duration_ms is not None and duration_ms < 0:
        duration_ms = None
    reconstructed_start_ns = (
        event.timestamp_ns - int(duration_ms * 1_000_000)
        if event.timestamp_ns is not None and duration_ms is not None
        else None
    )
    started_ns = (
        reconstructed_start_ns
        if reconstructed_start_ns is not None and reconstructed_start_ns > 0
        else None
    )
    return {
        "attempt": _integer(_first(attrs, "attempt")),
        "request_id": _text(
            _first(attrs, "request.id", "request_id", "auth.request_id")
        ),
        "started_at": _format_timestamp(started_ns),
        "request_event_at": event.timestamp,
        "request_header_duration_ms": duration_ms,
        "http_status_code": _integer(
            _first(attrs, "http.response.status_code", "status_code")
        ),
        "success": _request_success(event),
        "error": error_details["message"] if error_details is not None else None,
        "error_details": error_details,
        "endpoint": _text(_first(attrs, "endpoint", "url", "path")),
        "otel_reference": _event_reference(event),
        "_started_ns": started_ns,
    }


def _event_reference(event: TelemetryEvent) -> dict[str, Any]:
    return {
        "event_name": event.name,
        "event_timestamp": event.timestamp,
        "raw_payload": event.source_path,
        "log_record_index": event.record_index,
    }


def _alignment_for_loop(
    session_items: list[SessionItem],
    used_items: set[tuple[str, int]],
    conversation_id: str | None,
    lower_bound_ns: int | None,
    completed_ns: int | None,
    next_request_started_ns: int | None,
) -> dict[str, Any]:
    aligned: list[SessionItem] = []
    if lower_bound_ns is not None:
        for item in session_items:
            key = (item.source_file, item.line)
            if key in used_items or item.timestamp_ns is None:
                continue
            if conversation_id and item.conversation_id not in {None, conversation_id}:
                continue
            if (
                next_request_started_ns is not None
                and item.timestamp_ns >= next_request_started_ns
            ):
                continue
            if lower_bound_ns is not None and item.timestamp_ns < lower_bound_ns:
                continue
            aligned.append(item)
            used_items.add(key)

    references = [
        {
            "session_file": item.source_file,
            "line": item.line,
            "item_type": item.item_type,
            "payload_id": item.payload_id,
            "call_id": item.call_id,
            "timestamp": item.timestamp,
        }
        for item in aligned
    ]
    grouped: dict[str, list[int]] = {}
    for item in aligned:
        grouped.setdefault(item.source_file, []).append(item.line)
    ranges = [
        {
            "session_file": source_file,
            "start_line": min(lines),
            "end_line": max(lines),
        }
        for source_file, lines in sorted(grouped.items())
    ]
    if not aligned:
        confidence = "none"
    elif (
        lower_bound_ns is not None
        and completed_ns is not None
        and conversation_id
        and all(item.conversation_id == conversation_id for item in aligned)
    ):
        confidence = "high"
    else:
        confidence = "medium"
    return {
        "references": references,
        "ranges": ranges,
        "confidence": confidence,
        "provenance": "native_session_jsonl_output_items_between_request_starts",
        "interval_started_at": _format_timestamp(lower_bound_ns),
        "interval_completed_at": _format_timestamp(completed_ns),
        "alignment_window_end_at": _format_timestamp(next_request_started_ns),
        "alignment_window_end_exclusive": next_request_started_ns is not None,
    }


def _token_counters(event: TelemetryEvent) -> dict[str, int | None]:
    attrs = event.attributes
    return {
        "input_tokens": _integer(
            _first(attrs, "input_token_count", "gen_ai.usage.input_tokens")
        ),
        "output_tokens": _integer(
            _first(attrs, "output_token_count", "gen_ai.usage.output_tokens")
        ),
        "cached_input_tokens": _integer(
            _first(
                attrs,
                "cached_token_count",
                "gen_ai.usage.cache_read.input_tokens",
            )
        ),
        "cache_write_input_tokens": _integer(
            _first(
                attrs,
                "cache_write_token_count",
                "gen_ai.usage.cache_write.input_tokens",
            )
        ),
        "reasoning_output_tokens": _integer(
            _first(
                attrs, "reasoning_token_count", "codex.usage.reasoning_output_tokens"
            )
        ),
        "tool_tokens": _integer(
            _first(attrs, "tool_token_count", "gen_ai.usage.tool_tokens")
        ),
    }


def _terminal_error(
    event: TelemetryEvent, references: tuple[TelemetryEvent, ...]
) -> dict[str, Any] | None:
    kind = _terminal_kind(event)
    fields = _extract_error_fields(event.attributes)
    if kind in _SUCCESS_TERMINAL_KINDS and fields is None:
        return None
    return {
        "message": fields["message"] if fields is not None else None,
        "code": fields["code"] if fields is not None else None,
        "type": fields["type"] if fields is not None else None,
        "provenance": (
            "otel_terminal_event_error_attributes"
            if fields is not None
            else "otel_terminal_event_kind"
        ),
        "otel_references": [_event_reference(reference) for reference in references],
    }


def build_loop_timing(raw_dir: Path, sessions_dir: Path) -> dict[str, Any]:
    """Build the versioned loop artifact from raw OTLP payloads and session JSONL."""
    events, diagnostics = _load_telemetry(raw_dir)
    session_items, malformed_session_lines = _load_session_items(sessions_dir)
    diagnostics["malformed_session_jsonl_line_count"] = malformed_session_lines
    diagnostics["irrelevant_request_count"] = sum(
        event.name in _REQUEST_NAMES and not _is_relevant_request(event)
        for event in events
    )

    pending_requests: list[TelemetryEvent] = []
    ttft_events: list[TelemetryEvent] = []
    terminal_events: list[TelemetryEvent] = []
    for event in events:
        if _is_relevant_request(event):
            pending_requests.append(event)
        elif event.name == "codex.turn_ttft":
            ttft_events.append(event)
        elif _is_terminal(event):
            terminal_events.append(event)
    completions = _coalesce_completions(events)

    loops: list[dict[str, Any]] = []
    used_requests: set[tuple[str, int]] = set()
    used_ttft_events: set[tuple[str, int]] = set()
    used_items: set[tuple[str, int]] = set()
    skipped_empty = 0
    previous_completion_by_conversation: dict[str | None, int] = {}

    for completion_group in completions:
        completion = completion_group.event
        conversation_id = _conversation_id(completion)
        candidates = [
            request
            for request in pending_requests
            if (request.source_path, request.record_index) not in used_requests
            and request.timestamp_ns is not None
            and completion.timestamp_ns is not None
            and request.timestamp_ns <= completion.timestamp_ns
            and (
                conversation_id is None
                or _conversation_id(request) in {None, conversation_id}
            )
            and (
                previous_completion_by_conversation.get(conversation_id) is None
                or request.timestamp_ns
                > previous_completion_by_conversation[conversation_id]
            )
        ]
        attempts = _select_attempts(candidates)
        for request in attempts:
            used_requests.add((request.source_path, request.record_index))
        request_records = [_request_record(request) for request in attempts]
        started_values = [
            record["_started_ns"]
            for record in request_records
            if record["_started_ns"] is not None
        ]
        started_ns = min(started_values) if started_values else None
        primary_started_ns = (
            request_records[-1]["_started_ns"] if request_records else None
        )
        lower_bound_ns = started_ns
        if lower_bound_ns is None:
            lower_bound_ns = previous_completion_by_conversation.get(conversation_id)
        next_request_started_values = []
        if completion.timestamp_ns is not None:
            for request in pending_requests:
                if request.timestamp_ns is None:
                    continue
                if request.timestamp_ns <= completion.timestamp_ns:
                    continue
                if conversation_id and _conversation_id(request) not in {
                    None,
                    conversation_id,
                }:
                    continue
                request_started_ns = _request_record(request)["_started_ns"]
                if (
                    request_started_ns is not None
                    and request_started_ns >= completion.timestamp_ns
                ):
                    next_request_started_values.append(request_started_ns)
        next_request_started_ns = (
            min(next_request_started_values) if next_request_started_values else None
        )
        alignment = _alignment_for_loop(
            session_items,
            used_items,
            conversation_id,
            lower_bound_ns,
            completion.timestamp_ns,
            next_request_started_ns,
        )
        tokens = _token_counters(completion)
        terminal_kind = _terminal_kind(completion)
        terminal_error = _terminal_error(completion, completion_group.references)
        terminal_success = (
            terminal_kind in _SUCCESS_TERMINAL_KINDS and terminal_error is None
        )
        terminal_status = (
            "completed"
            if terminal_success
            else (
                "completed_with_error"
                if terminal_kind in _SUCCESS_TERMINAL_KINDS
                else _FAILURE_TERMINAL_STATUSES.get(terminal_kind or "", "error")
            )
        )
        completion_error = (
            terminal_error["message"] if terminal_error is not None else None
        )
        has_websocket_completion = any(
            reference.name in _WEBSOCKET_COMPLETION_NAMES
            for reference in completion_group.references
        )
        empty_or_websocket_warmup = tokens["output_tokens"] == 0 or (
            tokens["output_tokens"] is None and has_websocket_completion
        )
        if (
            terminal_success
            and completion_error is None
            and empty_or_websocket_warmup
            and not alignment["references"]
        ):
            skipped_empty += 1
            if completion.timestamp_ns is not None:
                previous_completion_by_conversation[conversation_id] = (
                    completion.timestamp_ns
                )
            continue

        matched_ttft_event: TelemetryEvent | None = None
        if primary_started_ns is not None and completion.timestamp_ns is not None:
            ttft_candidates = [
                event
                for event in ttft_events
                if (event.source_path, event.record_index) not in used_ttft_events
                and event.timestamp_ns is not None
                and primary_started_ns <= event.timestamp_ns <= completion.timestamp_ns
                and (
                    conversation_id is None
                    or _conversation_id(event) in {None, conversation_id}
                )
            ]
            if ttft_candidates:
                matched_ttft_event = min(
                    ttft_candidates,
                    key=lambda event: (
                        _conversation_id(event) != conversation_id,
                        event.timestamp_ns or 0,
                    ),
                )
                used_ttft_events.add(
                    (matched_ttft_event.source_path, matched_ttft_event.record_index)
                )

        native_ttft_ms = _number(_first(completion.attributes, "ttft_ms"))
        native_first_token_ns = (
            primary_started_ns + int(native_ttft_ms * 1_000_000)
            if primary_started_ns is not None
            and native_ttft_ms is not None
            and native_ttft_ms >= 0
            else None
        )
        native_ttft_is_valid = (
            native_first_token_ns is not None
            and completion.timestamp_ns is not None
            and primary_started_ns is not None
            and primary_started_ns <= native_first_token_ns <= completion.timestamp_ns
        )
        if native_ttft_is_valid:
            ttft_ms = native_ttft_ms
            first_token_ns = native_first_token_ns
            ttft_provenance = "response.completed.ttft_ms"
            first_token_provenance = "primary_request_start_plus_native_ttft_ms"
        elif (
            matched_ttft_event is not None
            and matched_ttft_event.timestamp_ns is not None
            and primary_started_ns is not None
        ):
            first_token_ns = matched_ttft_event.timestamp_ns
            ttft_ms = round(
                (first_token_ns - primary_started_ns) / 1_000_000,
                3,
            )
            ttft_provenance = (
                "codex.turn_ttft.event_timestamp_minus_primary_request_start"
            )
            first_token_provenance = "codex.turn_ttft.event_timestamp"
        else:
            ttft_ms = None
            first_token_ns = None
            ttft_provenance = None
            first_token_provenance = None

        response_duration_ms = (
            round((completion.timestamp_ns - started_ns) / 1_000_000, 3)
            if completion.timestamp_ns is not None
            and started_ns is not None
            and completion.timestamp_ns >= started_ns
            else None
        )
        transport: str | None = None
        if attempts:
            transport = (
                "websocket"
                if attempts[-1].name == "codex.websocket_request"
                else "http"
            )
        errors = [
            record["error"] for record in request_records if record["error"] is not None
        ]
        if completion_error is not None:
            errors.append(completion_error)
        if not attempts:
            pairing_confidence = "none"
        elif conversation_id and all(
            _conversation_id(request) == conversation_id for request in attempts
        ):
            pairing_confidence = "high"
        else:
            pairing_confidence = "medium"
        for record in request_records:
            record.pop("_started_ns", None)

        loops.append(
            {
                "loop_id": "",  # assigned after chronological ordering
                "conversation_id": conversation_id,
                "response_id": _response_id(completion),
                "transport": transport,
                "started_at": _format_timestamp(started_ns),
                "completed_at": completion.timestamp,
                "terminal_kind": terminal_kind,
                "terminal_status": terminal_status,
                "terminal_success": terminal_success,
                "terminal_error": terminal_error,
                "response_duration_ms": response_duration_ms,
                "ttft_ms": ttft_ms,
                "first_token_at": _format_timestamp(first_token_ns),
                "pairing_confidence": pairing_confidence,
                "pairing_provenance": (
                    "last_request_plus_contiguous_failed_retries_before_completion"
                    if attempts
                    else None
                ),
                "request_attempt_count": len(request_records),
                "request_attempts": request_records,
                "errors": errors,
                "completion_error": completion_error,
                "completion_tokens": tokens,
                "completion_otel_reference": _event_reference(completion),
                "completion_otel_references": [
                    _event_reference(reference)
                    for reference in completion_group.references
                ],
                "turn_ttft_otel_reference": (
                    _event_reference(matched_ttft_event)
                    if matched_ttft_event is not None
                    else None
                ),
                "item_alignment": alignment,
                "timing_provenance": {
                    "start": "request_event_timestamp_minus_duration_ms"
                    if started_ns is not None
                    else None,
                    "end": (
                        f"{terminal_kind}_event_timestamp"
                        if completion.timestamp_ns is not None
                        and terminal_kind is not None
                        else None
                    ),
                    "ttft": ttft_provenance,
                    "first_token_at": first_token_provenance,
                },
                "_completed_ns": completion.timestamp_ns,
            }
        )
        if completion.timestamp_ns is not None:
            previous_completion_by_conversation[conversation_id] = (
                completion.timestamp_ns
            )

    loops.sort(
        key=lambda loop: (
            loop["_completed_ns"] is None,
            loop["_completed_ns"] or 0,
            loop["conversation_id"] or "",
        )
    )
    for index, loop in enumerate(loops, start=1):
        loop["loop_id"] = f"loop-{index:04d}"
        loop.pop("_completed_ns", None)

    completed_events = [
        event
        for event in terminal_events
        if _terminal_kind(event) in _SUCCESS_TERMINAL_KINDS
    ]
    completed_groups = [
        group
        for group in completions
        if _terminal_kind(group.event) in _SUCCESS_TERMINAL_KINDS
    ]
    diagnostics["response_terminal_event_count"] = len(terminal_events)
    diagnostics["response_terminal_count"] = len(completions)
    diagnostics["coalesced_terminal_event_count"] = len(terminal_events) - len(
        completions
    )
    diagnostics["response_completed_event_count"] = len(completed_events)
    diagnostics["response_completed_count"] = len(completed_groups)
    diagnostics["coalesced_completion_event_count"] = len(completed_events) - len(
        completed_groups
    )
    diagnostics["skipped_empty_completion_count"] = skipped_empty
    diagnostics["unmatched_request_count"] = sum(
        (event.source_path, event.record_index) not in used_requests
        for event in pending_requests
    )
    diagnostics["unaligned_output_item_count"] = len(session_items) - len(used_items)
    diagnostics["unmatched_turn_ttft_count"] = len(ttft_events) - len(used_ttft_events)
    diagnostics["loop_count"] = len(loops)
    return {
        "schema_version": SCHEMA_VERSION,
        "generated_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
        "source": {
            "telemetry": "Codex native OTel OTLP/HTTP JSON logs",
            "raw_payload_directory": raw_dir.name,
            "session_jsonl_directory": sessions_dir.name,
        },
        "loops": loops,
        "diagnostics": diagnostics,
    }


class RawPayloadStore:
    """Thread-safe, loss-minimizing storage for exact OTLP request bodies."""

    def __init__(self, raw_dir: Path):
        self.raw_dir = raw_dir
        self.raw_dir.mkdir(parents=True, exist_ok=True)
        self.index_path = raw_dir / "requests.jsonl"
        self._lock = threading.Lock()
        existing = []
        for path in raw_dir.glob("[0-9]*.json*"):
            sequence = path.name.split(".", 1)[0]
            if sequence.isdigit():
                existing.append(int(sequence))
        self._counter = max(existing, default=0)

    def write(
        self,
        body: bytes,
        *,
        content_encoding: str | None,
        accepted: bool,
        http_status: int,
        validation_status: str,
    ) -> Path:
        with self._lock:
            self._counter += 1
            is_gzip = bool(
                content_encoding and content_encoding.strip().lower() == "gzip"
            )
            suffix = ".json.gz" if is_gzip else ".json"
            path = self.raw_dir / f"{self._counter:08d}{suffix}"
            temporary = path.with_name(path.name + ".tmp")
            temporary.write_bytes(body)
            temporary.replace(path)
            metadata = {
                "sequence": self._counter,
                "path": path.name,
                "received_at": datetime.now(UTC).isoformat().replace("+00:00", "Z"),
                "content_length": len(body),
                "content_encoding": content_encoding,
                "parser_decodes_content_encoding": is_gzip,
                "accepted": accepted,
                "http_status": http_status,
                "validation_status": validation_status,
                "sha256": hashlib.sha256(body).hexdigest(),
            }
            prior = ""
            if self.index_path.exists():
                try:
                    prior = self.index_path.read_text(encoding="utf-8")
                except OSError:
                    prior = ""
            self.index_path.write_text(
                prior + json.dumps(metadata, sort_keys=True) + "\n", encoding="utf-8"
            )
            return path


def process_otlp_request(
    payload_store: RawPayloadStore,
    *,
    path: str,
    body: bytes,
    content_encoding: str | None = None,
) -> tuple[int, dict[str, Any]]:
    """Validate and store one endpoint request, independently of the HTTP socket."""
    if path != "/v1/logs":
        return 404, {"error": "only /v1/logs is accepted"}
    decoded_body = body
    if content_encoding:
        if content_encoding.strip().lower() != "gzip":
            status = 415
            validation_status = "unsupported_content_encoding"
            response = {"error": "unsupported content encoding"}
        else:
            try:
                decoded_body = gzip.decompress(body)
            except (OSError, EOFError):
                status = 400
                validation_status = "invalid_gzip"
                response = {"error": "invalid gzip payload"}
            else:
                status, validation_status, response = _validate_otlp_json(decoded_body)
    else:
        status, validation_status, response = _validate_otlp_json(decoded_body)
    payload_store.write(
        body,
        content_encoding=content_encoding,
        accepted=status == 200,
        http_status=status,
        validation_status=validation_status,
    )
    return status, response


def _validate_otlp_json(body: bytes) -> tuple[int, str, dict[str, Any]]:
    try:
        payload = json.loads(body)
    except (UnicodeDecodeError, json.JSONDecodeError):
        return 400, "malformed_json", {"error": "malformed OTLP JSON"}
    if not isinstance(payload, dict):
        return 400, "invalid_root", {"error": "OTLP JSON root must be an object"}
    return 200, "accepted", {"partialSuccess": {}}


class OtlpLogHandler(BaseHTTPRequestHandler):
    """Minimal OTLP/HTTP JSON logs endpoint; other endpoints are rejected."""

    server: OtlpLogServer

    def log_message(self, format: str, *args: Any) -> None:
        return

    def _reply(self, status: int, payload: dict[str, Any]) -> None:
        body = json.dumps(payload, separators=(",", ":")).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        if self.path == "/ready":
            self._reply(200, {"ready": True})
        else:
            self._reply(404, {"error": "not found"})

    def do_POST(self) -> None:
        if self.path != "/v1/logs":
            self._reply(404, {"error": "only /v1/logs is accepted"})
            return
        try:
            content_length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self._reply(411, {"error": "valid Content-Length required"})
            return
        if content_length < 0 or content_length > _MAX_BODY_BYTES:
            self._reply(413, {"error": "payload too large"})
            return
        body = self.rfile.read(content_length)
        content_encoding = self.headers.get("Content-Encoding")
        status, response = process_otlp_request(
            self.server.payload_store,
            path=self.path,
            body=body,
            content_encoding=content_encoding,
        )
        self._reply(status, response)


class OtlpLogServer(ThreadingHTTPServer):
    """HTTP server carrying the payload store used by request handlers."""

    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, address: tuple[str, int], raw_dir: Path):
        super().__init__(address, OtlpLogHandler)
        self.payload_store = RawPayloadStore(raw_dir)


def serve(raw_dir: Path, ready_file: Path, pid_file: Path, port: int) -> None:
    """Serve locally until SIGTERM/SIGINT, never binding beyond loopback."""
    server = OtlpLogServer((COLLECTOR_HOST, port), raw_dir)
    stop = threading.Event()

    def request_stop(_signum: int, _frame: Any) -> None:
        stop.set()

    signal.signal(signal.SIGTERM, request_stop)
    signal.signal(signal.SIGINT, request_stop)
    pid_file.parent.mkdir(parents=True, exist_ok=True)
    pid_file.write_text(str(os.getpid()), encoding="utf-8")
    ready_file.write_text("ready\n", encoding="utf-8")
    server.timeout = 0.2
    try:
        while not stop.is_set():
            server.handle_request()
    finally:
        server.server_close()
        ready_file.unlink(missing_ok=True)
        pid_file.unlink(missing_ok=True)


def check_ready(url: str) -> bool:
    """Check readiness with an opener that cannot consult proxy environment vars."""
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(url, timeout=0.5) as response:
            return response.status == 200
    except (OSError, urllib.error.URLError):
        return False


def wait_for_idle(
    index_path: Path, quiet_seconds: float, timeout_seconds: float
) -> None:
    """Give Codex's shutdown exporter time to deliver its final batch."""
    deadline = time.monotonic() + timeout_seconds
    last_signature: tuple[int, int] | None = None
    quiet_since = time.monotonic()
    while time.monotonic() < deadline:
        try:
            stat = index_path.stat()
            signature = (stat.st_mtime_ns, stat.st_size)
        except OSError:
            signature = (-1, -1)
        if signature != last_signature:
            last_signature = signature
            quiet_since = time.monotonic()
        if time.monotonic() - quiet_since >= quiet_seconds:
            return
        time.sleep(0.05)


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser()
    subparsers = parser.add_subparsers(dest="command", required=True)
    serve_parser = subparsers.add_parser("serve")
    serve_parser.add_argument("--raw-dir", type=Path, required=True)
    serve_parser.add_argument("--ready-file", type=Path, required=True)
    serve_parser.add_argument("--pid-file", type=Path, required=True)
    serve_parser.add_argument("--port", type=int, default=4318)
    check_parser = subparsers.add_parser("check")
    check_parser.add_argument("--url", default=f"http://{COLLECTOR_HOST}:4318/ready")
    wait_parser = subparsers.add_parser("wait-for-idle")
    wait_parser.add_argument("--index", type=Path, required=True)
    wait_parser.add_argument("--quiet-seconds", type=float, default=1.0)
    wait_parser.add_argument("--timeout-seconds", type=float, default=5.0)
    parse_parser = subparsers.add_parser("parse")
    parse_parser.add_argument("--raw-dir", type=Path, required=True)
    parse_parser.add_argument("--sessions-dir", type=Path, required=True)
    parse_parser.add_argument("--output", type=Path, required=True)
    return parser


def main() -> int:
    args = _parser().parse_args()
    if args.command == "serve":
        serve(args.raw_dir, args.ready_file, args.pid_file, args.port)
        return 0
    if args.command == "check":
        return 0 if check_ready(args.url) else 1
    if args.command == "wait-for-idle":
        wait_for_idle(args.index, args.quiet_seconds, args.timeout_seconds)
        return 0
    if args.command == "parse":
        artifact = build_loop_timing(args.raw_dir, args.sessions_dir)
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(
            json.dumps(artifact, indent=2, sort_keys=True) + "\n", encoding="utf-8"
        )
        return 0
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
