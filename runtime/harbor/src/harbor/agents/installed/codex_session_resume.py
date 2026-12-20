"""Restore only a trial's rollout, and export line-preserving per-phase deltas.

Standard-library-only helper executed in the task container. Credentials, native
transport payloads and global Codex databases are never restored from logs.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
from pathlib import Path
from uuid import UUID


def _session_file(directory: Path, session_id: str) -> Path:
    UUID(session_id)
    matches = []
    for path in directory.rglob("*.jsonl"):
        if path.is_symlink() or not path.resolve().is_relative_to(directory.resolve()):
            raise ValueError("Unsafe session path")
        with path.open() as handle:
            row = json.loads(handle.readline())
        if (
            row.get("type") == "session_meta"
            and row.get("payload", {}).get("id") == session_id
        ):
            matches.append(path)
    if len(matches) != 1:
        raise ValueError("Expected exactly one rollout for the specified session")
    return matches[0]


def prepare(logs: Path, codex_home: Path, session_id: str | None) -> None:
    offsets = {}
    prefixes = {}
    if session_id is not None:
        source = _session_file(logs / "sessions", session_id)
        relative = source.relative_to(logs / "sessions")
        target = codex_home / "sessions" / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, target)
        offsets[relative.as_posix()] = len(source.read_bytes().splitlines())
        prefixes[relative.as_posix()] = hashlib.sha256(source.read_bytes()).hexdigest()
    (logs / "codex_continuation.json").write_text(
        json.dumps(
            {
                "mode": "same_conversation",
                "resumed_session_id": session_id,
                "start_line_offsets": offsets,
                "start_prefix_sha256": prefixes,
                "history_scope": "cumulative",
                "item_scope": "session_delta",
                "status": "prepared",
            },
            indent=2,
        )
        + "\n"
    )


def finish(logs: Path, session_id: str | None) -> None:
    boundary_path = logs / "codex_continuation.json"
    boundary = json.loads(boundary_path.read_text())
    if session_id is None:
        threads = set()
        for line in (logs / "codex.txt").read_text().splitlines():
            try:
                row = json.loads(line)
            except ValueError:
                continue
            if isinstance(row, dict) and row.get("type") == "thread.started":
                threads.add(row.get("thread_id"))
        if len(threads) != 1:
            raise ValueError("No unique session available for partial capture")
        session_id = threads.pop()
        if not isinstance(session_id, str):
            raise ValueError("Invalid session ID")
    source = _session_file(logs / "sessions", session_id)
    relative = source.relative_to(logs / "sessions")
    lines = source.read_bytes().splitlines(keepends=True)
    offset = boundary["start_line_offsets"].get(relative.as_posix(), 0)
    if len(lines) < offset:
        raise ValueError("Resumed rollout was truncated")
    if (
        offset
        and hashlib.sha256(b"".join(lines[:offset])).hexdigest()
        != boundary["start_prefix_sha256"][relative.as_posix()]
    ):
        raise ValueError("Resumed rollout rewrote historical rows")
    if boundary["resumed_session_id"] not in (None, session_id):
        raise ValueError("Codex resumed a different session")
    delta = logs / "session_delta" / relative
    delta.parent.mkdir(parents=True, exist_ok=True)
    # Keep session_meta and original native line positions, but no prior Items.
    delta.write_bytes(
        b"".join(
            line if index == 0 or index >= offset else b"\n"
            for index, line in enumerate(lines)
        )
    )
    boundary.update(session_id=session_id, end_line=len(lines), status="captured")
    boundary_path.write_text(json.dumps(boundary, indent=2) + "\n")


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["prepare", "finish"])
    parser.add_argument("--logs", type=Path, required=True)
    parser.add_argument("--codex-home", type=Path, required=True)
    parser.add_argument("--session-id")
    args = parser.parse_args()
    if args.action == "prepare":
        prepare(args.logs, args.codex_home, args.session_id)
    else:
        finish(args.logs, args.session_id)


if __name__ == "__main__":
    main()
