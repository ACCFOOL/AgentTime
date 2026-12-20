"""Bounded, fail-closed queue for the approved ALE long-task batch.

The queue deliberately has a small input contract.  It validates and stages
private Harbor ``TrialConfig`` objects before a separate run step.  Runtime
execution is three sequential budget barriers (600, 1800, then 7200 seconds),
with at most three globally active trials and no retries.

``SerialVerifierTrial`` is imported only when a real trial is about to run so
that validation and staging stay offline-only.
"""

from __future__ import annotations

import argparse
import asyncio
import fcntl
import hashlib
import inspect
import json
import logging
import os
import re
import sys
from collections.abc import Callable, Iterator, Mapping, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path
from typing import Any

from harbor.models.task.config import TaskConfig as HarborTaskConfig
from harbor.models.trial.config import TrialConfig

SCHEMA_VERSION = 1
BUDGET_BARRIERS = (600, 1800, 7200)
MAX_GLOBAL_TRIALS = 3
VM_OVERHEAD_MB = 4096
HOST_RESERVE_MB = 8192
CT_TASK_ID = "health_medicine/limited_angle_ct_dps_reconstruction"

APPROVED_TASK_IDS = frozenset(
    {
        "visual_media/uv_reproduction",
        "business_finance/ar_full_1500",
        "life_sciences/pseudotime_de",
        "physical_sciences/computational_materials_science",
        "engineering/pcb_layout_kicad_1",
        "business_finance/ff5_public_reconstruction",
        "engineering/openroad_sky130_ibex_pnr_signoff",
        "health_medicine/simglucose_safe_basal_control_instance_1",
        "physical_sciences/qm9_mmff94_forcefield_survey_1",
        "computing_math/newyear_keygen2",
        "visual_media/blender_character_reconstruction_from_multiview_01",
        "visual_media/human_mesh_animation_reproduction",
        "engineering/robotics_blender_tabletop_reconstruction",
        "visual_media/atlas_outpost_graybox_navigation",
    }
)

VM_TASK_IDS = frozenset(
    {
        "visual_media/uv_reproduction",
        "business_finance/ar_full_1500",
        "engineering/pcb_layout_kicad_1",
        "engineering/openroad_sky130_ibex_pnr_signoff",
        "physical_sciences/qm9_mmff94_forcefield_survey_1",
        "computing_math/newyear_keygen2",
        "visual_media/blender_character_reconstruction_from_multiview_01",
        "visual_media/human_mesh_animation_reproduction",
        "engineering/robotics_blender_tabletop_reconstruction",
        "visual_media/atlas_outpost_graybox_navigation",
    }
)

_SELECTION_PATH = (
    Path(__file__).resolve().parents[1]
    / "TaskSets"
    / "last_exam_native_or_h2_ge1800.txt"
)

_ROOT_FIELDS = frozenset({"schema_version", "trials"})
_RECORD_FIELDS = frozenset(
    {"task_id", "budget_sec", "cpus", "memory_mb", "trial_config", "config_path"}
)
_TERMINAL_STATUSES = frozenset({"completed", "task_failed"})
_FATAL_STATUSES = frozenset({"cleanup_failed", "runner_failed"})
_KEY_RE = re.compile(r"[^A-Za-z0-9_.-]+")
_LOGGER = logging.getLogger(__name__)


class ManifestError(ValueError):
    """The manifest or a referenced Harbor configuration is invalid."""


class QueueStateError(RuntimeError):
    """Durable state prevents staging or running safely."""


class QueueOwnedError(QueueStateError):
    """Another process already owns the queue state directory."""


@dataclass(frozen=True, slots=True)
class HostCapacity:
    cpus: int
    memory_total_mb: int

    @classmethod
    def current(cls) -> HostCapacity:
        cpus = os.cpu_count()
        if cpus is None or cpus <= 0:
            raise ManifestError("cannot determine the host CPU capacity")
        return cls(cpus=cpus, memory_total_mb=_read_meminfo_mb("MemTotal"))


@dataclass(frozen=True, slots=True)
class QueueRecord:
    task_id: str
    budget_sec: int
    cpus: int
    memory_mb: int
    reserved_memory_mb: int
    is_vm: bool
    key: str
    trial_config: TrialConfig
    trial_config_data: dict[str, Any]
    input_config_sha256: str


@dataclass(frozen=True, slots=True)
class ValidatedManifest:
    path: Path
    manifest_sha256: str
    records: tuple[QueueRecord, ...]
    host_capacity: HostCapacity


def _read_meminfo_mb(field: str) -> int:
    try:
        for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if line.startswith(f"{field}:"):
                pieces = line.split()
                if len(pieces) >= 2:
                    value = int(pieces[1]) // 1024
                    if value > 0:
                        return value
    except (OSError, UnicodeError, ValueError) as exc:
        raise RuntimeError(f"cannot determine host {field}") from exc
    raise RuntimeError(f"cannot determine host {field}")


def mem_available_mb() -> int:
    """Return current Linux ``MemAvailable`` in MiB, failing closed."""

    return _read_meminfo_mb("MemAvailable")


def _utc_now() -> str:
    return datetime.now(UTC).isoformat()


def _canonical_json_bytes(value: Any) -> bytes:
    return json.dumps(
        value,
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    ).encode("utf-8")


def _sha256_json(value: Any) -> str:
    return hashlib.sha256(_canonical_json_bytes(value)).hexdigest()


def _positive_int(value: Any, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ManifestError(f"{field} must be a positive integer")
    return value


def _exact_fields(raw: Mapping[str, Any], allowed: frozenset[str], where: str) -> None:
    extra = sorted(set(raw) - allowed)
    if extra:
        raise ManifestError(f"{where} has unknown fields: {extra}")


def _load_json(path: Path, label: str) -> Any:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ManifestError(f"cannot read {label} {path}: {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ManifestError(f"invalid JSON in {label} {path}: {exc}") from exc


def _task_config_for_trial(config: TrialConfig, manifest_dir: Path) -> HarborTaskConfig:
    task_path = config.task.path
    if (
        task_path is None
        or config.task.name is not None
        or config.task.git_url is not None
    ):
        raise ManifestError(
            "offline queue requires each TrialConfig task to use a local path"
        )
    if not task_path.is_absolute():
        candidates = (Path.cwd() / task_path, manifest_dir / task_path)
        task_path = next(
            (p for p in candidates if (p / "task.toml").is_file()), candidates[0]
        )
    task_toml = task_path / "task.toml"
    try:
        return HarborTaskConfig.model_validate_toml(
            task_toml.read_text(encoding="utf-8")
        )
    except Exception as exc:
        raise ManifestError(
            f"invalid or missing task config {task_toml}: {exc}"
        ) from exc


def _effective_agent_budget(
    config: TrialConfig, task: HarborTaskConfig
) -> float | None:
    base = config.agent.override_timeout_sec
    if base is None:
        base = task.agent.timeout_sec
    if base is None:
        return None
    cap = config.agent.max_timeout_sec
    if cap is not None:
        base = min(base, cap)
    multiplier = config.agent_timeout_multiplier
    if multiplier is None:
        multiplier = config.timeout_multiplier
    return base * multiplier


def _looks_like_vm(task_id: str, config: TrialConfig) -> bool:
    if task_id in VM_TASK_IDS:
        return True
    import_path = config.environment.import_path or ""
    return "qemu" in import_path.casefold()


def _approved_tasks_from_selection() -> frozenset[str]:
    try:
        selected = [
            line.strip()
            for line in _SELECTION_PATH.read_text(encoding="utf-8").splitlines()
            if line.strip()
        ]
    except OSError as exc:
        raise ManifestError(
            f"cannot read selected15 list {_SELECTION_PATH}: {exc}"
        ) from exc
    if len(selected) != 15 or len(set(selected)) != 15 or CT_TASK_ID not in selected:
        raise ManifestError(
            "selected15 source must contain 15 unique tasks including the excluded CT task"
        )
    approved = frozenset(selected) - {CT_TASK_ID}
    if approved != APPROVED_TASK_IDS:
        raise ManifestError(
            "selected15 source does not match the queue's frozen approved 14 task IDs"
        )
    return approved


def _record_key(task_id: str, budget_sec: int) -> str:
    safe_task = _KEY_RE.sub("__", task_id).strip("_.-")
    if not safe_task:
        raise ManifestError(f"task_id {task_id!r} cannot form a state key")
    return f"{safe_task}__{budget_sec}"


def _validate_record(
    raw: Any,
    *,
    index: int,
    manifest_dir: Path,
    production: bool,
    host_capacity: HostCapacity,
) -> QueueRecord:
    where = f"trials[{index}]"
    if not isinstance(raw, Mapping):
        raise ManifestError(f"{where} must be an object")
    _exact_fields(raw, _RECORD_FIELDS, where)

    required = {"task_id", "budget_sec", "cpus", "memory_mb"}
    missing = sorted(required - set(raw))
    if missing:
        raise ManifestError(f"{where} is missing fields: {missing}")

    task_id = raw["task_id"]
    if not isinstance(task_id, str) or not task_id or task_id.strip() != task_id:
        raise ManifestError(f"{where}.task_id must be a non-empty canonical string")
    if task_id == CT_TASK_ID:
        raise ManifestError(f"{where} selects excluded CT task {CT_TASK_ID}")
    approved_tasks = _approved_tasks_from_selection() if production else None
    if production and task_id not in approved_tasks:
        raise ManifestError(f"{where} has unknown or unapproved task_id {task_id!r}")

    budget_sec = _positive_int(raw["budget_sec"], f"{where}.budget_sec")
    if budget_sec not in BUDGET_BARRIERS:
        raise ManifestError(
            f"{where}.budget_sec must be one of {list(BUDGET_BARRIERS)}"
        )
    cpus = _positive_int(raw["cpus"], f"{where}.cpus")
    memory_mb = _positive_int(raw["memory_mb"], f"{where}.memory_mb")

    has_inline = "trial_config" in raw
    has_path = "config_path" in raw
    if has_inline == has_path:
        raise ManifestError(
            f"{where} must contain exactly one of trial_config or config_path"
        )
    if has_inline:
        config_data = raw["trial_config"]
        if not isinstance(config_data, Mapping):
            raise ManifestError(f"{where}.trial_config must be an object")
    else:
        raw_path = raw["config_path"]
        if not isinstance(raw_path, str) or not raw_path:
            raise ManifestError(f"{where}.config_path must be a non-empty string")
        config_path = Path(raw_path)
        if not config_path.is_absolute():
            config_path = manifest_dir / config_path
        config_data = _load_json(config_path, "TrialConfig")
        if not isinstance(config_data, Mapping):
            raise ManifestError(f"TrialConfig {config_path} must contain an object")

    try:
        preserved_config_data = json.loads(
            json.dumps(config_data, ensure_ascii=False, allow_nan=False)
        )
    except (TypeError, ValueError) as exc:
        raise ManifestError(
            f"{where} TrialConfig must be strict JSON data: {exc}"
        ) from exc
    trial_name = preserved_config_data.get("trial_name")
    if not isinstance(trial_name, str) or not trial_name.strip():
        raise ManifestError(
            f"{where} TrialConfig must contain an explicit non-empty trial_name"
        )

    try:
        config = TrialConfig.model_validate(preserved_config_data)
    except Exception as exc:
        raise ManifestError(f"invalid Harbor TrialConfig for {where}: {exc}") from exc

    task = _task_config_for_trial(config, manifest_dir)
    original_task_id = task.metadata.get("original_task_id")
    if original_task_id != task_id:
        raise ManifestError(
            f"{where} task_id does not match task.toml metadata.original_task_id "
            f"({original_task_id!r})"
        )
    if task.agent.continue_until_timeout:
        raise ManifestError(f"{where} enables forbidden continuation")
    if task.steps and any(step.agent.continue_until_timeout for step in task.steps):
        raise ManifestError(f"{where} contains a continuation-enabled task step")
    if config.agent.continuation_mode not in (None, "fresh_conversation"):
        raise ManifestError(f"{where} enables forbidden TrialConfig continuation_mode")

    original_cpus = task.environment.cpus
    original_memory_mb = task.environment.memory_mb
    effective_cpus = (
        original_cpus
        if config.environment.override_cpus is None
        else config.environment.override_cpus
    )
    effective_memory_mb = (
        original_memory_mb
        if config.environment.override_memory_mb is None
        else config.environment.override_memory_mb
    )
    if cpus != original_cpus or effective_cpus != original_cpus:
        raise ManifestError(
            f"{where} must preserve original CPUs ({original_cpus}); "
            f"record/effective are {cpus}/{effective_cpus}"
        )
    if memory_mb != original_memory_mb or effective_memory_mb != original_memory_mb:
        raise ManifestError(
            f"{where} must preserve original memory_mb ({original_memory_mb}); "
            f"record/effective are {memory_mb}/{effective_memory_mb}"
        )
    verifier_environment = task.verifier.environment
    if verifier_environment is not None and (
        verifier_environment.cpus != original_cpus
        or verifier_environment.memory_mb != original_memory_mb
    ):
        raise ManifestError(
            f"{where} verifier environment must preserve the same original "
            "CPU/RAM reservation"
        )

    is_windows_vm = (
        _looks_like_vm(task_id, config) and task.environment.os.value == "windows"
    )
    required_outer_timeout = budget_sec + 30 if is_windows_vm else budget_sec
    if config.agent.override_timeout_sec != float(required_outer_timeout):
        raise ManifestError(
            f"{where} agent.override_timeout_sec must be {required_outer_timeout}"
        )
    if is_windows_vm:
        managed_budget = config.agent.kwargs.get("managed_time_budget_sec")
        if (
            not isinstance(managed_budget, (int, float))
            or isinstance(managed_budget, bool)
            or managed_budget != budget_sec
        ):
            raise ManifestError(
                f"{where} Windows VM agent.kwargs.managed_time_budget_sec "
                f"must be {budget_sec}"
            )
        if config.agent.time_budget_aware:
            raise ManifestError(
                f"{where} Windows VM must use managed_time_budget_sec, not "
                "Harbor time_budget_aware"
            )

    effective_budget = _effective_agent_budget(config, task)
    if effective_budget != float(required_outer_timeout):
        raise ManifestError(
            f"{where} effective agent timeout {effective_budget!r} "
            f"does not equal required outer timeout {required_outer_timeout}"
        )

    is_vm = _looks_like_vm(task_id, config)
    reserved_memory_mb = memory_mb + (VM_OVERHEAD_MB if is_vm else 0)
    if cpus > host_capacity.cpus:
        raise ManifestError(
            f"{where} requests {cpus} CPUs but host capacity is {host_capacity.cpus}"
        )
    usable_memory = host_capacity.memory_total_mb - HOST_RESERVE_MB
    if usable_memory <= 0 or reserved_memory_mb > usable_memory:
        raise ManifestError(
            f"{where} reservation {reserved_memory_mb} MiB is impossible with "
            f"host total {host_capacity.memory_total_mb} MiB and reserve "
            f"{HOST_RESERVE_MB} MiB"
        )

    return QueueRecord(
        task_id=task_id,
        budget_sec=budget_sec,
        cpus=cpus,
        memory_mb=memory_mb,
        reserved_memory_mb=reserved_memory_mb,
        is_vm=is_vm,
        key=_record_key(task_id, budget_sec),
        trial_config=config,
        trial_config_data=preserved_config_data,
        input_config_sha256=_sha256_json(preserved_config_data),
    )


def validate_manifest_data(
    raw: Any,
    *,
    manifest_path: Path,
    production: bool = True,
    host_capacity: HostCapacity | None = None,
) -> ValidatedManifest:
    """Validate manifest data; ``production=False`` is only for small tests."""

    if not isinstance(raw, Mapping):
        raise ManifestError("manifest root must be an object")
    _exact_fields(raw, _ROOT_FIELDS, "manifest")
    missing = sorted(_ROOT_FIELDS - set(raw))
    if missing:
        raise ManifestError(f"manifest is missing fields: {missing}")
    if (
        type(raw["schema_version"]) is not int
        or raw["schema_version"] != SCHEMA_VERSION
    ):
        raise ManifestError(f"schema_version must be exactly {SCHEMA_VERSION}")
    trials = raw["trials"]
    if not isinstance(trials, list) or not trials:
        raise ManifestError("trials must be a non-empty array")

    capacity = host_capacity or HostCapacity.current()
    records = tuple(
        _validate_record(
            item,
            index=index,
            manifest_dir=manifest_path.parent,
            production=production,
            host_capacity=capacity,
        )
        for index, item in enumerate(trials)
    )

    pairs = [(record.task_id, record.budget_sec) for record in records]
    if len(set(pairs)) != len(pairs):
        raise ManifestError(
            "duplicate (task_id, budget_sec) trial records are forbidden"
        )

    trial_names = [record.trial_config.trial_name for record in records]
    if len(set(trial_names)) != len(trial_names):
        raise ManifestError("duplicate Harbor trial_name values are forbidden")

    if production:
        task_ids = {record.task_id for record in records}
        if len(records) != 42 or task_ids != APPROVED_TASK_IDS:
            raise ManifestError(
                "production manifest must contain exactly 14 approved tasks and 42 trials"
            )
        expected_pairs = {
            (task_id, budget)
            for task_id in APPROVED_TASK_IDS
            for budget in BUDGET_BARRIERS
        }
        if set(pairs) != expected_pairs:
            raise ManifestError(
                "production manifest must contain each approved task once at every budget"
            )

    return ValidatedManifest(
        path=manifest_path,
        manifest_sha256=_sha256_json(raw),
        records=records,
        host_capacity=capacity,
    )


def validate_manifest(
    manifest_path: Path | str,
    *,
    production: bool = True,
    host_capacity: HostCapacity | None = None,
) -> ValidatedManifest:
    path = Path(manifest_path).resolve()
    return validate_manifest_data(
        _load_json(path, "manifest"),
        manifest_path=path,
        production=production,
        host_capacity=host_capacity,
    )


def _atomic_write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(path.parent, 0o700)
    temp = path.with_name(f".{path.name}.{os.getpid()}.tmp")
    payload = json.dumps(value, indent=2, sort_keys=True, ensure_ascii=False) + "\n"
    try:
        fd = os.open(temp, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)
        with os.fdopen(fd, "w", encoding="utf-8") as stream:
            stream.write(payload)
            stream.flush()
            os.fsync(stream.fileno())
        os.replace(temp, path)
        os.chmod(path, 0o600)
        directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(directory_fd)
        finally:
            os.close(directory_fd)
    finally:
        try:
            temp.unlink()
        except FileNotFoundError:
            pass


def _prepare_state_dir(state_dir: Path) -> Path:
    if state_dir.is_symlink():
        raise QueueStateError(f"state directory must not be a symlink: {state_dir}")
    state_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(state_dir, 0o700)
    return state_dir.resolve()


@contextmanager
def _queue_owner(state_dir: Path) -> Iterator[None]:
    state_dir = _prepare_state_dir(state_dir)
    lock_path = state_dir / "owner.lock"
    fd = os.open(lock_path, os.O_RDWR | os.O_CREAT, 0o600)
    try:
        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise QueueOwnedError(
                f"queue state is already owned by another process: {state_dir}"
            ) from exc
        os.ftruncate(fd, 0)
        os.write(fd, f"pid={os.getpid()} acquired_at={_utc_now()}\n".encode("ascii"))
        os.fsync(fd)
        yield
    finally:
        try:
            fcntl.flock(fd, fcntl.LOCK_UN)
        finally:
            os.close(fd)


def _plan_for(
    manifest: ValidatedManifest, staged_hashes: Mapping[str, str]
) -> dict[str, Any]:
    return {
        "schema_version": SCHEMA_VERSION,
        "manifest_sha256": manifest.manifest_sha256,
        "budgets": list(BUDGET_BARRIERS),
        "max_global_trials": MAX_GLOBAL_TRIALS,
        "host_reserve_mb": HOST_RESERVE_MB,
        "vm_overhead_mb": VM_OVERHEAD_MB,
        "records": [
            {
                "key": record.key,
                "task_id": record.task_id,
                "budget_sec": record.budget_sec,
                "cpus": record.cpus,
                "memory_mb": record.memory_mb,
                "reserved_memory_mb": record.reserved_memory_mb,
                "input_config_sha256": record.input_config_sha256,
                "staged_config_sha256": staged_hashes[record.key],
                "config_file": f"configs/{record.key}.json",
            }
            for record in manifest.records
        ],
    }


def _has_outcomes(state_dir: Path) -> bool:
    outcomes = state_dir / "outcomes"
    return outcomes.is_dir() and any(outcomes.iterdir())


def _stage_locked(manifest: ValidatedManifest, state_dir: Path) -> dict[str, Any]:
    if _has_outcomes(state_dir):
        raise QueueStateError(
            "cannot restage after any trial outcome has been recorded"
        )

    configs_dir = state_dir / "configs"
    configs_dir.mkdir(parents=True, exist_ok=True, mode=0o700)
    os.chmod(configs_dir, 0o700)
    outcomes_dir = state_dir / "outcomes"
    outcomes_dir.mkdir(parents=False, exist_ok=True, mode=0o700)
    os.chmod(outcomes_dir, 0o700)
    staged_hashes: dict[str, str] = {}
    for record in manifest.records:
        config_data = record.trial_config_data
        staged_hashes[record.key] = _sha256_json(config_data)
        _atomic_write_json(configs_dir / f"{record.key}.json", config_data)

    plan = _plan_for(manifest, staged_hashes)
    _atomic_write_json(state_dir / "plan.json", plan)
    return plan


def stage_manifest(
    manifest_path: Path | str,
    state_dir: Path | str,
    *,
    production: bool = True,
    host_capacity: HostCapacity | None = None,
) -> dict[str, Any]:
    """Validate and durably stage configs without importing/running a trial."""

    manifest = validate_manifest(
        manifest_path, production=production, host_capacity=host_capacity
    )
    state = Path(state_dir)
    with _queue_owner(state):
        return _stage_locked(manifest, state.resolve())


def _load_and_verify_plan(
    manifest: ValidatedManifest, state_dir: Path
) -> tuple[dict[str, Any], dict[str, TrialConfig]]:
    plan_path = state_dir / "plan.json"
    plan = _load_json(plan_path, "staged plan")
    if not isinstance(plan, Mapping):
        raise QueueStateError("staged plan must be an object")
    if plan.get("manifest_sha256") != manifest.manifest_sha256:
        raise QueueStateError("manifest differs from the staged manifest")
    planned_records = plan.get("records")
    if not isinstance(planned_records, list) or len(planned_records) != len(
        manifest.records
    ):
        raise QueueStateError("staged plan record count mismatch")
    by_key = {
        item.get("key"): item for item in planned_records if isinstance(item, Mapping)
    }
    if len(by_key) != len(planned_records):
        raise QueueStateError("staged plan contains malformed or duplicate keys")

    configs: dict[str, TrialConfig] = {}
    for record in manifest.records:
        item = by_key.get(record.key)
        if item is None:
            raise QueueStateError(f"staged plan is missing {record.key}")
        if item.get("input_config_sha256") != record.input_config_sha256:
            raise QueueStateError(f"source config changed after staging: {record.key}")
        config_file = item.get("config_file")
        expected_file = f"configs/{record.key}.json"
        if config_file != expected_file:
            raise QueueStateError(f"unsafe staged config path for {record.key}")
        config_data = _load_json(state_dir / expected_file, "staged TrialConfig")
        if _sha256_json(config_data) != item.get("staged_config_sha256"):
            raise QueueStateError(f"staged config hash mismatch for {record.key}")
        try:
            configs[record.key] = TrialConfig.model_validate(config_data)
        except Exception as exc:
            raise QueueStateError(
                f"staged TrialConfig became invalid for {record.key}: {exc}"
            ) from exc
    return dict(plan), configs


def _outcome_path(state_dir: Path, key: str) -> Path:
    return state_dir / "outcomes" / f"{key}.json"


def _load_outcome(state_dir: Path, record: QueueRecord) -> dict[str, Any] | None:
    path = _outcome_path(state_dir, record.key)
    if not path.exists():
        return None
    raw = _load_json(path, "trial outcome")
    if not isinstance(raw, dict):
        raise QueueStateError(f"outcome for {record.key} must be an object")
    if (
        raw.get("task_id") != record.task_id
        or raw.get("budget_sec") != record.budget_sec
    ):
        raise QueueStateError(f"outcome identity mismatch for {record.key}")
    status = raw.get("status")
    if status == "started":
        raise QueueStateError(
            f"{record.key} was durably started but has no terminal outcome; "
            "manual recovery is required and it will not be rerun"
        )
    if status in _FATAL_STATUSES:
        raise QueueStateError(
            f"prior fail-closed outcome {status!r} prevents scheduling: {record.key}"
        )
    if status not in _TERMINAL_STATUSES:
        raise QueueStateError(f"unknown outcome status {status!r} for {record.key}")
    return raw


def _exception_info(result: Any) -> Any:
    if isinstance(result, Mapping):
        return result.get("exception_info")
    return getattr(result, "exception_info", None)


def _field(value: Any, name: str) -> Any:
    if isinstance(value, Mapping):
        return value.get(name)
    return getattr(value, name, None)


def _result_summary(result: Any) -> dict[str, Any]:
    info = _exception_info(result)
    summary: dict[str, Any] = {}
    for name in ("trial_name", "trial_uri", "started_at", "finished_at"):
        value = _field(result, name)
        if value is not None:
            if isinstance(value, datetime):
                value = value.isoformat()
            summary[name] = str(value)
    if info is not None:
        summary["exception"] = {
            "type": str(_field(info, "exception_type") or type(info).__name__),
            "message": str(_field(info, "exception_message") or ""),
        }
    return summary


class ResourceLedger:
    """Single-event-loop CPU/RAM admission ledger."""

    def __init__(self, capacity: HostCapacity):
        self.capacity = capacity
        self.used_cpus = 0
        self.reserved_memory_mb = 0

    def can_admit(self, record: QueueRecord, available_memory_mb: int) -> bool:
        return (
            self.used_cpus + record.cpus <= self.capacity.cpus
            and self.reserved_memory_mb + record.reserved_memory_mb
            <= self.capacity.memory_total_mb - HOST_RESERVE_MB
            and available_memory_mb
            >= (HOST_RESERVE_MB + self.reserved_memory_mb + record.reserved_memory_mb)
        )

    def acquire(self, record: QueueRecord) -> None:
        self.used_cpus += record.cpus
        self.reserved_memory_mb += record.reserved_memory_mb

    def release(self, record: QueueRecord) -> None:
        self.used_cpus -= record.cpus
        self.reserved_memory_mb -= record.reserved_memory_mb
        if self.used_cpus < 0 or self.reserved_memory_mb < 0:
            raise QueueStateError("resource ledger underflow")


@dataclass(frozen=True, slots=True)
class _Execution:
    record: QueueRecord
    fatal: bool
    status: str


async def _execute_once(
    record: QueueRecord,
    config: TrialConfig,
    *,
    state_dir: Path,
    trial_factory: Callable[[TrialConfig], Any],
) -> _Execution:
    outcome_path = _outcome_path(state_dir, record.key)
    started_at = _utc_now()
    _atomic_write_json(
        outcome_path,
        {
            "schema_version": SCHEMA_VERSION,
            "status": "started",
            "attempt": 1,
            "task_id": record.task_id,
            "budget_sec": record.budget_sec,
            "started_at": started_at,
        },
    )
    trial: Any | None = None
    try:
        trial = trial_factory(config)
        run_result = trial.run()
        result = await run_result if inspect.isawaitable(run_result) else run_result
    except Exception as exc:  # noqa: BLE001 - persist every trial-boundary failure
        try:
            cleanup_confirmed = trial is not None and trial.cleanup_confirmed is True
        except Exception:  # noqa: BLE001 - a hostile/missing property fails closed
            cleanup_confirmed = False
        status = "task_failed" if cleanup_confirmed else "cleanup_failed"
        _atomic_write_json(
            outcome_path,
            {
                "schema_version": SCHEMA_VERSION,
                "status": status,
                "attempt": 1,
                "task_id": record.task_id,
                "budget_sec": record.budget_sec,
                "started_at": started_at,
                "finished_at": _utc_now(),
                "exception": {"type": type(exc).__name__, "message": str(exc)},
            },
        )
        if cleanup_confirmed:
            _LOGGER.warning(
                "trial raised after confirmed cleanup; queue continues without retry: %s: %s",
                record.key,
                exc,
            )
        else:
            _LOGGER.error(
                "%s failed closed without confirmed cleanup: %s", record.key, exc
            )
        return _Execution(
            record=record,
            fatal=not cleanup_confirmed,
            status=status,
        )

    try:
        cleanup_confirmed = trial.cleanup_confirmed is True
    except Exception:  # noqa: BLE001 - a hostile/missing property fails closed
        cleanup_confirmed = False
    cleanup_failure = not cleanup_confirmed
    task_failure = _exception_info(result) is not None
    if cleanup_failure:
        status = "cleanup_failed"
    elif task_failure:
        status = "task_failed"
    else:
        status = "completed"
    outcome = {
        "schema_version": SCHEMA_VERSION,
        "status": status,
        "attempt": 1,
        "task_id": record.task_id,
        "budget_sec": record.budget_sec,
        "started_at": started_at,
        "finished_at": _utc_now(),
        "result": _result_summary(result),
    }
    _atomic_write_json(outcome_path, outcome)
    if status == "task_failed":
        _LOGGER.warning("task failed without retry; queue continues: %s", record.key)
    elif cleanup_failure:
        _LOGGER.error("cleanup failed; queue stops admitting work: %s", record.key)
    return _Execution(record=record, fatal=cleanup_failure, status=status)


async def _run_barrier(
    records: Sequence[QueueRecord],
    configs: Mapping[str, TrialConfig],
    *,
    state_dir: Path,
    ledger: ResourceLedger,
    trial_factory: Callable[[TrialConfig], Any],
    available_memory: Callable[[], int],
    poll_interval_sec: float,
) -> None:
    pending = [record for record in records if _load_outcome(state_dir, record) is None]
    active: dict[asyncio.Task[_Execution], QueueRecord] = {}
    fatal = False
    resource_wait_logged = False

    while pending or active:
        admitted = False
        while pending and len(active) < MAX_GLOBAL_TRIALS and not fatal:
            available_mb = available_memory()
            selected_index = next(
                (
                    index
                    for index, record in enumerate(pending)
                    if ledger.can_admit(record, available_mb)
                ),
                None,
            )
            if selected_index is None:
                if not resource_wait_logged:
                    _LOGGER.info(
                        "waiting for resources: budget=%s active=%s "
                        "ledger_cpus=%s ledger_memory_mb=%s MemAvailable_mb=%s",
                        records[0].budget_sec if records else "none",
                        len(active),
                        ledger.used_cpus,
                        ledger.reserved_memory_mb,
                        available_mb,
                    )
                    resource_wait_logged = True
                break
            record = pending.pop(selected_index)
            ledger.acquire(record)
            resource_wait_logged = False
            task = asyncio.create_task(
                _execute_once(
                    record,
                    configs[record.key],
                    state_dir=state_dir,
                    trial_factory=trial_factory,
                )
            )
            active[task] = record
            admitted = True

        if active:
            done, _ = await asyncio.wait(
                active,
                timeout=poll_interval_sec,
                return_when=asyncio.FIRST_COMPLETED,
            )
            for task in done:
                record = active.pop(task)
                ledger.release(record)
                execution = task.result()
                fatal = fatal or execution.fatal
            continue

        if fatal:
            break
        if pending and not admitted:
            await asyncio.sleep(poll_interval_sec)

    if active:
        completed = await asyncio.gather(*active, return_exceptions=True)
        for task_record, result in zip(active.values(), completed, strict=True):
            ledger.release(task_record)
            if isinstance(result, BaseException):
                raise QueueStateError(
                    f"active trial escaped queue bookkeeping: {task_record.key}: {result}"
                ) from result
            fatal = fatal or result.fatal
    if fatal:
        raise QueueStateError("fail-closed trial outcome stopped further scheduling")


async def run_manifest(
    manifest_path: Path | str,
    state_dir: Path | str,
    *,
    production: bool = True,
    host_capacity: HostCapacity | None = None,
    trial_factory: Callable[[TrialConfig], Any] | None = None,
    available_memory: Callable[[], int] = mem_available_mb,
    poll_interval_sec: float = 1.0,
) -> dict[str, int]:
    """Run a previously staged manifest once, respecting all budget barriers."""

    if poll_interval_sec < 0:
        raise ValueError("poll_interval_sec must be non-negative")
    manifest = validate_manifest(
        manifest_path, production=production, host_capacity=host_capacity
    )
    state = Path(state_dir)
    with _queue_owner(state):
        state = state.resolve()
        _, configs = _load_and_verify_plan(manifest, state)
        for record in manifest.records:
            _load_outcome(state, record)

        if trial_factory is None:
            from .serial_verifier_trial import SerialVerifierTrial

            trial_factory = SerialVerifierTrial

        ledger = ResourceLedger(manifest.host_capacity)
        for budget in BUDGET_BARRIERS:
            barrier_records = [
                record for record in manifest.records if record.budget_sec == budget
            ]
            await _run_barrier(
                barrier_records,
                configs,
                state_dir=state,
                ledger=ledger,
                trial_factory=trial_factory,
                available_memory=available_memory,
                poll_interval_sec=poll_interval_sec,
            )

        counts = {"completed": 0, "task_failed": 0}
        for record in manifest.records:
            outcome = _load_outcome(state, record)
            if outcome is None:
                raise QueueStateError(f"missing terminal outcome for {record.key}")
            counts[outcome["status"]] += 1
        return counts


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "stage", "run"))
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--state-dir", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    args = _parser().parse_args(argv)
    if args.command in {"stage", "run"} and args.state_dir is None:
        raise SystemExit("--state-dir is required for stage and run")
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    try:
        if args.command == "validate":
            manifest = validate_manifest(args.manifest)
            output: Any = {
                "status": "valid",
                "trials": len(manifest.records),
                "manifest_sha256": manifest.manifest_sha256,
            }
        elif args.command == "stage":
            output = stage_manifest(args.manifest, args.state_dir)
        else:
            output = asyncio.run(run_manifest(args.manifest, args.state_dir))
    except (ManifestError, QueueStateError, RuntimeError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
