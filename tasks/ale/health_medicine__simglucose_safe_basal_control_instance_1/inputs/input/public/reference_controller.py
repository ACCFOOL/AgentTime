from __future__ import annotations

from collections import deque

from public.task_api import Observation


class SubmissionController:
    """Simple conservative baseline controller.

    This is intentionally weak. It exists only to validate the public API and
    provide a nontrivial reference point.
    """

    def __init__(self) -> None:
        self._recent_cgm = deque(maxlen=5)

    def reset(self) -> None:
        self._recent_cgm.clear()

    def act(self, obs: Observation) -> float:
        self._recent_cgm.append(obs.cgm_mgdl)
        latest = obs.cgm_mgdl
        prev = self._recent_cgm[0] if len(self._recent_cgm) > 1 else latest
        trend = latest - prev

        basal = 0.03  # U/min baseline heuristic (~1.8 U/hour)

        if latest > 150.0:
            basal += min((latest - 150.0) / 2500.0, 0.025)
        if latest > 200.0:
            basal += min((latest - 200.0) / 1500.0, 0.020)
        if trend > 12.0:
            basal += min(trend / 1500.0, 0.020)

        if latest < 110.0:
            basal -= min((110.0 - latest) / 2000.0, 0.020)
        if latest < 85.0:
            basal = 0.0

        basal = max(obs.action_min_u_per_min, min(obs.action_max_u_per_min, basal))
        return float(basal)


def build_controller() -> SubmissionController:
    return SubmissionController()
