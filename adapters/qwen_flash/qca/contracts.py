"""Harnesses own execution. Harbor owns time, verification and snapshots."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any, Literal

from harbor.environments.base import BaseEnvironment
from pydantic import BaseModel, ConfigDict, Field


class ContractModel(BaseModel):
    model_config = ConfigDict(extra="forbid", frozen=True)


class Capabilities(ContractModel):
    continuation: Literal["none", "live_process", "durable_session"] = "none"
    native_loop_events: bool = False
    runtime_budget_updates: bool = False
    # process_tree is weaker than cgroup: detached/reparented tools may escape.
    tool_quiescence: Literal["none", "process_tree", "cgroup"] = "none"


class Requirements(ContractModel):
    durable_resume: bool = False
    native_loop_events: bool = False
    runtime_budget_updates: bool = False
    cgroup_quiescence: bool = False

    def check(self, caps: Capabilities, *, continuation: bool) -> None:
        missing = []
        if continuation and caps.continuation == "none":
            missing.append("same-session continuation")
        if self.durable_resume and caps.continuation != "durable_session":
            missing.append("cross-process session recovery")
        for field in ("native_loop_events", "runtime_budget_updates"):
            if getattr(self, field) and not getattr(caps, field):
                missing.append(field)
        if caps.tool_quiescence == "none":
            missing.append("tool quiescence before verification")
        if self.cgroup_quiescence and caps.tool_quiescence != "cgroup":
            missing.append("cgroup quiescence")
        if missing:
            raise ValueError("Harness lacks: " + ", ".join(missing))


class NativeEvent(ContractModel):
    """One native record; normalized fields are optional, never invented."""

    payload: dict[str, Any]
    kind: str = "native"
    session_id: str | None = None
    loop_id: str | None = None
    item_id: str | None = None
    response_id: str | None = None
    native_time_unix_ms: float | None = Field(default=None, allow_inf_nan=False)
    loop_boundary: Literal["start", "end"] | None = None


class Submission(ContractModel):
    session_id: str
    # Only ROOT assistant output, never tool output or a subagent's message.
    text: str
    finish_reason: Literal["completed", "error", "max_tokens", "cancelled"]


Emit = Callable[[NativeEvent], None]


class HarnessRuntime(ABC):
    """One instance per task; never silently recreate a lost continuation."""

    capabilities: Capabilities
    version: str

    @abstractmethod
    async def prepare(self, environment: BaseEnvironment, session_id: str) -> None:
        """Prepare only in the supplied environment; do not alter its policy."""

    @abstractmethod
    async def run_submission(
        self, prompt: str, *, resume: bool, emit: Emit
    ) -> Submission:
        """Run to a root assistant submission, streaming native records to emit."""

    @abstractmethod
    async def quiesce(self) -> None:
        """Stop tool work before returning; keep session resumable if supported.

        A successful resume reactivates only this runtime's stopped processes.
        Raise if stop safety cannot be established; scoring must then not run.
        """

    @abstractmethod
    async def close(self) -> None:
        """Idempotently release runtime/transport without starting task work."""
