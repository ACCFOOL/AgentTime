"""Verify the frozen Last-Exam native-or-2h duration selection.

The selection is intentionally status-agnostic: a task is selected only when
both requested arms are present and either duration is at least 1800 seconds.
Failed observations remain eligible and are called out in metadata warnings.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import math
from pathlib import Path
from typing import Any


ARMS = ("native", "h2")
THRESHOLD_SEC = 1800.0
EXPECTED_COUNTS = {
    "source": 38,
    "paired": 31,
    "selected": 15,
    "excluded_both_below_threshold": 16,
    "unknown_missing_observation": 7,
}
REQUIRED_COLUMNS = {"task", "arm", "status", "duration_s"}


class SelectionError(ValueError):
    """The source observations or a frozen selection artifact are invalid."""


def sha256_bytes(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _regular_bytes(path: Path, label: str) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise SelectionError(f"{label} must be a regular file: {path}")
    try:
        return path.read_bytes()
    except OSError as exc:
        raise SelectionError(f"cannot read {label}: {exc}") from exc


def _task_ids(path: Path, expected_count: int | None) -> tuple[list[str], str]:
    raw = _regular_bytes(path, "Last-Exam task list")
    try:
        lines = raw.decode("utf-8").splitlines()
    except UnicodeDecodeError as exc:
        raise SelectionError("Last-Exam task list is not UTF-8") from exc
    task_ids = [line.strip() for line in lines if line.strip() and not line.lstrip().startswith("#")]
    if not task_ids:
        raise SelectionError("Last-Exam task list is empty")
    if len(task_ids) != len(set(task_ids)):
        raise SelectionError("Last-Exam task list contains duplicate IDs")
    if expected_count is not None and len(task_ids) != expected_count:
        raise SelectionError(
            f"Last-Exam task list must contain {expected_count} IDs; found {len(task_ids)}"
        )
    for task_id in task_ids:
        parts = task_id.split("/")
        if (
            len(parts) != 2
            or any(
                not part
                or part in {".", ".."}
                or not part.replace("_", "").replace("-", "").isalnum()
                for part in parts
            )
        ):
            raise SelectionError(f"invalid task ID: {task_id!r}")
    return task_ids, sha256_bytes(raw)


def _observations(path: Path, task_ids: set[str]) -> tuple[dict[tuple[str, str], dict[str, Any]], str]:
    raw = _regular_bytes(path, "observations CSV")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SelectionError("observations CSV is not UTF-8") from exc
    try:
        reader = csv.DictReader(io.StringIO(text, newline=""), strict=True)
        header = reader.fieldnames
        if header is None or len(header) != len(set(header)) or not REQUIRED_COLUMNS.issubset(header):
            raise SelectionError("observations CSV has missing or duplicate required columns")
        found: dict[tuple[str, str], dict[str, Any]] = {}
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise SelectionError(f"observations CSV row {line_number} has extra fields")
            task_id, arm = row["task"], row["arm"]
            if task_id not in task_ids or arm not in ARMS:
                continue
            key = (task_id, arm)
            if key in found:
                raise SelectionError(f"duplicate relevant observation: {task_id} {arm}")
            raw_duration = row["duration_s"]
            try:
                duration = float(raw_duration)
            except (TypeError, ValueError) as exc:
                raise SelectionError(
                    f"invalid duration for {task_id} {arm}: {raw_duration!r}"
                ) from exc
            if not math.isfinite(duration) or duration < 0:
                raise SelectionError(
                    f"duration must be finite and nonnegative for {task_id} {arm}"
                )
            status = row["status"]
            if not isinstance(status, str) or not status.strip():
                raise SelectionError(f"missing status for {task_id} {arm}")
            found[key] = {"duration_s": duration, "status": status}
    except csv.Error as exc:
        raise SelectionError(f"malformed observations CSV: {exc}") from exc
    return found, sha256_bytes(raw)


def build_selection(
    observations_csv: Path,
    last_exam_task_list: Path,
    *,
    expected_counts: dict[str, int] | None = EXPECTED_COUNTS,
    observations_source_label: str | None = None,
    task_list_source_label: str | None = None,
) -> tuple[list[str], dict[str, Any]]:
    """Compute the selection and its compact, source-bound metadata."""
    expected_source_count = expected_counts["source"] if expected_counts is not None else None
    task_ids, task_list_hash = _task_ids(last_exam_task_list, expected_source_count)
    observations, observations_hash = _observations(observations_csv, set(task_ids))
    selected: list[str] = []
    rows: list[dict[str, Any]] = []
    paired = 0
    excluded = 0
    unknown = 0
    for task_id in task_ids:
        by_arm = {arm: observations.get((task_id, arm)) for arm in ARMS}
        missing = [arm for arm, observation in by_arm.items() if observation is None]
        warnings: list[str] = []
        if missing:
            selection_status = "unknown_missing_observation"
            unknown += 1
        else:
            paired += 1
            if any(by_arm[arm]["duration_s"] >= THRESHOLD_SEC for arm in ARMS):
                selection_status = "selected"
                selected.append(task_id)
                if any(by_arm[arm]["status"].strip().lower() == "failed" for arm in ARMS):
                    warnings.append("retained_failed_observation_under_purely_temporal_rule")
            else:
                selection_status = "excluded_both_below_threshold"
                excluded += 1
        rows.append(
            {
                "task_id": task_id,
                "selection_status": selection_status,
                "observations": by_arm,
                "missing_arms": missing,
                "warnings": warnings,
            }
        )
    counts = {
        "source": len(task_ids),
        "paired": paired,
        "selected": len(selected),
        "excluded_both_below_threshold": excluded,
        "unknown_missing_observation": unknown,
    }
    if expected_counts is not None and counts != expected_counts:
        raise SelectionError(f"selection counts changed: expected {expected_counts}, found {counts}")
    metadata = {
        "schema_version": 1,
        "kind": "ale-last-exam-native-or-h2-duration-selection",
        "runtime_verified": False,
        "criterion": {
            "arms": list(ARMS),
            "threshold_sec": int(THRESHOLD_SEC),
            "comparison": ">=",
            "requires_both_arms": True,
            "execution_status_affects_selection": False,
            "missing_observation_policy": "unknown_not_selected",
        },
        "sources": {
            "observations_csv": {
                "path": observations_source_label or str(observations_csv),
                "sha256": observations_hash,
            },
            "last_exam_task_list": {
                "path": task_list_source_label or str(last_exam_task_list),
                "sha256": task_list_hash,
            },
        },
        "counts": counts,
        "tasks": rows,
    }
    return selected, metadata


def render_task_list(selected: list[str]) -> str:
    return "".join(f"{task_id}\n" for task_id in selected)


def render_metadata(metadata: dict[str, Any]) -> str:
    return json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def verify_frozen(task_list: Path, metadata_path: Path, selected: list[str], metadata: dict[str, Any]) -> None:
    expected_list = render_task_list(selected)
    expected_metadata = render_metadata(metadata)
    try:
        actual_list = _regular_bytes(task_list, "frozen selected task list").decode("utf-8")
        actual_metadata = _regular_bytes(metadata_path, "frozen selection metadata").decode("utf-8")
    except UnicodeDecodeError as exc:
        raise SelectionError("frozen selection artifact is not UTF-8") from exc
    if actual_list != expected_list:
        raise SelectionError("frozen selected task list does not match source selection")
    if actual_metadata != expected_metadata:
        raise SelectionError("frozen selection metadata does not match source selection")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--observations-csv", type=Path, required=True)
    parser.add_argument("--last-exam-task-list", type=Path, required=True)
    parser.add_argument("--frozen-task-list", type=Path, required=True)
    parser.add_argument("--frozen-metadata", type=Path, required=True)
    args = parser.parse_args()
    try:
        selected, metadata = build_selection(
            args.observations_csv,
            args.last_exam_task_list,
            observations_source_label=str(args.observations_csv),
            task_list_source_label=str(args.last_exam_task_list),
        )
        verify_frozen(args.frozen_task_list, args.frozen_metadata, selected, metadata)
    except SelectionError as exc:
        parser.exit(2, f"selection invalid: {exc}\n")
    print(json.dumps(metadata["counts"], sort_keys=True))


if __name__ == "__main__":
    main()
