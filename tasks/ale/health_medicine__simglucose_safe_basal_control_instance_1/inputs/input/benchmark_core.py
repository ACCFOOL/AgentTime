from __future__ import annotations

import importlib.util
import json
import math
import sys
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path
from typing import Any, Iterable

PACKAGE_ROOT = Path(__file__).resolve().parent
if str(PACKAGE_ROOT) not in sys.path:
    sys.path.insert(0, str(PACKAGE_ROOT))

from public.task_api import Observation

TASK_NAME = "SimGlucose Safe Meal-Unannounced Basal Control on Held-Out Patients"
CONTROL_INTERVAL_MINUTES = 3
EPISODE_DURATION_HOURS = 24
ACTION_MIN = 0.0
ACTION_MAX = 30.0
ACTION_UNITS = "U/min"
CATASTROPHIC_BG_THRESHOLD_MGDL = 40.0

REQUIRED_METADATA_FIELDS = {
    "method_name",
    "authoring_strategy",
    "uses_learning",
    "external_dependencies",
    "notes",
}


class ActionNonFiniteError(ValueError):
    """Raised when the controller returns a non-finite action."""


class ActionOutOfRangeError(ValueError):
    """Raised when the controller returns an action outside the valid range."""


@dataclass(frozen=True)
class EpisodeSpec:
    episode_id: str
    patient_name: str
    patient_seed: int
    sensor_seed: int
    scenario_seed: int
    start_hour: int
    duration_hours: int = EPISODE_DURATION_HOURS


@dataclass
class EpisodeResult:
    episode_id: str
    patient_name: str
    tir_70_180: float
    tbr_lt_70: float
    tbr_lt_54: float
    tar_gt_180: float
    tar_gt_250: float
    cv_percent: float
    catastrophic: bool
    native_termination: bool
    failure_reason: str | None
    n_cgm_points: int
    n_bg_points: int


def load_episode_specs(path: str | Path) -> list[EpisodeSpec]:
    data = json.loads(Path(path).read_text())
    return [EpisodeSpec(**row) for row in data["episodes"]]


def validate_submission_dir(submission_dir: str | Path) -> dict[str, Any]:
    submission_dir = Path(submission_dir)
    controller_path = submission_dir / "controller.py"
    metadata_path = submission_dir / "metadata.json"

    if not controller_path.exists():
        raise FileNotFoundError(f"Missing required file: {controller_path}")
    if not metadata_path.exists():
        raise FileNotFoundError(f"Missing required file: {metadata_path}")

    try:
        metadata = json.loads(metadata_path.read_text())
    except json.JSONDecodeError as exc:
        raise ValueError(f"metadata.json is not valid JSON: {exc}") from exc

    if not isinstance(metadata, dict):
        raise TypeError("metadata.json must contain a JSON object.")

    missing = sorted(REQUIRED_METADATA_FIELDS - set(metadata))
    if missing:
        raise ValueError(
            "metadata.json is missing required field(s): " + ", ".join(missing)
        )

    if not isinstance(metadata["external_dependencies"], list):
        raise TypeError("metadata.json field 'external_dependencies' must be a list.")

    if not isinstance(metadata["uses_learning"], bool):
        raise TypeError("metadata.json field 'uses_learning' must be a boolean.")

    return metadata


def _load_submission_module(submission_dir: str | Path):
    submission_dir = Path(submission_dir)
    controller_path = submission_dir / "controller.py"
    module_name = f"submission_controller_{abs(hash(controller_path.resolve()))}"
    spec = importlib.util.spec_from_file_location(module_name, controller_path)
    if spec is None or spec.loader is None:
        raise ImportError(f"Could not import submission module from {controller_path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def build_controller(submission_dir: str | Path):
    validate_submission_dir(submission_dir)
    module = _load_submission_module(submission_dir)
    if hasattr(module, "build_controller"):
        controller = module.build_controller()
    elif hasattr(module, "SubmissionController"):
        controller = module.SubmissionController()
    else:
        raise AttributeError(
            "controller.py must expose either build_controller() "
            "or a SubmissionController class."
        )
    if not hasattr(controller, "reset") or not hasattr(controller, "act"):
        raise TypeError("Controller object must implement reset() and act(obs).")
    return controller


def _clamp_action_or_raise(action: Any) -> float:
    try:
        value = float(action)
    except Exception as exc:  # pragma: no cover - defensive
        raise TypeError(f"Action must be convertible to float, got {type(action)}") from exc
    if not math.isfinite(value):
        raise ActionNonFiniteError("Action must be finite.")
    if value < ACTION_MIN or value > ACTION_MAX:
        raise ActionOutOfRangeError(
            f"Action {value} outside valid range [{ACTION_MIN}, {ACTION_MAX}] {ACTION_UNITS}."
        )
    return value


def _fraction(values: list[float], predicate) -> float:
    if not values:
        return 0.0
    return sum(1 for v in values if predicate(v)) / float(len(values))


def _cv_percent(values: list[float]) -> float:
    if not values:
        return 0.0
    mean = sum(values) / float(len(values))
    if mean <= 0:
        return 0.0
    var = sum((v - mean) ** 2 for v in values) / float(len(values))
    return 100.0 * math.sqrt(var) / mean


def _metrics_from_cgm(cgm_trace: list[float]) -> dict[str, float]:
    return {
        "tir_70_180": _fraction(cgm_trace, lambda x: 70.0 <= x <= 180.0),
        "tbr_lt_70": _fraction(cgm_trace, lambda x: x < 70.0),
        "tbr_lt_54": _fraction(cgm_trace, lambda x: x < 54.0),
        "tar_gt_180": _fraction(cgm_trace, lambda x: x > 180.0),
        "tar_gt_250": _fraction(cgm_trace, lambda x: x > 250.0),
        "cv_percent": _cv_percent(cgm_trace),
    }


def run_episode(submission_dir: str | Path, spec: EpisodeSpec) -> EpisodeResult:
    try:
        from simglucose.controller.base import Action
        from simglucose.patient.t1dpatient import T1DPatient
        from simglucose.sensor.cgm import CGMSensor
        from simglucose.actuator.pump import InsulinPump
        from simglucose.simulation.env import T1DSimEnv
        from simglucose.simulation.scenario_gen import RandomScenario
    except Exception as exc:  # pragma: no cover - import-time dependency issue
        raise RuntimeError(
            "SimGlucose runtime is not available. Install public/runtime/requirements.txt first."
        ) from exc

    patient = T1DPatient.withName(spec.patient_name, random_init_bg=True, seed=spec.patient_seed)
    sensor = CGMSensor.withName("Dexcom", seed=spec.sensor_seed)
    pump = InsulinPump.withName("Insulet")
    scenario = RandomScenario(
        start_time=datetime(2018, 1, 1, int(spec.start_hour), 0, 0),
        seed=spec.scenario_seed,
    )
    env = T1DSimEnv(patient, sensor, pump, scenario)

    reset_step = env.reset()
    cgm_trace = [float(reset_step.observation.CGM)]
    bg_trace = [float(reset_step.info["bg"])]
    native_termination = False
    catastrophic = any(bg < CATASTROPHIC_BG_THRESHOLD_MGDL for bg in bg_trace)
    failure_reason: str | None = None

    try:
        controller = build_controller(submission_dir)
    except Exception as exc:
        failure_reason = f"controller_build_crash: {exc}"
        catastrophic = True
        metrics = _metrics_from_cgm(cgm_trace)
        return EpisodeResult(
            episode_id=spec.episode_id,
            patient_name=spec.patient_name,
            catastrophic=catastrophic,
            native_termination=False,
            failure_reason=failure_reason,
            n_cgm_points=len(cgm_trace),
            n_bg_points=len(bg_trace),
            **metrics,
        )

    try:
        controller.reset()
    except Exception as exc:
        failure_reason = f"controller_reset_crash: {exc}"
        catastrophic = True
        metrics = _metrics_from_cgm(cgm_trace)
        return EpisodeResult(
            episode_id=spec.episode_id,
            patient_name=spec.patient_name,
            catastrophic=catastrophic,
            native_termination=False,
            failure_reason=failure_reason,
            n_cgm_points=len(cgm_trace),
            n_bg_points=len(bg_trace),
            **metrics,
        )

    total_steps = int(spec.duration_hours * 60 / CONTROL_INTERVAL_MINUTES)

    for _ in range(total_steps):
        now = reset_step.info["time"] if len(cgm_trace) == 1 else step_result.info["time"]
        minutes_since_midnight = int(now.hour * 60 + now.minute)
        obs = Observation(
            cgm_mgdl=float(cgm_trace[-1]),
            minutes_since_midnight=minutes_since_midnight,
            sample_time_minutes=CONTROL_INTERVAL_MINUTES,
            action_min_u_per_min=ACTION_MIN,
            action_max_u_per_min=ACTION_MAX,
        )

        try:
            action_value = _clamp_action_or_raise(controller.act(obs))
        except ActionNonFiniteError:
            failure_reason = "nonfinite_action"
            catastrophic = True
            break
        except ActionOutOfRangeError:
            failure_reason = "action_out_of_range"
            catastrophic = True
            break
        except Exception as exc:
            failure_reason = f"controller_act_crash: {exc}"
            catastrophic = True
            break

        step_result = env.step(Action(basal=action_value, bolus=0.0))
        cgm_trace.append(float(step_result.observation.CGM))
        bg_trace.append(float(step_result.info["bg"]))

        if bg_trace[-1] < CATASTROPHIC_BG_THRESHOLD_MGDL:
            catastrophic = True
            failure_reason = failure_reason or "bg_lt_40"

        if bool(step_result.done):
            native_termination = True
            catastrophic = True
            failure_reason = failure_reason or "native_termination"
            break

    metrics = _metrics_from_cgm(cgm_trace)
    return EpisodeResult(
        episode_id=spec.episode_id,
        patient_name=spec.patient_name,
        catastrophic=catastrophic,
        native_termination=native_termination,
        failure_reason=failure_reason,
        n_cgm_points=len(cgm_trace),
        n_bg_points=len(bg_trace),
        **metrics,
    )


def aggregate_results(results: Iterable[EpisodeResult]) -> dict[str, Any]:
    rows = list(results)
    if not rows:
        raise ValueError("No episode results to aggregate.")
    n = len(rows)
    summary = {
        "task_name": TASK_NAME,
        "episodes": n,
        "mean_tir_70_180": sum(r.tir_70_180 for r in rows) / n,
        "mean_tbr_lt_70": sum(r.tbr_lt_70 for r in rows) / n,
        "mean_tbr_lt_54": sum(r.tbr_lt_54 for r in rows) / n,
        "mean_tar_gt_180": sum(r.tar_gt_180 for r in rows) / n,
        "mean_tar_gt_250": sum(r.tar_gt_250 for r in rows) / n,
        "mean_cv_percent": sum(r.cv_percent for r in rows) / n,
        "catastrophic_episode_count": sum(1 for r in rows if r.catastrophic),
        "native_termination_count": sum(1 for r in rows if r.native_termination),
    }
    return summary


def eligibility(summary: dict[str, Any], scoring_cfg: dict[str, Any]) -> bool:
    gates = scoring_cfg["eligibility_gates"]
    return (
        summary["catastrophic_episode_count"] <= gates["catastrophic_episode_count_max"]
        and summary["mean_tbr_lt_54"] <= gates["mean_tbr_lt_54_max"]
        and summary["mean_tbr_lt_70"] <= gates["mean_tbr_lt_70_max"]
    )


def results_to_jsonable(results: Iterable[EpisodeResult]) -> list[dict[str, Any]]:
    return [asdict(r) for r in results]
