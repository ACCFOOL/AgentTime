"""ALE-only trial lifecycle that never co-resides agent and verifier guests.

The stock Harbor separate-verifier flow starts the verifier before stopping the
agent environment.  That is unsafe for the memory-heavy ALE packages in this
directory.  ``SerialVerifierTrial`` freezes the narrow, configured submission
surface while the agent is alive, releases that environment, and only then
acquires a fresh verifier environment.

This is deliberately not a general Harbor feature.  It accepts the generated
single-step ``ale-last-exam`` packages only and rejects continuation, snapshots,
multi-step tasks, shared verification, and artifact options not exercised by the
approved batch.  Production admission to the approved 14-task inventory remains
the queue's responsibility; this class supplies the ALE lifecycle contract and
does not duplicate that inventory policy.
"""

from __future__ import annotations

import asyncio
import importlib
import json
import shutil
import tempfile
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

from harbor.environments.base import BaseEnvironment, ExecResult
from harbor.environments.factory import EnvironmentFactory
from harbor.models.task.config import ArtifactConfig, TaskOS
from harbor.models.task.task import Task
from harbor.models.task.verifier_mode import (
    VerifierEnvironmentMode,
    resolve_effective_verifier_env_config,
    resolve_task_verifier_mode,
)
from harbor.models.trial.config import TrialConfig
from harbor.models.trial.paths import EnvironmentPaths
from harbor.models.trial.result import ExceptionInfo
from harbor.models.verifier.result import VerifierResult
from harbor.trial.hooks import TrialEvent
from harbor.trial.time_budget import STATE_RELATIVE_PATH, TOOL_RELATIVE_PATH
from harbor.trial.trial import (
    _ARTIFACT_DIR_MARKER,
    _ARTIFACT_FILE_MARKER,
    _ARTIFACT_MISSING_MARKER,
    EnvironmentStartTimeoutError,
    Trial,
    VerifierTimeoutError,
    _verifier_artifact_probe_command,
)
from harbor.utils.scripts import quote_shell_arg
from harbor.verifier.verifier import Verifier

_ALE_ORGS = frozenset({"ale-last-exam", "ale-last-exam-vm"})
_VM_ORG = "ale-last-exam-vm"
_EXPORT_DIRNAME = "serial-verifier-export"
_STATE_FILENAME = "serial-verifier-state.json"
_PREPARATION_DIAGNOSTIC_MAX_CHARS = 512


class SerialVerifierContractError(ValueError):
    """The requested trial is outside the deliberately bounded ALE contract."""


class SerialVerifierInfrastructureError(RuntimeError):
    """A fail-closed export, restore, or cleanup operation was not confirmed."""


@dataclass(frozen=True, slots=True)
class _FrozenArtifact:
    source: str
    kind: str
    relative_path: Path | None
    regular_file_only: bool
    max_bytes: int | None


@dataclass(frozen=True, slots=True)
class _FrozenExport:
    root: Path
    artifacts: tuple[_FrozenArtifact, ...]


class SerialVerifierTrial(Trial):
    """Run one generated ALE task with mutually exclusive agent/verifier envs.

    Queue code may instantiate this class directly::

        trial = SerialVerifierTrial(config)
        result = await trial.run()
        if not trial.cleanup_confirmed:
            raise RuntimeError("environment cleanup was not confirmed")

    ``cleanup_confirmed`` covers both the agent environment and every verifier
    environment, including a verifier whose ``start()`` only partially succeeds.
    A start exception or failed stop is sticky-unconfirmed because a later stop
    may be a no-op rather than positive end-to-end release proof.
    """

    def __init__(self, config: TrialConfig, *, _task: Task | None = None):
        if (
            config.task.path is None
            or config.task.is_git_task()
            or config.task.is_package_task()
        ):
            raise SerialVerifierContractError(
                "SerialVerifierTrial accepts local ALE task paths only"
            )
        task = _task if _task is not None else Task(task_dir=config.task.path)
        self._validate_serial_contract(config, task)

        self._serial_export_attempted = False
        self._frozen_export: _FrozenExport | None = None
        self._agent_stop_attempted = False
        self._agent_start_failed = False
        self._agent_cleanup_confirmed = False
        self._verifier_start_failed = False
        self._verifier_cleanup_failed = False
        self._active_verifier_environment: BaseEnvironment | None = None
        self._cleanup_failures: list[str] = []
        super().__init__(config, _task=task)

    @property
    def cleanup_confirmed(self) -> bool:
        """Whether both agent and verifier resources are confirmed released."""

        return (
            self._agent_cleanup_confirmed
            and not self._agent_start_failed
            and self._active_verifier_environment is None
            and not self._verifier_start_failed
            and not self._verifier_cleanup_failed
        )

    async def _start_environment_with_retry(self) -> None:
        """Start the agent once; any exception leaves release status uncertain.

        Harbor's environment interface has no positive end-to-end release signal
        for a failed partial start.  A later successful ``stop()`` may therefore
        be a no-op after an internal release failure, so this state is sticky.
        """

        try:
            await asyncio.wait_for(
                self._environment.start(
                    force_build=self.config.environment.force_build
                ),
                timeout=self._environment_build_timeout_sec,
            )
        except TimeoutError as exc:
            self._agent_start_failed = True
            self._record_cleanup_failure(
                "agent start timed out; release cannot be positively confirmed"
            )
            raise EnvironmentStartTimeoutError(
                "Agent environment start timed out after "
                f"{self._environment_build_timeout_sec} seconds"
            ) from exc
        except BaseException as exc:
            self._agent_start_failed = True
            self._record_cleanup_failure(
                "agent start failed; release cannot be positively confirmed: "
                f"{type(exc).__name__}: {exc}"
            )
            raise

    @staticmethod
    def _load_import_class(import_path: str, *, label: str) -> type:
        if ":" not in import_path:
            raise SerialVerifierContractError(f"{label} must use module.path:ClassName")
        module_name, class_name = import_path.split(":", 1)
        if not module_name or not class_name:
            raise SerialVerifierContractError(f"{label} must use module.path:ClassName")
        try:
            candidate = getattr(importlib.import_module(module_name), class_name)
        except (ImportError, AttributeError) as exc:
            raise SerialVerifierContractError(
                f"could not resolve {label} {import_path!r}"
            ) from exc
        if not isinstance(candidate, type):
            raise SerialVerifierContractError(
                f"{label} {import_path!r} does not resolve to a class"
            )
        return candidate

    @classmethod
    def _validate_agent_import_contract(
        cls, *, configured: str | None, required: Any, configured_name: str | None
    ) -> None:
        if not isinstance(required, str) or not required:
            raise SerialVerifierContractError(
                "ALE required_agent_import_path metadata is invalid"
            )
        if configured is None or configured_name is not None:
            raise SerialVerifierContractError(
                "trial agent import does not match the ALE package contract"
            )
        if configured == required:
            return
        required_class = cls._load_import_class(
            required, label="required ALE agent import"
        )
        configured_class = cls._load_import_class(
            configured, label="configured trial agent import"
        )
        try:
            is_strict_subclass = configured_class is not required_class and issubclass(
                configured_class, required_class
            )
        except TypeError as exc:
            raise SerialVerifierContractError(
                "trial agent import does not match the ALE package contract"
            ) from exc
        if not is_strict_subclass:
            raise SerialVerifierContractError(
                "trial agent import must be the required ALE agent or a strict subclass"
            )

    @classmethod
    def _validate_serial_contract(cls, config: TrialConfig, task: Task) -> None:
        package = task.config.task
        if package is None or package.org not in _ALE_ORGS:
            raise SerialVerifierContractError(
                "SerialVerifierTrial is restricted to generated ALE packages"
            )
        original_task_id = task.config.metadata.get("original_task_id")
        if (
            not isinstance(original_task_id, str)
            or len(original_task_id.split("/")) != 2
        ):
            raise SerialVerifierContractError(
                "ALE package metadata must declare original_task_id"
            )
        if not isinstance(task.config.metadata.get("original_variant"), str):
            raise SerialVerifierContractError(
                "ALE package metadata must declare original_variant"
            )
        if (
            package.org == _VM_ORG
            and task.config.metadata.get("terminal_score_selector") != "evaluate()[0]"
        ):
            raise SerialVerifierContractError(
                "ALE VM packages must retain terminal_score_selector=evaluate()[0]"
            )

        if task.has_steps:
            raise SerialVerifierContractError(
                "SerialVerifierTrial does not support multi-step tasks"
            )
        if task.config.agent.continue_until_timeout:
            raise SerialVerifierContractError(
                "SerialVerifierTrial requires continue_until_timeout=false"
            )
        if config.agent.continuation_mode not in (None, "fresh_conversation"):
            raise SerialVerifierContractError(
                "SerialVerifierTrial does not support same-conversation continuation"
            )
        if config.agent.passive_snapshot_seconds is not None:
            raise SerialVerifierContractError(
                "SerialVerifierTrial does not support passive snapshots"
            )
        if config.agent.snapshot_validation_stop_sec is not None:
            raise SerialVerifierContractError(
                "SerialVerifierTrial does not support snapshot validation cutoffs"
            )
        if config.verifier.disable:
            raise SerialVerifierContractError(
                "SerialVerifierTrial requires verification to be enabled"
            )
        if resolve_task_verifier_mode(task.config) != VerifierEnvironmentMode.SEPARATE:
            raise SerialVerifierContractError(
                "SerialVerifierTrial requires a separate verifier environment"
            )
        verifier_env = resolve_effective_verifier_env_config(task.config, None)
        if verifier_env is None or verifier_env.os != task.config.environment.os:
            raise SerialVerifierContractError(
                "agent and verifier environments must use the same declared OS"
            )

        required_environment = task.config.metadata.get(
            "required_environment_import_path"
        )
        if required_environment is not None and (
            not isinstance(required_environment, str)
            or config.environment.import_path != required_environment
        ):
            raise SerialVerifierContractError(
                "trial environment import does not match the ALE package contract"
            )
        required_agent = task.config.metadata.get("required_agent_import_path")
        if required_agent is not None:
            cls._validate_agent_import_contract(
                configured=config.agent.import_path,
                required=required_agent,
                configured_name=config.agent.name,
            )
        required_time_budget = task.config.metadata.get(
            "required_job_time_budget_aware"
        )
        if required_time_budget is not None and (
            not isinstance(required_time_budget, bool)
            or config.agent.time_budget_aware is not required_time_budget
        ):
            raise SerialVerifierContractError(
                "trial time_budget_aware does not match the ALE package contract"
            )

        configured = [*task.config.artifacts, *config.artifacts]
        if not configured:
            raise SerialVerifierContractError(
                "SerialVerifierTrial requires an explicit artifact allowlist"
            )
        seen: set[str] = set()
        path_type = (
            PureWindowsPath
            if task.config.environment.os == TaskOS.WINDOWS
            else PurePosixPath
        )
        for raw in configured:
            artifact = (
                raw if isinstance(raw, ArtifactConfig) else ArtifactConfig(source=raw)
            )
            if not path_type(artifact.source).is_absolute():
                raise SerialVerifierContractError(
                    f"artifact source must be absolute: {artifact.source!r}"
                )
            normalized = str(path_type(artifact.source))
            key = normalized.casefold() if path_type is PureWindowsPath else normalized
            if key in seen:
                raise SerialVerifierContractError(
                    f"duplicate configured artifact source: {artifact.source!r}"
                )
            seen.add(key)
            if artifact.destination is not None or artifact.exclude:
                raise SerialVerifierContractError(
                    "artifact destination/exclude options are outside the approved ALE batch"
                )

    def _configured_artifacts(self) -> tuple[ArtifactConfig, ...]:
        configured = [*self._task.config.artifacts, *self.config.artifacts]
        return tuple(
            item if isinstance(item, ArtifactConfig) else ArtifactConfig(source=item)
            for item in configured
        )

    async def _probe_agent_path(self, source: str) -> str:
        try:
            probe = await self._environment.exec(
                _verifier_artifact_probe_command(source, self._environment.os),
                timeout_sec=10,
                user="root",
            )
        except Exception as exc:
            raise SerialVerifierInfrastructureError(
                f"failed to inspect serial verifier export path {source!r}"
            ) from exc
        if probe.return_code != 0:
            raise SerialVerifierInfrastructureError(
                f"failed to inspect serial verifier export path {source!r}: "
                f"probe exited {probe.return_code}"
            )
        marker = (probe.stdout or "").strip()
        if marker not in {
            _ARTIFACT_DIR_MARKER,
            _ARTIFACT_FILE_MARKER,
            _ARTIFACT_MISSING_MARKER,
        }:
            raise SerialVerifierInfrastructureError(
                f"failed to inspect serial verifier export path {source!r}: "
                "invalid probe marker"
            )
        return marker

    @staticmethod
    def _assert_regular_tree(root: Path, *, label: str) -> None:
        if root.is_symlink() or not root.is_dir():
            raise SerialVerifierInfrastructureError(f"{label} is not a real directory")
        for path in root.rglob("*"):
            if path.is_symlink() or not (path.is_dir() or path.is_file()):
                raise SerialVerifierInfrastructureError(
                    f"{label} contains a symlink or non-regular entry: {path}"
                )

    @classmethod
    def _copy_regular_tree(cls, source: Path, target: Path, *, label: str) -> None:
        cls._assert_regular_tree(source, label=label)
        target.mkdir(parents=True, exist_ok=True)
        for path in sorted(source.rglob("*")):
            relative = path.relative_to(source)
            destination = target / relative
            if path.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            else:
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, destination, follow_symlinks=False)

    @staticmethod
    def _assert_regular_file(
        path: Path, *, label: str, max_bytes: int | None = None
    ) -> None:
        if path.is_symlink() or not path.is_file():
            raise SerialVerifierInfrastructureError(
                f"{label} is not a non-symlink regular file"
            )
        if max_bytes is not None and path.stat().st_size > max_bytes:
            raise SerialVerifierInfrastructureError(
                f"{label} exceeds max_bytes={max_bytes}"
            )

    def _guest_relative_to_agent_logs(self, source: str) -> Path | None:
        path_type = (
            PureWindowsPath if self._environment.os == TaskOS.WINDOWS else PurePosixPath
        )
        root = path_type(str(self._agent_env_paths.agent_dir))
        candidate = path_type(source)
        try:
            relative = candidate.relative_to(root)
        except ValueError:
            return None
        return Path(*relative.parts)

    async def _freeze_agent_logs(self, staging: Path) -> tuple[Path, dict[str, Any]]:
        frozen_logs = staging / "agent-logs"
        frozen_logs.mkdir(parents=True)

        # Agent implementations may already have written host-side logs.  Copy
        # those first, then overlay the strictly downloaded guest view.
        if self._trial_paths.agent_dir.exists():
            self._copy_regular_tree(
                self._trial_paths.agent_dir,
                frozen_logs,
                label="host agent logs",
            )

        remote_logs = str(self._agent_env_paths.agent_dir)
        kind = await self._probe_agent_path(remote_logs)
        if kind == _ARTIFACT_FILE_MARKER:
            raise SerialVerifierInfrastructureError(
                f"agent log path is a file, expected directory: {remote_logs!r}"
            )
        if kind == _ARTIFACT_DIR_MARKER:
            if self._environment.capabilities.mounted:
                try:
                    await self._environment.prepare_logs_for_host()
                except Exception as exc:
                    raise SerialVerifierInfrastructureError(
                        "failed to prepare mounted agent logs for host"
                    ) from exc
                self._copy_regular_tree(
                    self._trial_paths.agent_dir,
                    frozen_logs,
                    label="mounted agent logs",
                )
            else:
                downloaded = staging / "agent-logs-guest"
                downloaded.mkdir()
                try:
                    await self._environment.download_dir(
                        source_dir=remote_logs,
                        target_dir=downloaded,
                    )
                except Exception as exc:
                    raise SerialVerifierInfrastructureError(
                        "failed to freeze agent logs"
                    ) from exc
                self._copy_regular_tree(
                    downloaded,
                    frozen_logs,
                    label="downloaded agent logs",
                )

        return frozen_logs, {
            "source": remote_logs,
            "status": "missing" if kind == _ARTIFACT_MISSING_MARKER else "ok",
            "trajectory_present": (frozen_logs / "trajectory.json").is_file(),
        }

    def _clock_sources(self) -> tuple[str, ...]:
        if self._agent_time_budget_dir is not None:
            root = PurePosixPath(self._agent_time_budget_dir)
        elif (
            self._task.config.metadata.get("time_budget_mode") == "custom-agent-managed"
        ):
            workdir = self._task.config.environment.workdir
            if not workdir:
                raise SerialVerifierContractError(
                    "custom-agent-managed clock requires an explicit workdir"
                )
            path_type = (
                PureWindowsPath
                if self._task.config.environment.os == TaskOS.WINDOWS
                else PurePosixPath
            )
            root = path_type(workdir) / TOOL_RELATIVE_PATH.parent
        else:
            return ()
        return (
            str(root / TOOL_RELATIVE_PATH.name),
            str(root / STATE_RELATIVE_PATH.name),
        )

    async def _freeze_clocks(self, staging: Path) -> tuple[Path, list[dict[str, str]]]:
        clock_dir = staging / "clock"
        clock_dir.mkdir()
        records: list[dict[str, str]] = []
        for index, source in enumerate(self._clock_sources()):
            kind = await self._probe_agent_path(source)
            record = {
                "source": source,
                "status": "missing" if kind == _ARTIFACT_MISSING_MARKER else "ok",
            }
            records.append(record)
            if kind == _ARTIFACT_MISSING_MARKER:
                continue
            if kind != _ARTIFACT_FILE_MARKER:
                raise SerialVerifierInfrastructureError(
                    f"clock path is not a regular file: {source!r}"
                )
            path_type = (
                PureWindowsPath
                if self._environment.os == TaskOS.WINDOWS
                else PurePosixPath
            )
            target = clock_dir / f"{index:02d}-{path_type(source).name}"
            try:
                await self._environment.download_file(
                    source_path=source, target_path=target
                )
            except Exception as exc:
                raise SerialVerifierInfrastructureError(
                    f"failed to freeze clock path {source!r}"
                ) from exc
            self._assert_regular_file(target, label=f"clock export {source!r}")
        return clock_dir, records

    async def _freeze_configured_artifacts(
        self, staging: Path, frozen_logs: Path
    ) -> tuple[tuple[_FrozenArtifact, ...], list[dict[str, Any]]]:
        output = staging / "artifacts"
        output.mkdir()
        frozen: list[_FrozenArtifact] = []
        records: list[dict[str, Any]] = []
        path_type = (
            PureWindowsPath if self._environment.os == TaskOS.WINDOWS else PurePosixPath
        )

        for index, artifact in enumerate(self._configured_artifacts()):
            source = str(path_type(artifact.source))
            kind = await self._probe_agent_path(source)
            local_relative: Path | None = None
            log_relative = self._guest_relative_to_agent_logs(source)
            local_log_path = (
                frozen_logs / log_relative if log_relative is not None else None
            )

            if local_log_path is not None and (
                local_log_path.exists() or local_log_path.is_symlink()
            ):
                if local_log_path.is_symlink():
                    raise SerialVerifierInfrastructureError(
                        f"configured log artifact is a symlink: {source!r}"
                    )
                if local_log_path.is_dir():
                    kind = _ARTIFACT_DIR_MARKER
                elif local_log_path.is_file():
                    kind = _ARTIFACT_FILE_MARKER
                else:
                    raise SerialVerifierInfrastructureError(
                        f"configured log artifact is non-regular: {source!r}"
                    )
                local_relative = local_log_path.relative_to(staging)

            if kind == _ARTIFACT_MISSING_MARKER:
                frozen.append(
                    _FrozenArtifact(
                        source=source,
                        kind="missing",
                        relative_path=None,
                        regular_file_only=artifact.regular_file_only,
                        max_bytes=artifact.max_bytes,
                    )
                )
                records.append(
                    {"source": source, "type": "missing", "status": "missing"}
                )
                continue

            if artifact.regular_file_only and kind != _ARTIFACT_FILE_MARKER:
                raise SerialVerifierInfrastructureError(
                    f"configured artifact requires a regular file: {source!r}"
                )
            if artifact.max_bytes is not None and kind != _ARTIFACT_FILE_MARKER:
                raise SerialVerifierInfrastructureError(
                    f"max_bytes is valid only for a regular file: {source!r}"
                )

            if local_relative is None:
                basename = path_type(source).name
                target = output / f"{index:03d}" / basename
                target.parent.mkdir(parents=True)
                try:
                    if kind == _ARTIFACT_DIR_MARKER:
                        target.mkdir()
                        await self._environment.download_dir(
                            source_dir=source,
                            target_dir=target,
                        )
                    elif kind == _ARTIFACT_FILE_MARKER:
                        await self._environment.download_file(
                            source_path=source,
                            target_path=target,
                        )
                    else:
                        raise SerialVerifierInfrastructureError(
                            f"unsupported configured artifact shape: {source!r}"
                        )
                except SerialVerifierInfrastructureError:
                    raise
                except Exception as exc:
                    raise SerialVerifierInfrastructureError(
                        f"failed to freeze configured artifact {source!r}"
                    ) from exc
                local_relative = target.relative_to(staging)

            local = staging / local_relative
            if kind == _ARTIFACT_DIR_MARKER:
                self._assert_regular_tree(local, label=f"artifact export {source!r}")
                artifact_kind = "directory"
            else:
                self._assert_regular_file(
                    local,
                    label=f"artifact export {source!r}",
                    max_bytes=artifact.max_bytes,
                )
                artifact_kind = "file"

            frozen.append(
                _FrozenArtifact(
                    source=source,
                    kind=artifact_kind,
                    relative_path=local_relative,
                    regular_file_only=artifact.regular_file_only,
                    max_bytes=artifact.max_bytes,
                )
            )
            records.append(
                {
                    "source": source,
                    "type": artifact_kind,
                    "status": "ok",
                    "serial_export": local_relative.as_posix(),
                }
            )
        return tuple(frozen), records

    async def _freeze_agent_state(self) -> _FrozenExport:
        self._serial_export_attempted = True
        final_root = self.trial_dir / _EXPORT_DIRNAME
        if final_root.exists() or final_root.is_symlink():
            raise SerialVerifierInfrastructureError(
                f"refusing to reuse existing serial export: {final_root}"
            )

        staging = Path(
            tempfile.mkdtemp(prefix=f".{_EXPORT_DIRNAME}-", dir=self.trial_dir)
        )
        committed = False
        try:
            frozen_logs, log_record = await self._freeze_agent_logs(staging)
            _clock_dir, clock_records = await self._freeze_clocks(staging)
            artifacts, artifact_records = await self._freeze_configured_artifacts(
                staging, frozen_logs
            )
            manifest = {
                "schema_version": 1,
                "configured_artifacts": artifact_records,
                "agent_logs": log_record,
                "clock": clock_records,
            }
            (staging / "manifest.json").write_text(
                json.dumps(manifest, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            staging.replace(final_root)
            committed = True

            self._copy_regular_tree(
                final_root / "agent-logs",
                self._trial_paths.agent_dir,
                label="frozen agent logs",
            )
            if any((final_root / "clock").iterdir()):
                self._copy_regular_tree(
                    final_root / "clock",
                    self._trial_paths.agent_dir / "clock",
                    label="frozen clock state",
                )
            self._trial_paths.artifacts_manifest_path.write_text(
                json.dumps(artifact_records, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
            self._are_agent_logs_downloaded = True
            frozen_export = _FrozenExport(root=final_root, artifacts=artifacts)
            self._frozen_export = frozen_export
            self._write_serial_state()
            return frozen_export
        finally:
            if not committed:
                shutil.rmtree(staging, ignore_errors=True)

    async def _release_agent_environment(self) -> None:
        self._agent_stop_attempted = True
        try:
            await asyncio.shield(
                self._environment.stop(delete=self.config.environment.delete)
            )
        except asyncio.CancelledError:
            self._record_cleanup_failure("agent stop was cancelled")
            raise
        except Exception as exc:
            self._record_cleanup_failure(
                f"agent stop failed: {type(exc).__name__}: {exc}"
            )
            raise SerialVerifierInfrastructureError(
                "agent environment release was not confirmed"
            ) from exc
        if not self._agent_start_failed:
            self._agent_cleanup_confirmed = True
        self._write_serial_state()

    async def _restore_frozen_artifacts(
        self, target_env: BaseEnvironment, frozen: _FrozenExport
    ) -> None:
        for artifact in frozen.artifacts:
            if artifact.kind == "missing":
                continue
            if artifact.relative_path is None:
                raise SerialVerifierInfrastructureError(
                    f"frozen artifact has no host path: {artifact.source!r}"
                )
            local = frozen.root / artifact.relative_path
            try:
                if artifact.kind == "directory":
                    if artifact.regular_file_only:
                        raise SerialVerifierInfrastructureError(
                            f"configured artifact requires a regular file: {artifact.source!r}"
                        )
                    self._assert_regular_tree(
                        local, label=f"frozen artifact {artifact.source!r}"
                    )
                    await target_env.upload_dir(
                        source_dir=local,
                        target_dir=artifact.source,
                    )
                elif artifact.kind == "file":
                    self._assert_regular_file(
                        local,
                        label=f"frozen artifact {artifact.source!r}",
                        max_bytes=artifact.max_bytes,
                    )
                    await target_env.upload_file(
                        source_path=local,
                        target_path=artifact.source,
                    )
                else:
                    raise SerialVerifierInfrastructureError(
                        f"unknown frozen artifact kind: {artifact.kind!r}"
                    )
            except SerialVerifierInfrastructureError:
                raise
            except Exception as exc:
                raise SerialVerifierInfrastructureError(
                    f"failed to restore configured artifact {artifact.source!r}"
                ) from exc

    async def _run_separate_verifier_pass(
        self,
        *,
        key: str,
        timeout: float | None,
        step_cfg=None,
        verifier_user: str | int | None,
        verifier_env: dict[str, str] | None = None,
    ) -> VerifierResult:
        if key != "trial" or step_cfg is not None:
            raise SerialVerifierContractError(
                "SerialVerifierTrial supports the single final verifier pass only"
            )
        self.result.verifier_result = None
        if (
            self._verifier_start_failed
            or self._verifier_cleanup_failed
            or self._active_verifier_environment is not None
        ):
            raise SerialVerifierInfrastructureError(
                "prior verifier cleanup is unconfirmed; verifier acquisition refused"
            )
        env_config = resolve_effective_verifier_env_config(self._task.config, None)
        if env_config is None:
            raise SerialVerifierContractError(
                "separate verifier environment did not resolve"
            )

        if self._frozen_export is None:
            frozen = await self._freeze_agent_state()
            await self._release_agent_environment()
        else:
            frozen = self._frozen_export
            if not self._agent_cleanup_confirmed:
                raise SerialVerifierInfrastructureError(
                    "agent release is not confirmed; verifier acquisition refused"
                )

        # Factory construction and start both occur after the awaited agent stop.
        target_env = EnvironmentFactory.create_environment_from_config(
            config=self.config.environment,
            environment_dir=self._verifier_env_build_context(env_config, None),
            environment_name=self._task.name,
            session_id=self._separate_verifier_session_id(key),
            trial_paths=self._trial_paths,
            task_env_config=env_config,
            logger=self._logger,
            mounts=self._verifier_env_mounts(env_config),
        )
        self._active_verifier_environment = target_env
        primary_error: BaseException | None = None
        try:
            try:
                await asyncio.wait_for(
                    target_env.start(force_build=False),
                    timeout=self._environment_build_timeout_sec,
                )
            except BaseException as exc:
                self._verifier_start_failed = True
                self._record_cleanup_failure(
                    "verifier start failed; release cannot be positively confirmed: "
                    f"{type(exc).__name__}: {exc}"
                )
                raise
            target_env.default_user = verifier_user
            env_paths = EnvironmentPaths.for_os(target_env.os)
            await self._prepare_verifier_log_directory(
                target_env, env_paths.verifier_dir
            )
            await self._restore_frozen_artifacts(target_env, frozen)
            verifier = Verifier(
                task=self._task,
                trial_paths=self._trial_paths,
                environment=target_env,
                override_env=self.config.verifier.env or None,
                logger=self._logger,
                verifier_env=verifier_env,
                step_name=None,
                skip_tests_upload=True,
            )
            return await asyncio.wait_for(verifier.verify(), timeout=timeout)
        except BaseException as exc:
            primary_error = exc
            raise
        finally:
            try:
                await asyncio.shield(
                    target_env.stop(delete=self.config.environment.delete)
                )
            except BaseException as cleanup_exc:  # preserve any primary failure
                self._verifier_cleanup_failed = True
                self._record_cleanup_failure(
                    f"verifier stop failed: {type(cleanup_exc).__name__}: {cleanup_exc}"
                )
                if primary_error is None:
                    raise SerialVerifierInfrastructureError(
                        "verifier environment cleanup was not confirmed"
                    ) from cleanup_exc
            else:
                self._active_verifier_environment = None
                self._write_serial_state()

    @staticmethod
    def _bounded_preparation_diagnostic(value: str | None) -> str | None:
        if not value or not value.strip():
            return None
        normalized = " ".join(value.split())
        if len(normalized) <= _PREPARATION_DIAGNOSTIC_MAX_CHARS:
            return normalized
        return normalized[:_PREPARATION_DIAGNOSTIC_MAX_CHARS] + "... [truncated]"

    @classmethod
    def _verifier_log_preparation_error(cls, result: ExecResult) -> str:
        details = [f"exit {result.return_code}"]
        for label, value in (("stdout", result.stdout), ("stderr", result.stderr)):
            bounded = cls._bounded_preparation_diagnostic(value)
            if bounded is not None:
                details.append(f"{label}={bounded!r}")
        return f"failed to prepare verifier log directory ({'; '.join(details)})"

    async def _prepare_verifier_log_directory(
        self,
        target_env: BaseEnvironment,
        verifier_dir: PurePosixPath | PureWindowsPath,
    ) -> None:
        """Clear verifier logs without removing an active POSIX mountpoint."""

        try:
            if target_env.capabilities.mounted and target_env.os != TaskOS.WINDOWS:
                quoted_dir = quote_shell_arg(verifier_dir, target_env.os)
                preparation = await target_env.exec(
                    command=(
                        f"mkdir -p {quoted_dir}"
                        f" && for entry in {quoted_dir}/* {quoted_dir}/.[!.]*"
                        f" {quoted_dir}/..?*; do"
                        ' if [ -e "$entry" ] || [ -L "$entry" ]; then'
                        ' rm -rf -- "$entry" || exit 1; fi; done'
                        f" && chmod 777 {quoted_dir}"
                    ),
                    user="root",
                )
            else:
                preparation = await target_env.reset_dirs(
                    remove_dirs=[verifier_dir],
                    create_dirs=[verifier_dir],
                    chmod_dirs=[verifier_dir],
                )
        except Exception as exc:
            raise SerialVerifierInfrastructureError(
                "failed to prepare verifier log directory"
            ) from exc
        if preparation.return_code != 0:
            raise SerialVerifierInfrastructureError(
                self._verifier_log_preparation_error(preparation)
            )

    async def _verify_with_retry(self) -> None:
        """Run exactly one verifier attempt and publish only after clean release."""

        self.result.verifier_result = None
        try:
            verifier_result = await self._run_separate_verifier_pass(
                key="trial",
                timeout=self._verifier_timeout_sec,
                verifier_user=self._task.config.verifier.user,
            )
        except TimeoutError as exc:
            self.result.verifier_result = None
            raise VerifierTimeoutError(
                f"Verifier execution timed out after {self._verifier_timeout_sec} seconds"
            ) from exc
        except BaseException:
            self.result.verifier_result = None
            raise

        if not self.cleanup_confirmed:
            self.result.verifier_result = None
            raise SerialVerifierInfrastructureError(
                "verifier result withheld because cleanup was not confirmed"
            )
        self.result.verifier_result = verifier_result

    async def _maybe_upload_agent_logs(self) -> None:
        # The strict export owns all transport.  In particular, do not write
        # host-generated trajectory data back into a guest just before release.
        return None

    async def _maybe_download_logs(
        self, source_dir: str, target_dir: Path, *, force: bool = False
    ) -> None:
        if self._serial_export_attempted or self._agent_stop_attempted:
            return
        await super()._maybe_download_logs(source_dir, target_dir, force=force)

    async def _download_artifacts(self) -> None:
        # Never let Trial.run's best-effort collector retry a failed strict export
        # or read the already released agent guest.
        return None

    def _record_cleanup_failure(self, message: str) -> None:
        self._cleanup_failures.append(message)
        self._write_serial_state()

    def _write_serial_state(self) -> None:
        if not hasattr(self, "_trial_paths"):
            return
        state = {
            "schema_version": 1,
            "agent_start_failed": self._agent_start_failed,
            "agent_stop_attempted": self._agent_stop_attempted,
            "agent_cleanup_confirmed": self._agent_cleanup_confirmed,
            "verifier_active": self._active_verifier_environment is not None,
            "verifier_start_failed": self._verifier_start_failed,
            "verifier_cleanup_failed": self._verifier_cleanup_failed,
            "cleanup_confirmed": self.cleanup_confirmed,
            "export_attempted": self._serial_export_attempted,
            "export_complete": self._frozen_export is not None,
            "cleanup_failures": list(self._cleanup_failures),
        }
        try:
            (self.trial_dir / _STATE_FILENAME).write_text(
                json.dumps(state, indent=2, sort_keys=True) + "\n",
                encoding="utf-8",
            )
        except OSError:
            # The in-memory cleanup flag remains authoritative for the queue.
            self._logger.error("Failed to persist serial verifier state")

    def _record_cleanup_metadata(self) -> None:
        if self.result.agent_result is None:
            return
        if self.result.agent_result.metadata is None:
            self.result.agent_result.metadata = {}
        self.result.agent_result.metadata["serial_verifier_trial"] = {
            "cleanup_confirmed": self.cleanup_confirmed,
            "agent_start_failed": self._agent_start_failed,
            "agent_cleanup_confirmed": self._agent_cleanup_confirmed,
            "verifier_start_failed": self._verifier_start_failed,
            "verifier_cleanup_failed": self._verifier_cleanup_failed,
        }

    async def _cleanup_and_finalize(self) -> None:
        # Persist before cleanup exactly as Harbor does, but never stop an
        # already-released/failed-stop environment a second time: AleQemuEnvironment
        # clears its handles before reporting release errors, so a retry could
        # falsely turn an unconfirmed cleanup into success.
        self.result.finished_at = datetime.now(UTC)
        self._record_cleanup_metadata()
        self._write_serial_state()
        self._trial_paths.result_path.write_text(self.result.model_dump_json(indent=4))

        if not self._agent_stop_attempted:
            self._agent_stop_attempted = True
            try:
                await asyncio.shield(
                    self._environment.stop(delete=self.config.environment.delete)
                )
            except asyncio.CancelledError:
                self._record_cleanup_failure("final agent cleanup was cancelled")
            except Exception as exc:  # noqa: BLE001
                self._record_cleanup_failure(
                    f"final agent cleanup failed: {type(exc).__name__}: {exc}"
                )
                if self.result.exception_info is None:
                    self.result.exception_info = ExceptionInfo.from_exception(exc)
            else:
                if not self._agent_start_failed:
                    self._agent_cleanup_confirmed = True

        self.result.finished_at = datetime.now(UTC)
        self._record_cleanup_metadata()
        self._write_serial_state()
        self._trial_paths.result_path.write_text(self.result.model_dump_json(indent=4))
        await self._invoke_hooks(TrialEvent.END)


__all__ = [
    "SerialVerifierContractError",
    "SerialVerifierInfrastructureError",
    "SerialVerifierTrial",
]
