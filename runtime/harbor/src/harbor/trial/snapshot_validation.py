"""Opt-in terminal validation cutoff; ordinary passive captures never stop work."""

from __future__ import annotations

import asyncio
import contextlib
from collections.abc import Awaitable, Callable
from typing import Any


class SnapshotValidationCutoff(TimeoutError):
    """A test stopped at its hidden cutoff, not at the advertised time budget."""


async def run_to_validation_cutoff(
    operation: Awaitable[Any],
    seconds: float,
    capture_and_stop: Callable[[], Awaitable[None]],
) -> Any:
    """Capture live state, terminally stop work, THEN cancel the host operation.

    asyncio.wait_for cancels first, which can add teardown work before capture.
    The environment hook must stop work even when snapshot creation fails.
    """
    task = asyncio.ensure_future(operation)
    try:
        done, _ = await asyncio.wait({task}, timeout=max(0.0, seconds))
        if done:
            return await task
        await capture_and_stop()
        raise SnapshotValidationCutoff("terminal snapshot validation cutoff reached")
    finally:
        if not task.done():
            task.cancel()
        # Await cancellation cleanup so no old run races with native grading.
        with contextlib.suppress(asyncio.CancelledError, Exception):
            await task
