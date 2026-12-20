"""Agent-visible active working-time contracts and clock tool."""

from __future__ import annotations

import json
from dataclasses import dataclass
from pathlib import PurePosixPath
from typing import Any

TOOL_RELATIVE_PATH = PurePosixPath(".ale/time_budget.py")
STATE_RELATIVE_PATH = PurePosixPath(".ale/time_budget_state.json")
FINAL_SUBMISSION_TAG = "<FINAL_SUBMISSION>"


def _display_seconds(value: float) -> int | float:
    return int(value) if value.is_integer() else value


@dataclass(frozen=True)
class AgentTimeBudget:
    """One agent-visible active working-time budget."""

    duration_s: float
    started_unix_s: float

    @classmethod
    def start(cls, duration_s: float, *, now_unix_s: float) -> AgentTimeBudget:
        if duration_s <= 0:
            raise ValueError(f"duration_s must be positive, got {duration_s}")
        return cls(duration_s=duration_s, started_unix_s=now_unix_s)

    @property
    def initial_deadline_unix_s(self) -> float:
        return self.started_unix_s + self.duration_s

    def prompt_contract(
        self,
        *,
        phase_started_unix_s: float,
        remaining_sec: float,
        is_continuation: bool = False,
        continue_until_timeout: bool = False,
    ) -> str:
        """Show the total budget initially and the remaining budget on continuation."""
        if remaining_sec < 0:
            raise ValueError(f"remaining_sec must be non-negative, got {remaining_sec}")
        budget_kind = "remaining" if is_continuation else "total"
        available_sec = remaining_sec if is_continuation else self.duration_s
        planning_instruction = (
            "Before continuing the task, update your plan based on your remaining "
            "time budget, "
            if is_continuation
            else "Before starting the task, create a plan based on your time budget, "
        )
        return (
            "TIME BUDGET:\n"
            f"You have a {budget_kind} time budget of "
            f"{_display_seconds(available_sec)} seconds to complete this task. "
            "You must proactively end the task before the "
            "deadline. If you exceed the time budget, the task will be considered "
            "failed. How you allocate the available time is "
            "up to you. Use all available time strategically to produce "
            "the best result you can.\n\n"
            f"{planning_instruction}"
            "specifying how much time you will allocate to each subtask.\n\n"
            "You can run .ale/time_budget.py to check the current time, elapsed "
            "working time, and remaining time budget. Check the "
            "time and your remaining time budget periodically as you work. If your "
            "actual execution progress differs from your plan, adjust your "
            "remaining plan and execution accordingly."
        )

    def state(
        self,
        *,
        active_elapsed_sec: float,
        segment_started_unix_s: float | None,
    ) -> dict[str, int | float | None]:
        """Build the state consumed by the in-environment clock tool."""
        if active_elapsed_sec < 0:
            raise ValueError(
                f"active_elapsed_sec must be non-negative, got {active_elapsed_sec}"
            )
        return {
            "budget_s": _display_seconds(self.duration_s),
            "started_unix_s": self.started_unix_s,
            "active_elapsed_s": active_elapsed_sec,
            "segment_started_unix_s": segment_started_unix_s,
        }


def verification_protocol_contract(*, continue_until_timeout: bool) -> str:
    """Describe the agent-visible verification opportunities for a timed trial."""
    if continue_until_timeout:
        return (
            "You can end your turn with a response containing <TEST_SUBMISSION> "
            "on a separate line to request verification of your current solution. "
            "If your solution does not pass verification and time remains, you "
            "can continue working. Verification time does not count toward your "
            "budget. To end the task, use "
            f"{FINAL_SUBMISSION_TAG} instead, on a separate line in your response."
        )
    return ""


def append_time_budget_contract(
    prompt: str,
    budget: AgentTimeBudget,
    *,
    continue_until_timeout: bool,
    phase_started_unix_s: float,
    remaining_sec: float,
    is_continuation: bool = False,
) -> str:
    """Append the budget prompt and, for continuation tasks, the submission sentence."""
    parts = [
        prompt.rstrip(),
        budget.prompt_contract(
            phase_started_unix_s=phase_started_unix_s,
            remaining_sec=remaining_sec,
            is_continuation=is_continuation,
            continue_until_timeout=continue_until_timeout,
        ),
    ]
    protocol = verification_protocol_contract(
        continue_until_timeout=continue_until_timeout
    )
    if protocol:
        parts.append(protocol)
    return "\n\n".join(parts)


def render_time_budget_tool() -> str:
    """Return the standalone active-time clock script shown to the agent."""
    return """#!/usr/bin/env python3
import json
import time
from datetime import datetime, timezone
from pathlib import Path

STATE_PATH = Path(__file__).with_name("time_budget_state.json")
STATE = json.loads(STATE_PATH.read_text(encoding="utf-8"))
now = time.time()
elapsed = max(0.0, float(STATE["active_elapsed_s"]))
segment_started = STATE.get("segment_started_unix_s")
if segment_started is not None:
    elapsed += max(0.0, now - float(segment_started))
budget = float(STATE["budget_s"])
remaining = max(0.0, budget - elapsed)
deadline = now + remaining
print(json.dumps({
    "budget_s": STATE["budget_s"],
    "started_unix_s": STATE["started_unix_s"],
    "deadline_unix_s": deadline,
    "now_unix_s": now,
    "now_utc": datetime.fromtimestamp(now, tz=timezone.utc).isoformat(),
    "deadline_utc": datetime.fromtimestamp(deadline, tz=timezone.utc).isoformat(),
    "elapsed_s": round(elapsed, 3),
    "remaining_s": round(remaining, 3),
}, sort_keys=True))
"""


def serialize_time_budget_state(state: dict[str, Any]) -> str:
    """Serialize state consistently for the environment and trial record."""
    return json.dumps(state, indent=2, sort_keys=True) + "\n"
