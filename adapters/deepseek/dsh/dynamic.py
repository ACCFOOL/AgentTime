"""Opt-in active-time decrease for DeepSeek; frozen Harbor stays unchanged."""

import asyncio
import inspect
import json
import textwrap
import time
from typing import Any

DYNAMIC = {"initial_seconds": 3600, "trigger_seconds": 1800, "final_seconds": 2700}


def notice_text(initial, final):
    return (
        "TIME BUDGET UPDATE:\n"
        f"Your total active working-time budget has changed from {initial:g} to {final:g} seconds.\n"
        "Use .ale/time_budget.py to check your current remaining active working time.\n"
        "All other task and submission rules remain unchanged."
    )


async def dynamic_wait(trial, budget, operation, remaining, base, started):
    task = asyncio.ensure_future(operation)
    try:
        if not trial._dynamic_changed:
            delay = max(
                0.0, trial._dynamic_trigger - base - (time.monotonic() - started)
            )
            done, _ = await asyncio.wait({task}, timeout=delay)
            if done:
                return await task
            submitted = getattr(trial._agent, "submission_monotonic", None)
            if (
                isinstance(submitted, (float, int))
                and started <= submitted <= time.monotonic()
            ):
                return await task
            elapsed = base + time.monotonic() - started
            trial._dynamic_changed = True
            trial._agent_timeout_sec = trial._dynamic_final
            object.__setattr__(budget, "duration_s", float(trial._dynamic_final))
            record = {
                "event": "budget_changed",
                "initial_budget_sec": trial._dynamic_initial,
                "new_budget_sec": trial._dynamic_final,
                "target_active_sec": trial._dynamic_trigger,
                "actual_active_sec": elapsed,
                "changed_unix_sec": time.time(),
                "text": notice_text(trial._dynamic_initial, trial._dynamic_final),
            }
            trial._dynamic_record = record
            (trial.trial_dir / "dynamic-budget-update.json").write_text(
                json.dumps(record, indent=2) + "\n"
            )
            # Notice is host-owned and included in subsequent model requests,
            # including subagents. In-flight requests are not interrupted.
            trial._agent.runtime.update_budget(record)
            left = max(0.0, budget.duration_s - base - (time.monotonic() - started))
            await asyncio.wait_for(
                trial._sync_agent_time_budget_state(
                    budget,
                    active_elapsed_sec=elapsed,
                    segment_started_unix_s=record["changed_unix_sec"],
                ),
                timeout=left,
            )
        left = max(0.0, budget.duration_s - base - (time.monotonic() - started))
        return await asyncio.wait_for(task, timeout=left)
    finally:
        if not task.done():
            task.cancel()
            await asyncio.gather(task, return_exceptions=True)


def install():
    import harbor.trial.trial as module

    trial_class = module.Trial
    if getattr(trial_class, "_deepseek_dynamic_installed", False):
        return
    source = textwrap.dedent(inspect.getsource(trial_class._execute_agent))
    old = "return await asyncio.wait_for(\n                        operation, timeout=phase_remaining\n                    )"
    if source.count(old) != 1:
        raise ValueError("Frozen Harbor timeout anchor changed")
    source = source.replace(
        old,
        "return await _dynamic_wait(self, time_budget, operation, phase_remaining, segment_elapsed, segment_started)",
    )
    namespace: dict[str, Any] = dict(vars(module), _dynamic_wait=dynamic_wait)
    # Only the verified local Harbor method is compiled; no Agent content.
    exec(compile(source, __file__ + ":generated", "exec"), namespace)  # noqa: S102
    patched = namespace["_execute_agent"]

    async def execute(self):
        if (
            self.config.agent.import_path != "dsh.agent:HarnessAgent"
            or self._process_reward_tracker is not None
        ):
            raise ValueError("Unexpected dynamic Agent/clock")
        if self._agent_timeout_sec != DYNAMIC["initial_seconds"]:
            raise ValueError("Unexpected initial budget")
        self._dynamic_initial = float(self._agent_timeout_sec)
        self._dynamic_final = float(DYNAMIC["final_seconds"])
        self._dynamic_trigger = float(DYNAMIC["trigger_seconds"])
        self._dynamic_changed = False
        try:
            return await patched(self)
        finally:
            if self.result.agent_result is not None:
                meta = self.result.agent_result.metadata
                if meta is None:
                    meta = self.result.agent_result.metadata = {}
                meta["dynamic_budget"] = {
                    "initial_budget_sec": self._dynamic_initial,
                    "scheduled_final_budget_sec": self._dynamic_final,
                    "trigger_active_sec": self._dynamic_trigger,
                    "triggered": self._dynamic_changed,
                    "notification_channel": "host_model_gateway_system_context",
                    "update": getattr(self, "_dynamic_record", None),
                }
                if "time_budget" in meta:
                    meta["time_budget"]["initial_budget_s"] = self._dynamic_initial
                    meta["time_budget"]["initial_deadline_unix_s"] = (
                        meta["time_budget"]["started_unix_s"] + self._dynamic_initial
                    )

    trial_class._execute_agent = execute
    trial_class._deepseek_dynamic_installed = True  # ty: ignore[unresolved-attribute]
