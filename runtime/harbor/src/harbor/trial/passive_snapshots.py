"""Host-only snapshot scheduling, separate from agent-visible process rewards.

The environment must provision a complete COW scope before agent execution and
provide a synchronous capture callback. This observer never executes a verifier,
sends an agent message, stops a process or changes an execution clock/timeout.
"""

from __future__ import annotations

import asyncio
import json
import logging
import math
import time
from collections.abc import Callable
from pathlib import Path
from typing import Any


def validate_schedule(points: list[float], budget: float | None) -> None:
    if budget is None or not math.isfinite(budget) or budget <= 0:
        raise ValueError("passive snapshots require a finite positive agent budget")
    if any(not math.isfinite(x) or x <= 0 or x >= budget for x in points):
        raise ValueError("snapshot times must be finite and strictly inside the budget")
    if points != sorted(set(points)):
        raise ValueError("snapshot times must be sorted and unique")


class PassiveSnapshots:
    def __init__(
        self,
        points: list[float],
        capture: Callable[..., Any],
        output: Path,
        logger: logging.Logger,
    ):
        self.points = points
        self.capture = capture
        self.output = output
        self.logger = logger
        self.records: list[dict] = []
        self.next_point = 0
        self._stop = asyncio.Event()
        self._monitor: asyncio.Task | None = None
        self._clock: Callable[[], float] = lambda: 0.0
        self._active_end: float | None = None
        self._last_submission: dict | None = None

    async def _save_capture(self, label: str, target: float, kind: str) -> dict:
        before = time.monotonic()
        record: dict = {
            "label": label,
            "kind": kind,
            "target_active_sec": target,
            "active_before_sec": self.active_sec(),
            "wall_before_unix_sec": time.time(),
        }
        try:
            # Capture is the ONLY potentially blocking operation here. Do not run
            # it on the event loop that owns the agent's streaming connection.
            result = await asyncio.to_thread(
                self.capture,
                label=label,
                target_active_sec=target,
                active_clock=self.active_sec,
            )
            record.update(status="captured_pending_validation", reference=str(result))
        except Exception as exc:  # noqa: BLE001 - observer failures must not interrupt agent execution
            record.update(status="evidence_missing", error_type=type(exc).__name__)
            self.logger.warning(
                "Passive snapshot %s failed: %s", label, type(exc).__name__
            )
        record.update(
            active_after_sec=self.active_sec(), elapsed_sec=time.monotonic() - before
        )
        self.records.append(record)
        return record

    def active_sec(self) -> float:
        return self._active_end if self._active_end is not None else self._clock()

    def begin_segment(self, clock: Callable[[], float]) -> None:
        if self._monitor is not None:
            raise RuntimeError("snapshot segment already running")
        self._clock = clock
        self._active_end = None
        self._stop = asyncio.Event()
        self._monitor = asyncio.create_task(
            self._watch(), name="passive-artifact-snapshots"
        )

    async def _watch(self) -> None:
        while not self._stop.is_set():
            if (
                self.next_point < len(self.points)
                and self.active_sec() >= self.points[self.next_point]
            ):
                index = self.next_point
                self.next_point += 1  # never retry later state as an earlier cutoff
                await self._save_capture(
                    f"timed-{index:02d}", self.points[index], "timed"
                )
            else:
                if self.next_point >= len(self.points):
                    await self._stop.wait()
                    return
                # The active clock advances at wall-clock rate within a segment.
                # Sleep to the next deadline, interrupted by submission; do not
                # wake the host 100 times per second for a two-hour run.
                delay = max(0.0, self.points[self.next_point] - self.active_sec())
                try:
                    await asyncio.wait_for(self._stop.wait(), timeout=delay)
                except TimeoutError:
                    pass

    async def end_segment(self, active_end: float, phase: int) -> None:
        # Freeze only the observer's accounting; never adjust agent budget state.
        self._active_end = active_end
        self._stop.set()
        if self._monitor is not None:
            await self._monitor  # drain COW work before verifier can mutate files
            self._monitor = None
        self._last_submission = await self._save_capture(
            f"submission-{phase:03d}", active_end, "pre_verifier_submission"
        )

    def finalize(self) -> None:
        references = []
        for index, target in enumerate(self.points):
            existing = next(
                (x for x in self.records if x["label"] == f"timed-{index:02d}"), None
            )
            if existing is not None:
                references.append(existing)
            elif (
                self._last_submission is not None
                and target >= self._last_submission["target_active_sec"]
            ):
                references.append(
                    {
                        "target_active_sec": target,
                        "kind": "early_terminal_carry_forward",
                        "status": self._last_submission["status"],
                        "source": self._last_submission,
                    }
                )
            else:
                references.append(
                    {
                        "target_active_sec": target,
                        "status": "evidence_missing",
                        "reason": "timepoint_not_captured",
                    }
                )
        try:
            self.output.mkdir(parents=True, exist_ok=True)
            path = self.output / "index.json"
            with path.open("x") as handle:
                json.dump(
                    {
                        "schema_version": 1,
                        "protocol_accepted": False,
                        "timing_semantics": "actual_capture_interval_not_exact_cutoff",
                        "checkpoints": references,
                        "final": self._last_submission,
                        "captures": self.records,
                    },
                    handle,
                    indent=2,
                )
                handle.write("\n")
        except OSError as exc:
            self.logger.warning(
                "Passive snapshot index unavailable: %s", type(exc).__name__
            )
