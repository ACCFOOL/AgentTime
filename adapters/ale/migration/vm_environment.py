"""Harbor custom environment for source-preserving ALE QEMU tasks.

The environment deliberately keeps orchestration on the host and task effects in
the guest.  The original ALE :class:`TaskDriver` receives a real remote session;
neither setup nor evaluation is ever run against a host-local task filesystem.

This module does not grant itself permission to start QEMU.  Callers must supply
``allow_provider_acquire_and_download=True`` explicitly.  That flag covers the
existing QEMU provider's ``/dev/kvm`` and ``NET_ADMIN`` use and the possibility
that ``Provider.acquire`` downloads a configured image.  Merely constructing the
environment performs none of those actions.
"""

from __future__ import annotations

import asyncio
import contextlib
import copy
import hashlib
import inspect
import json
import math
import ntpath
import os
import re
import shlex
import sys
import tempfile
import threading
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any, Callable, Iterator, Mapping, Sequence

from harbor.environments.base import BaseEnvironment, ExecResult
from harbor.environments.capabilities import EnvironmentCapabilities
from harbor.models.trial.paths import EnvironmentPaths
from harbor.utils.scripts import build_execution_command

from .controlled_qemu_provider import (
    ControlledQemuConfig,
    make_controlled_qemu_provider,
)


MARKER_PROTOCOL = "ale-harbor-original-verifier-v1"
LINUX_MARKER_SCRIPT = (
    "#!/bin/sh\n"
    f"# {MARKER_PROTOCOL}\n"
    "exit 86\n"
)
WINDOWS_MARKER_SCRIPT = (
    "@echo off\n"
    f"REM {MARKER_PROTOCOL}\n"
    "exit /b 86\n"
)
SCORE_STATUS_FILENAME = "score_status.json"
_LINUX_VERIFIER_DIR_COMMAND = (
    'sudo -n install -d -m 0755 -o "$(id -u)" -g "$(id -g)" -- '
    "/tests /logs/verifier"
)
_LINUX_TESTS_DIR_COMMAND = (
    'sudo -n install -d -m 0755 -o "$(id -u)" -g "$(id -g)" -- /tests'
)
_LINUX_VERIFIER_LOG_DIR_COMMAND = (
    'sudo -n install -d -m 0755 -o "$(id -u)" -g "$(id -g)" -- '
    "/logs/verifier"
)
_LINUX_VERIFIER_RESET_COMMAND = (
    _LINUX_VERIFIER_LOG_DIR_COMMAND
    + " && sudo -n find /logs/verifier -mindepth 1 -maxdepth 1 "
    "-exec rm -rf -- {} +"
)
_LINUX_MARKER_CHMOD_COMMAND = "sudo -n chmod 0555 -- /tests/test.sh"

_MANIFEST_FILENAME = "vm-task.json"
_SHA256_RE = re.compile(r"^[0-9a-f]{64}$")
_ENV_NAME_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_SAFE_COMPONENT_RE = re.compile(r"^[A-Za-z0-9_.-]+$")
_TASK_IMPORT_LOCK = threading.RLock()
_REQUIRED_MANIFEST_KEYS = frozenset(
    {
        "schema_version",
        "role",
        "task_id",
        "original_variant",
        "variant_index",
        "os",
        "snapshot",
        "task_root",
        "output_dir",
        "original_timeout_sec",
        "cpus",
        "memory_mb",
        "source_sha256",
        "public_sha256",
        "reference_sha256",
    }
)


class AleQemuInfrastructureError(RuntimeError):
    """The environment or scorer infrastructure is incomplete or unreliable."""


class AleQemuContractError(ValueError):
    """The packaged VM task does not satisfy the fail-closed plugin contract."""


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _is_plain_int(value: Any) -> bool:
    return isinstance(value, int) and not isinstance(value, bool)


def _safe_relative(raw: str, *, label: str) -> PurePosixPath:
    if not isinstance(raw, str) or not raw or "\\" in raw:
        raise AleQemuContractError(f"invalid {label}: {raw!r}")
    path = PurePosixPath(raw)
    if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
        raise AleQemuContractError(f"unsafe {label}: {raw!r}")
    return path


def _checked_directory(path: Path, *, label: str) -> None:
    if path.is_symlink() or not path.is_dir():
        raise AleQemuContractError(f"missing or unsafe {label}: {path}")
    for child in path.rglob("*"):
        if child.is_symlink():
            raise AleQemuContractError(f"symlink in {label}: {child}")
        if not (child.is_dir() or child.is_file()):
            raise AleQemuContractError(f"non-regular entry in {label}: {child}")


def _resolve_workspace_child(
    raw: Path | str | None,
    *,
    workspace_root: Path,
    label: str,
    may_equal_workspace: bool = False,
) -> Path:
    if raw is None:
        raise AleQemuContractError(f"{label} must be supplied explicitly")
    candidate = Path(raw)
    if not candidate.is_absolute():
        raise AleQemuContractError(f"{label} must be an absolute path")
    resolved = candidate.resolve(strict=False)
    if not resolved.is_relative_to(workspace_root):
        raise AleQemuContractError(
            f"{label} must resolve under workspace_root: {resolved}"
        )
    if resolved == workspace_root and not may_equal_workspace:
        raise AleQemuContractError(f"{label} may not be workspace_root itself")
    return resolved


def _load_manifest(path: Path) -> dict[str, Any]:
    if path.is_symlink() or not path.is_file():
        raise AleQemuContractError(f"missing regular {_MANIFEST_FILENAME}: {path}")
    try:
        raw = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        raise AleQemuContractError(f"invalid {_MANIFEST_FILENAME}: {exc}") from exc
    if not isinstance(raw, dict):
        raise AleQemuContractError(f"{_MANIFEST_FILENAME} must contain an object")
    missing = sorted(_REQUIRED_MANIFEST_KEYS - raw.keys())
    if missing:
        raise AleQemuContractError(f"{_MANIFEST_FILENAME} missing fields: {missing}")
    if raw["schema_version"] != 1 or not _is_plain_int(raw["schema_version"]):
        raise AleQemuContractError("vm-task schema_version must be integer 1")
    if raw["role"] not in {"agent", "verifier"}:
        raise AleQemuContractError("vm-task role must be agent or verifier")
    if raw["os"] not in {"linux", "windows"}:
        raise AleQemuContractError("vm-task os must be linux or windows")
    for key in ("variant_index", "original_timeout_sec", "cpus", "memory_mb"):
        if not _is_plain_int(raw[key]):
            raise AleQemuContractError(f"vm-task {key} must be an integer")
    if raw["variant_index"] < 0:
        raise AleQemuContractError("vm-task variant_index must be nonnegative")
    for key in ("original_timeout_sec", "cpus", "memory_mb"):
        if raw[key] <= 0:
            raise AleQemuContractError(f"vm-task {key} must be positive")
    if raw["memory_mb"] % 1024:
        raise AleQemuContractError("vm-task memory_mb must be whole GiB for SandboxSpec")
    if not 16 * 1024 <= raw["memory_mb"] <= 32 * 1024:
        raise AleQemuContractError(
            "vm-task memory_mb must preserve the approved 16-32 GiB guest range"
        )
    for key in ("task_id", "original_variant", "snapshot", "task_root", "output_dir"):
        if not isinstance(raw[key], str) or not raw[key]:
            raise AleQemuContractError(f"vm-task {key} must be a nonempty string")
    task_parts = raw["task_id"].split("/")
    if len(task_parts) != 2 or any(not _SAFE_COMPONENT_RE.fullmatch(x) for x in task_parts):
        raise AleQemuContractError(f"unsafe vm-task task_id: {raw['task_id']!r}")
    if not _SAFE_COMPONENT_RE.fullmatch(raw["original_variant"]):
        raise AleQemuContractError("unsafe vm-task original_variant")
    if not _SAFE_COMPONENT_RE.fullmatch(raw["snapshot"]):
        raise AleQemuContractError("unsafe vm-task snapshot")
    hashes = raw["source_sha256"]
    if not isinstance(hashes, dict) or not hashes:
        raise AleQemuContractError("vm-task source_sha256 must be a nonempty object")
    normalized_hashes: dict[str, str] = {}
    for relative, digest in hashes.items():
        rel = _safe_relative(relative, label="source_sha256 path")
        if not rel.parts or rel.parts[0] != "tasks":
            raise AleQemuContractError(
                f"source closure must stay below tasks/: {relative!r}"
            )
        if not isinstance(digest, str) or not _SHA256_RE.fullmatch(digest):
            raise AleQemuContractError(f"invalid sha256 for {relative!r}")
        normalized_hashes[rel.as_posix()] = digest
    task_prefix = f"tasks/{raw['task_id']}/"
    for required in (f"{task_prefix}main.py", f"{task_prefix}task_card.json"):
        if required not in normalized_hashes:
            raise AleQemuContractError(f"source closure is missing {required}")
    raw["source_sha256"] = dict(sorted(normalized_hashes.items()))
    _validate_guest_shape(raw)
    return raw


def _validate_guest_shape(manifest: Mapping[str, Any]) -> None:
    domain, task = manifest["task_id"].split("/")
    variant = manifest["original_variant"]
    if manifest["os"] == "linux":
        root = PurePosixPath(manifest["task_root"])
        output = PurePosixPath(manifest["output_dir"])
        if not root.is_absolute() or root.parts[-3:] != (domain, task, variant):
            raise AleQemuContractError("linux task_root does not preserve task identity")
        if not output.is_absolute() or output.parent != root:
            raise AleQemuContractError("linux output_dir must be directly below task_root")
    else:
        root = PureWindowsPath(manifest["task_root"])
        output = PureWindowsPath(manifest["output_dir"])
        tail = tuple(part.casefold() for part in root.parts[-3:])
        if not root.is_absolute() or tail != (domain.casefold(), task.casefold(), variant.casefold()):
            raise AleQemuContractError("windows task_root does not preserve task identity")
        if not output.is_absolute() or output.parent != root:
            raise AleQemuContractError("windows output_dir must be directly below task_root")
    output_name = output.name
    if not _SAFE_COMPONENT_RE.fullmatch(output_name):
        raise AleQemuContractError("unsafe output directory name")


def _validate_hashes(root: Path, expected: Mapping[str, str], *, exact: bool) -> None:
    if root.is_symlink() or not root.is_dir():
        raise AleQemuContractError(f"missing or unsafe ALE source root: {root}")
    for relative, digest in expected.items():
        target = root / relative
        if target.is_symlink() or not target.is_file():
            raise AleQemuContractError(f"missing original source file: {relative}")
        if _sha256(target) != digest:
            raise AleQemuContractError(f"original source hash mismatch: {relative}")
    if exact:
        actual = {
            path.relative_to(root).as_posix()
            for path in root.rglob("*")
            if path.is_file()
        }
        if actual != set(expected):
            extra = sorted(actual - set(expected))
            missing = sorted(set(expected) - actual)
            raise AleQemuContractError(
                f"verifier source closure mismatch (extra={extra[:5]}, missing={missing[:5]})"
            )


def _digest_map(value: Any, *, label: str, prefixes: tuple[str, ...]) -> dict[str, str]:
    if not isinstance(value, dict):
        raise AleQemuContractError(f"{label} must be an object")
    result: dict[str, str] = {}
    for relative, digest in value.items():
        rel = _safe_relative(relative, label=f"{label} path")
        if rel.parts[0] not in prefixes:
            raise AleQemuContractError(f"unexpected {label} path: {relative!r}")
        if not isinstance(digest, str) or not _SHA256_RE.fullmatch(digest):
            raise AleQemuContractError(f"invalid {label} digest: {relative!r}")
        result[rel.as_posix()] = digest
    return dict(sorted(result.items()))


def _validate_resource_tree(
    root: Path,
    expected: Mapping[str, str],
    *,
    label: str,
) -> None:
    _checked_directory(root, label=label)
    actual = {
        path.relative_to(root).as_posix(): path
        for path in root.rglob("*")
        if path.is_file()
    }
    if set(actual) != set(expected):
        raise AleQemuContractError(
            f"{label} closure mismatch "
            f"(extra={sorted(set(actual) - set(expected))[:5]}, "
            f"missing={sorted(set(expected) - set(actual))[:5]})"
        )
    for relative, path in actual.items():
        if _sha256(path) != expected[relative]:
            raise AleQemuContractError(f"{label} hash mismatch: {relative}")


def _remote_join(os_name: str, base: str, *parts: str) -> str:
    if os_name == "windows":
        return ntpath.join(base, *parts)
    return str(PurePosixPath(base).joinpath(*parts))


def _normalize_guest_path(path: str, os_name: str) -> str:
    if os_name == "windows":
        return ntpath.normcase(ntpath.normpath(path))
    return str(PurePosixPath(path))


@contextlib.contextmanager
def _ale_import_context(source_root: Path, manifest: Mapping[str, Any]) -> Iterator[None]:
    """Temporarily expose the pinned ALE tree and its original guest path knobs."""

    task_root = manifest["task_root"]
    if manifest["os"] == "windows":
        path = PureWindowsPath(task_root)
        remote_root = str(PureWindowsPath(*path.parts[:-3]))
        output_name = PureWindowsPath(manifest["output_dir"]).name
    else:
        path = PurePosixPath(task_root)
        remote_root = str(PurePosixPath(*path.parts[:-3])) or "/"
        output_name = PurePosixPath(manifest["output_dir"]).name
    overrides = {
        "REMOTE_ROOT_DIR": remote_root,
        "REMOTE_OUTPUT_DIR": output_name,
        "OS_TYPE": manifest["os"],
        "PYTHONDONTWRITEBYTECODE": "1",
    }
    old_env = {key: os.environ.get(key) for key in overrides}
    source_text = str(source_root)
    with _TASK_IMPORT_LOCK:
        old_dont_write_bytecode = sys.dont_write_bytecode
        # Official task config dataclass defaults are resolved when modules such
        # as ``tasks.common_config`` are imported.  A Linux task loaded earlier
        # in this process must therefore not lend its POSIX defaults to a later
        # Windows task (or vice versa).  Scope the official ``tasks`` package to
        # this OS-specific import context and restore any prior package exactly.
        old_task_modules = {
            name: module
            for name, module in tuple(sys.modules.items())
            if name == "tasks" or name.startswith("tasks.")
        }
        for name in old_task_modules:
            sys.modules.pop(name, None)
        sys.path.insert(0, source_text)
        os.environ.update(overrides)
        sys.dont_write_bytecode = True
        try:
            yield
        finally:
            sys.dont_write_bytecode = old_dont_write_bytecode
            for name in tuple(sys.modules):
                if name == "tasks" or name.startswith("tasks."):
                    sys.modules.pop(name, None)
            sys.modules.update(old_task_modules)
            try:
                sys.path.remove(source_text)
            except ValueError:
                pass
            for key, value in old_env.items():
                if value is None:
                    os.environ.pop(key, None)
                else:
                    os.environ[key] = value


async def _maybe_await(value: Any) -> Any:
    return await value if inspect.isawaitable(value) else value


async def _close_session(session: Any) -> None:
    interface = None
    try:
        interface = session.computer.interface
    except Exception:
        interface = None
    force_close = getattr(interface, "force_close", None)
    if callable(force_close):
        try:
            force_close()
        except Exception:
            pass
    close = getattr(session, "close", None)
    if callable(close):
        try:
            await asyncio.wait_for(_maybe_await(close()), timeout=10)
        except Exception:
            pass


class AleQemuEnvironment(BaseEnvironment):
    """Harbor ``BaseEnvironment`` backed by ALE's real QEMU provider."""

    def __init__(
        self,
        *args: Any,
        workspace_root: Path | str | None = None,
        runtime_root: Path | str | None = None,
        image_cache_dir: Path | str | None = None,
        ale_source_root: Path | str | None = None,
        qemu_provider_config: Mapping[str, Any] | None = None,
        controlled_qemu_config: Mapping[str, Any] | None = None,
        allow_provider_acquire_and_download: bool = False,
        network_policy: str | None = None,
        enable_agent_egress: bool | None = None,
        provider: Any | None = None,
        provider_factory: Callable[[Mapping[str, Any]], Any] | None = None,
        task_loader_factory: Callable[[str], Any] | None = None,
        task_driver_factory: Callable[..., Any] | None = None,
        **kwargs: Any,
    ) -> None:
        environment_dir_arg = kwargs.get("environment_dir")
        if environment_dir_arg is None and args:
            environment_dir_arg = args[0]
        if environment_dir_arg is None:
            raise AleQemuContractError("environment_dir is required")

        if workspace_root is None:
            raise AleQemuContractError("workspace_root must be supplied explicitly")
        workspace = Path(workspace_root)
        if not workspace.is_absolute():
            raise AleQemuContractError("workspace_root must be an absolute path")
        self._workspace_root = workspace.resolve(strict=True)
        if self._workspace_root.is_symlink() or not self._workspace_root.is_dir():
            raise AleQemuContractError("workspace_root must be a real directory")
        self._runtime_root = _resolve_workspace_child(
            runtime_root, workspace_root=self._workspace_root, label="runtime_root"
        )
        self._image_cache_dir = _resolve_workspace_child(
            image_cache_dir,
            workspace_root=self._workspace_root,
            label="image_cache_dir",
        )
        if self._runtime_root == self._image_cache_dir:
            raise AleQemuContractError("runtime_root and image_cache_dir must differ")
        self._ale_source_root = _resolve_workspace_child(
            ale_source_root,
            workspace_root=self._workspace_root,
            label="ale_source_root",
            may_equal_workspace=True,
        )
        self._environment_dir = _resolve_workspace_child(
            Path(environment_dir_arg).absolute(),
            workspace_root=self._workspace_root,
            label="environment_dir",
            may_equal_workspace=False,
        )
        self._manifest = _load_manifest(self._environment_dir / _MANIFEST_FILENAME)
        self._network_policy = network_policy
        self._enable_agent_egress = enable_agent_egress
        self._public_sha256, self._reference_sha256 = self._load_resource_contract()
        self._allow_provider_acquire_and_download = (
            allow_provider_acquire_and_download is True
        )
        self._provider = provider
        self._provider_factory = provider_factory
        self._qemu_provider_config = copy.deepcopy(qemu_provider_config)
        self._controlled_qemu_config = (
            ControlledQemuConfig.from_mapping(controlled_qemu_config)
            if controlled_qemu_config is not None
            else None
        )
        if self._controlled_qemu_config is not None and (
            provider is not None or provider_factory is not None
        ):
            raise AleQemuContractError(
                "controlled_qemu_config cannot be bypassed by an injected provider"
            )
        self._task_loader_factory = task_loader_factory
        self._task_driver_factory = task_driver_factory
        self._sandbox: Any | None = None
        self._session: Any | None = None
        self._driver: Any | None = None
        self._started = False
        self._reference_staged = False
        self._original_task_info: dict[str, Any] | None = None

        if "environment_dir" in kwargs:
            kwargs["environment_dir"] = self._environment_dir
        else:
            args = (self._environment_dir, *args[1:])
        super().__init__(*args, **kwargs)

    def _load_resource_contract(self) -> tuple[dict[str, str], dict[str, str]]:
        """Load the resource closures bound directly by ``vm-task.json``."""

        public = _digest_map(
            self._manifest["public_sha256"],
            label="public_sha256",
            prefixes=("input", "software"),
        )
        reference = _digest_map(
            self._manifest["reference_sha256"],
            label="reference_sha256",
            prefixes=("reference",),
        )
        return public, reference

    @staticmethod
    def type() -> str:
        return "ale-qemu"

    @property
    def capabilities(self) -> EnvironmentCapabilities:
        # QEMU can run Windows, but this adapter has no proved network-isolation
        # control and intentionally advertises no GPU support.
        return EnvironmentCapabilities(
            gpus=False,
            disable_internet=False,
            windows=True,
            mounted=False,
        )

    @property
    def ale_sandbox(self) -> Any:
        if self._sandbox is None:
            raise RuntimeError("ale_sandbox accessed before start()")
        return self._sandbox

    @property
    def ale_session(self) -> Any:
        if self._session is None:
            raise RuntimeError("ale_session accessed before start()")
        return self._session

    @property
    def manifest(self) -> Mapping[str, Any]:
        return self._manifest

    def _validate_definition(self) -> None:
        manifest = self._manifest
        if self._network_policy != "allow":
            raise AleQemuContractError(
                "network_policy must explicitly be 'allow'; this plugin does not "
                "claim that disable_internet is enforced"
            )
        if (
            self._enable_agent_egress is not None
            and self._enable_agent_egress is not True
        ):
            raise AleQemuContractError(
                "enable_agent_egress may be omitted by a separate verifier or set "
                "to True by Harbor's agent path, but may not contradict "
                "network_policy='allow'"
            )
        if not self.task_env_config.allow_internet:
            raise AleQemuContractError(
                "allow_internet=False requires an independently enforced network policy"
            )
        if self.task_env_config.os.value != manifest["os"]:
            raise AleQemuContractError("Harbor OS does not match original ALE OS")
        if self.task_env_config.cpus != manifest["cpus"]:
            raise AleQemuContractError("Harbor CPU shape does not match vm-task cpus")
        if self.task_env_config.memory_mb != manifest["memory_mb"]:
            raise AleQemuContractError(
                "Harbor memory shape does not match vm-task memory_mb"
            )
        if self.task_env_config.gpus != 0 or manifest["snapshot"].lower().startswith("gpu"):
            raise AleQemuContractError(
                "GPU ALE tasks are unsupported; refusing a silent CPU substitution"
            )

        public_expected = {
            relative: digest
            for relative, digest in self._public_sha256.items()
        }
        _validate_resource_tree(
            self._environment_dir / "asset",
            public_expected,
            label="public asset",
        )

        packaged_source = self._environment_dir / "source"
        packaged_reference = self._environment_dir / "reference"
        if manifest["role"] == "agent":
            _validate_hashes(
                self._ale_source_root,
                manifest["source_sha256"],
                exact=False,
            )
            task_path = self._ale_source_root / "tasks" / manifest["task_id"]
            _checked_directory(task_path, label="original ALE task")
            for forbidden in (packaged_source, packaged_reference):
                if forbidden.exists() or forbidden.is_symlink():
                    raise AleQemuContractError(
                        f"agent environment must not contain verifier-only {forbidden.name}"
                    )
        else:
            _validate_hashes(packaged_source, manifest["source_sha256"], exact=True)
            reference_expected = {
                _safe_relative(relative, label="reference_sha256 path").relative_to(
                    "reference"
                ).as_posix(): digest
                for relative, digest in self._reference_sha256.items()
            }
            _validate_resource_tree(
                packaged_reference,
                reference_expected,
                label="verifier reference",
            )
            marker_path = self._environment_dir / self._marker_filename
            expected = (
                LINUX_MARKER_SCRIPT
                if manifest["os"] == "linux"
                else WINDOWS_MARKER_SCRIPT
            )
            if marker_path.is_symlink() or not marker_path.is_file():
                raise AleQemuContractError(f"missing verifier marker: {marker_path}")
            try:
                marker_bytes = marker_path.read_bytes()
            except (OSError, UnicodeError) as exc:
                raise AleQemuContractError(f"unreadable verifier marker: {exc}") from exc
            if marker_bytes != expected.encode("utf-8"):
                raise AleQemuContractError(
                    f"verifier marker must implement {MARKER_PROTOCOL} exactly"
                )

        if self._provider is None:
            if not isinstance(self._qemu_provider_config, Mapping):
                raise AleQemuContractError(
                    "qemu_provider_config is required when provider is not injected"
                )
            self._validate_provider_config(self._qemu_provider_config)

    @property
    def _marker_filename(self) -> str:
        return "test.sh" if self._manifest["os"] == "linux" else "test.bat"

    def _validate_provider_config(self, config: Mapping[str, Any]) -> None:
        if config.get("gcs_sa_key"):
            raise AleQemuContractError(
                "gcs_sa_key injection is not allowed by this Harbor environment"
            )
        serialized = json.dumps(config, sort_keys=True, default=str).lower()
        if "docker.sock" in serialized or '"privileged"' in serialized:
            raise AleQemuContractError("Docker socket/privileged configuration is forbidden")
        snapshots = config.get("snapshots")
        if not isinstance(snapshots, Mapping) or self._manifest["snapshot"] not in snapshots:
            raise AleQemuContractError(
                f"qemu_provider_config lacks snapshot {self._manifest['snapshot']!r}"
            )
        if self._controlled_qemu_config is not None:
            selected = snapshots[self._manifest["snapshot"]]
            if not isinstance(selected, Mapping):
                raise AleQemuContractError("selected QEMU snapshot must be a mapping")
            if str(selected.get("bind_address") or "127.0.0.1") != "127.0.0.1":
                raise AleQemuContractError(
                    "controlled QEMU snapshot bind_address must be 127.0.0.1"
                )
            for field, manifest_value in (
                ("vcpus", self._manifest["cpus"]),
                ("memory_gb", self._manifest["memory_mb"] // 1024),
            ):
                configured = selected.get(field, 0)
                if configured is None:
                    configured = 0
                if (
                    not isinstance(configured, int)
                    or isinstance(configured, bool)
                    or configured not in (0, manifest_value)
                ):
                    raise AleQemuContractError(
                        f"controlled QEMU snapshot {field} must be 0 or match the task"
                    )

    def _get_provider(self) -> Any:
        if self._provider is not None:
            return self._provider
        assert self._qemu_provider_config is not None
        config = copy.deepcopy(dict(self._qemu_provider_config))
        selected = self._manifest["snapshot"]
        snapshot = copy.deepcopy(dict(config["snapshots"][selected]))
        snapshot.pop("root", None)
        snapshot["runtime_root"] = str(self._runtime_root)
        snapshot["image_cache_dir"] = str(self._image_cache_dir)
        config["snapshots"] = {selected: snapshot}
        factory = self._provider_factory
        if factory is None:
            with _ale_import_context(self._ale_source_root, self._manifest):
                from ale_run.environments.providers.qemu import (
                    QemuProvider,
                    _run_docker,
                )

            if self._controlled_qemu_config is None:
                self._provider = QemuProvider(config)
            else:
                self._provider = make_controlled_qemu_provider(
                    base_provider_class=QemuProvider,
                    run_docker=_run_docker,
                    provider_config=config,
                    controlled_config=self._controlled_qemu_config,
                    allowed_host_root=self._workspace_root,
                )
            return self._provider
        self._provider = factory(config)
        return self._provider

    def _get_task_loader_factory(self) -> Callable[[str], Any]:
        if self._task_loader_factory is not None:
            return self._task_loader_factory
        with _ale_import_context(self._ale_source_root, self._manifest):
            from ale_run.tasks.loader import TaskLoader

        self._task_loader_factory = TaskLoader
        return TaskLoader

    def _get_task_driver_factory(self) -> Callable[..., Any]:
        if self._task_driver_factory is not None:
            return self._task_driver_factory
        with _ale_import_context(self._ale_source_root, self._manifest):
            from ale_run.tasks.driver import TaskDriver

        self._task_driver_factory = TaskDriver
        return TaskDriver

    @property
    def _driver_source_root(self) -> Path:
        if self._manifest["role"] == "verifier":
            return self._environment_dir / "source"
        return self._ale_source_root

    def _load_and_validate_original_task(self) -> dict[str, Any]:
        manifest = self._manifest
        source_root = self._driver_source_root
        task_path = source_root / "tasks" / manifest["task_id"]
        loader_factory = self._get_task_loader_factory()
        with _ale_import_context(source_root, manifest):
            info = loader_factory(str(task_path)).load(
                variant_index=manifest["variant_index"]
            )
        if not isinstance(info, dict):
            raise AleQemuContractError("ALE TaskLoader returned invalid task information")
        meta = info.get("metadata") or {}
        domain, task = manifest["task_id"].split("/")
        expected_meta = {
            "domain_name": domain,
            "task_name": task,
            "variant_name": manifest["original_variant"],
        }
        for key, expected in expected_meta.items():
            if meta.get(key) != expected:
                raise AleQemuContractError(
                    f"original task {key} mismatch: {meta.get(key)!r} != {expected!r}"
                )
        if info.get("os_type") != manifest["os"]:
            raise AleQemuContractError("original TaskLoader OS does not match vm-task")
        for key, manifest_key in (("task_dir", "task_root"), ("remote_output_dir", "output_dir")):
            if _normalize_guest_path(str(meta.get(key, "")), manifest["os"]) != _normalize_guest_path(
                manifest[manifest_key], manifest["os"]
            ):
                raise AleQemuContractError(f"original task metadata {key} mismatch")
        if info.get("snapshot_name") and info["snapshot_name"] != manifest["snapshot"]:
            raise AleQemuContractError("original snapshot does not match vm-task")
        if info.get("timeout_s") is not None and int(info["timeout_s"]) != manifest["original_timeout_sec"]:
            raise AleQemuContractError("original timeout does not match vm-task")
        if info.get("vcpus") is not None and int(info["vcpus"]) != manifest["cpus"]:
            raise AleQemuContractError("original vCPU shape does not match vm-task")
        if info.get("memory_gb") is not None and int(info["memory_gb"]) * 1024 != manifest["memory_mb"]:
            raise AleQemuContractError("original memory shape does not match vm-task")

        card_path = task_path / "task_card.json"
        try:
            card = json.loads(card_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, json.JSONDecodeError) as exc:
            raise AleQemuContractError(f"invalid original task_card.json: {exc}") from exc
        credentials = meta.get("required_credentials") or card.get("requiredCredentials") or []
        if credentials:
            raise AleQemuInfrastructureError(
                "original task requires credentials; this plugin does not read or inject them"
            )
        card_snapshot = (card.get("vm") or {}).get("snapshot") or card.get("snapshot")
        if card_snapshot and str(card_snapshot).lower().startswith("gpu"):
            raise AleQemuContractError(
                "original task requires a GPU snapshot; QEMU GPU is unsupported"
            )
        return info

    async def start(self, force_build: bool) -> None:
        if self._started or self._sandbox is not None:
            raise RuntimeError("AleQemuEnvironment.start() called more than once")
        if force_build:
            raise AleQemuContractError("force_build is not meaningful for immutable VM snapshots")
        if not self._allow_provider_acquire_and_download:
            raise PermissionError(
                "provider acquisition is disabled; explicitly set "
                "allow_provider_acquire_and_download=True only after approving "
                "/dev/kvm, NET_ADMIN, and configured image downloads"
            )

        # All source/task/credential gates precede Provider.acquire.
        self._original_task_info = self._load_and_validate_original_task()
        provider = self._get_provider()
        try:
            with _ale_import_context(self._ale_source_root, self._manifest):
                from ale_run.base_interface import SandboxSpec

            info = self._original_task_info
            spec = SandboxSpec(
                snapshot=self._manifest["snapshot"],
                os=self._manifest["os"],
                machine_type=info.get("machine_type"),
                vcpus=self._manifest["cpus"],
                memory_gb=self._manifest["memory_mb"] // 1024,
                gpu=None,
                task_id=self._manifest["task_id"],
                harness="harbor",
            )
            self._sandbox = await provider.acquire(spec)
            if getattr(self._sandbox, "os", None) != self._manifest["os"]:
                raise AleQemuInfrastructureError(
                    "QEMU sandbox OS differs from the original task OS"
                )
            self._session = await _maybe_await(provider.open_session(self._sandbox))
            await self._initialize_guest()
            driver_factory = self._get_task_driver_factory()
            source_root = self._driver_source_root
            task_path = source_root / "tasks" / self._manifest["task_id"]
            with _ale_import_context(source_root, self._manifest):
                self._driver = driver_factory(
                    str(task_path),
                    self._session,
                    variant=self._manifest["variant_index"],
                    os_type=self._manifest["os"],
                )
            if self._manifest["role"] == "agent":
                await asyncio.wait_for(
                    self._driver.setup(),
                    timeout=self._manifest["original_timeout_sec"],
                )
            self._started = True
        except BaseException as exc:
            await self._cleanup_failed_start(provider)
            if isinstance(
                exc,
                (AleQemuContractError, AleQemuInfrastructureError, PermissionError),
            ):
                raise
            raise AleQemuInfrastructureError(
                f"ALE QEMU environment start failed: {type(exc).__name__}: {exc}"
            ) from exc

    async def _cleanup_failed_start(self, provider: Any) -> None:
        if self._driver is not None:
            try:
                await _maybe_await(self._driver.close())
            except Exception:
                pass
        self._driver = None
        if self._session is not None:
            await _close_session(self._session)
        self._session = None
        if self._sandbox is not None:
            try:
                await provider.release(self._sandbox, mode="delete")
            except Exception:
                pass
        self._sandbox = None
        self._reference_staged = False
        self._started = False

    async def _initialize_guest(self) -> None:
        sandbox = self.ale_sandbox
        task_root = self._manifest["task_root"]
        await sandbox.mkdir(task_root)
        # A fresh disposable VM should not contain hidden truth, but fail closed
        # by removing only this selected task's reference path.  Never delete a
        # host path or a broader guest tree.
        reference_target = _remote_join(
            self._manifest["os"], task_root, "reference"
        )
        await sandbox.rm([reference_target])
        for name in ("input", "software"):
            await self._upload_dir_impl(
                self._environment_dir / "asset" / name,
                _remote_join(self._manifest["os"], task_root, name),
            )
        if self._manifest["role"] == "verifier":
            await self._upload_dir_impl(
                self._environment_dir / "reference", reference_target
            )
            await self._verify_remote_reference()
            self._reference_staged = True
            env_paths = EnvironmentPaths.for_os(self.os)
            await self._prepare_verifier_dirs(env_paths)
            marker_remote = str(env_paths.tests_dir / self._marker_filename)
            await sandbox.upload_local_file(
                str(self._environment_dir / self._marker_filename), marker_remote
            )
            if self._manifest["os"] == "linux":
                result = await sandbox.run_command(
                    f"chmod 0555 {shlex.quote(marker_remote)}", timeout=30
                )
                if result.returncode != 0:
                    raise AleQemuInfrastructureError(
                        f"failed to protect verifier marker: {result.stderr}"
                    )

    async def _prepare_verifier_dirs(self, env_paths: EnvironmentPaths) -> None:
        """Create only Harbor's verifier paths, elevating on Linux if required."""

        sandbox = self.ale_sandbox
        tests_dir = str(env_paths.tests_dir)
        verifier_dir = str(env_paths.verifier_dir)
        if self._manifest["os"] == "windows":
            await sandbox.mkdir(tests_dir)
            await sandbox.mkdir(verifier_dir)
            return

        if (tests_dir, verifier_dir) != ("/tests", "/logs/verifier"):
            raise AleQemuContractError(
                "unexpected Linux Harbor verifier paths; refusing privileged creation"
            )
        result = await self._run_bounded_linux_command(
            _LINUX_VERIFIER_DIR_COMMAND,
            label="prepare Linux verifier directories",
        )
        if result.return_code != 0:
            detail = result.stderr or result.stdout or "no command output"
            raise AleQemuInfrastructureError(
                "failed to prepare Linux verifier directories with bounded sudo: "
                f"{detail}"
            )

    async def _run_bounded_linux_command(
        self,
        command: str,
        *,
        label: str,
    ) -> ExecResult:
        try:
            result = await self.ale_sandbox.run_command(command, timeout=30)
        except Exception as exc:
            raise AleQemuInfrastructureError(
                f"failed to {label}: {type(exc).__name__}: {exc}"
            ) from exc
        if result.returncode < 0:
            raise AleQemuInfrastructureError(
                f"failed to {label}: {result.stderr or result.stdout}"
            )
        return ExecResult(
            stdout=str(result.stdout or ""),
            stderr=str(result.stderr or ""),
            return_code=int(result.returncode),
        )

    async def reset_dirs(
        self,
        *,
        remove_dirs: Sequence[str | PurePosixPath | PureWindowsPath],
        create_dirs: Sequence[str | PurePosixPath | PureWindowsPath],
        chmod_dirs: Sequence[str | PurePosixPath | PureWindowsPath] | None = None,
    ) -> ExecResult:
        if self._manifest["os"] == "windows":
            return await super().reset_dirs(
                remove_dirs=remove_dirs,
                create_dirs=create_dirs,
                chmod_dirs=chmod_dirs,
            )
        verifier_dir = "/logs/verifier"
        request = (
            tuple(map(str, remove_dirs)),
            tuple(map(str, create_dirs)),
            tuple(map(str, chmod_dirs or ())),
        )
        if self._manifest["role"] != "verifier" or request != (
            (verifier_dir,),
            (verifier_dir,),
            (verifier_dir,),
        ):
            raise AleQemuContractError(
                "Linux VM directory reset is supported only for the exact verifier log path"
            )
        return await self._run_bounded_linux_command(
            _LINUX_VERIFIER_RESET_COMMAND,
            label="reset Linux verifier log directory",
        )

    async def ensure_dirs(
        self,
        dirs: Sequence[str | PurePosixPath | PureWindowsPath],
        *,
        chmod: bool = True,
    ) -> ExecResult | None:
        if not dirs:
            return None
        if self._manifest["os"] == "windows":
            return await super().ensure_dirs(dirs, chmod=chmod)
        requested = tuple(dict.fromkeys(map(str, dirs)))
        commands = {
            ("/tests",): _LINUX_TESTS_DIR_COMMAND,
            ("/logs/verifier",): _LINUX_VERIFIER_LOG_DIR_COMMAND,
            ("/tests", "/logs/verifier"): _LINUX_VERIFIER_DIR_COMMAND,
            ("/logs/verifier", "/tests"): _LINUX_VERIFIER_DIR_COMMAND,
        }
        command = commands.get(requested)
        if self._manifest["role"] != "verifier" or command is None:
            raise AleQemuContractError(
                "Linux VM directory creation is limited to Harbor verifier paths"
            )
        return await self._run_bounded_linux_command(
            command,
            label="ensure Linux verifier directories",
        )

    async def stop(self, delete: bool) -> None:
        driver, session, sandbox = self._driver, self._session, self._sandbox
        self._driver = None
        self._session = None
        self._sandbox = None
        self._started = False
        self._reference_staged = False
        errors: list[BaseException] = []
        if driver is not None:
            try:
                await _maybe_await(driver.close())
            except BaseException as exc:
                errors.append(exc)
        if session is not None:
            await _close_session(session)
        if sandbox is not None:
            try:
                await self._get_provider().release(
                    sandbox, mode="delete" if delete else "stop"
                )
            except BaseException as exc:
                errors.append(exc)
        if errors:
            raise AleQemuInfrastructureError(
                f"ALE QEMU stop failed: {type(errors[0]).__name__}: {errors[0]}"
            ) from errors[0]

    def _expected_verifier_command(self) -> str:
        env_paths = EnvironmentPaths.for_os(self.os)
        marker_path = str(env_paths.tests_dir / self._marker_filename)
        stdout_path = str(env_paths.verifier_dir / "test-stdout.txt")
        return build_execution_command(
            marker_path,
            stdout_path=stdout_path,
            task_os=self.os,
        )

    async def exec(
        self,
        command: str,
        cwd: str | None = None,
        env: dict[str, str] | None = None,
        timeout_sec: int | None = None,
        user: str | int | None = None,
    ) -> ExecResult:
        if not self._started:
            raise RuntimeError("exec() requires a started AleQemuEnvironment")
        if user in ("root", 0):
            if (
                self._manifest["role"] == "verifier"
                and self._manifest["os"] == "linux"
                and command == "chmod +x /tests/test.sh"
            ):
                result = await self._run_bounded_linux_command(
                    _LINUX_MARKER_CHMOD_COMMAND,
                    label="protect Linux verifier marker",
                )
                if result.return_code != 0:
                    raise AleQemuInfrastructureError(
                        "failed to protect Linux verifier marker with bounded sudo: "
                        f"{result.stderr or result.stdout}"
                    )
                return result
        elif user is not None:
            raise AleQemuContractError(
                "QEMU CUA sessions cannot safely emulate Harbor user switching"
            )
        if (
            self._manifest["role"] == "verifier"
            and command == self._expected_verifier_command()
        ):
            return await self._run_original_verifier()
        merged_env = self._merge_env(env)
        wrapped = self._wrap_command(command, cwd=cwd, env=merged_env)
        timeout = float(timeout_sec if timeout_sec is not None else 60)
        if not math.isfinite(timeout) or timeout <= 0:
            raise ValueError("timeout_sec must be positive")
        try:
            result = await self.ale_sandbox.run_command(wrapped, timeout=timeout)
        except Exception as exc:
            raise AleQemuInfrastructureError(
                f"remote command transport failed: {type(exc).__name__}: {exc}"
            ) from exc
        if result.returncode < 0:
            raise AleQemuInfrastructureError(
                f"remote command transport failed: {result.stderr or result.stdout}"
            )
        return ExecResult(
            stdout=str(result.stdout or ""),
            stderr=str(result.stderr or ""),
            return_code=int(result.returncode),
        )

    def _wrap_command(
        self,
        command: str,
        *,
        cwd: str | None,
        env: dict[str, str] | None,
    ) -> str:
        if self._manifest["os"] == "linux":
            pieces: list[str] = []
            if cwd is not None:
                pieces.append(f"cd {shlex.quote(cwd)}")
            if env:
                assignments = []
                for key, value in env.items():
                    if not _ENV_NAME_RE.fullmatch(key):
                        raise AleQemuContractError(f"invalid environment name: {key!r}")
                    assignments.append(f"{key}={shlex.quote(str(value))}")
                command = f"env {' '.join(assignments)} sh -lc {shlex.quote(command)}"
            pieces.append(command)
            return " && ".join(pieces)

        pieces = []
        if cwd is not None:
            if any(char in cwd for char in ('"', "\r", "\n", "\x00")):
                raise AleQemuContractError("unsafe Windows cwd")
            pieces.append(f'cd /d "{cwd}"')
        if env:
            for key, value in env.items():
                value = str(value)
                if not _ENV_NAME_RE.fullmatch(key) or any(
                    char in value for char in ('"', "\r", "\n", "\x00")
                ):
                    raise AleQemuContractError("unsafe Windows environment assignment")
                pieces.append(f'set "{key}={value}"')
        pieces.append(command)
        return " && ".join(pieces)

    async def _run_original_verifier(self) -> ExecResult:
        if self._driver is None or not self._reference_staged:
            raise AleQemuInfrastructureError("verifier driver/reference is not ready")
        env_paths = EnvironmentPaths.for_os(self.os)
        reward_path = str(env_paths.reward_json_path)
        status_path = str(env_paths.verifier_dir / SCORE_STATUS_FILENAME)
        stdout_path = str(env_paths.verifier_dir / "test-stdout.txt")
        await self.ale_sandbox.rm([reward_path, status_path, stdout_path])
        await self._verify_remote_reference()
        try:
            result = await asyncio.wait_for(
                self._driver.evaluate(),
                timeout=self._manifest["original_timeout_sec"],
            )
        except asyncio.TimeoutError as exc:
            raise AleQemuInfrastructureError("original evaluate() timed out") from exc
        except Exception as exc:
            raise AleQemuInfrastructureError(
                f"original evaluate() infrastructure failure: {type(exc).__name__}: {exc}"
            ) from exc
        if not isinstance(result, dict) or result.get("error"):
            detail = result.get("error") if isinstance(result, dict) else repr(result)
            raise AleQemuInfrastructureError(f"original TaskDriver.evaluate failed: {detail}")
        raw_scores = result.get("raw_scores")
        if not isinstance(raw_scores, (list, tuple)) or not raw_scores:
            raise AleQemuInfrastructureError(
                "original evaluate() did not produce raw_scores[0]"
            )
        raw_score = raw_scores[0]
        if (
            isinstance(raw_score, bool)
            or not isinstance(raw_score, (int, float))
            or not math.isfinite(float(raw_score))
            or not 0.0 <= float(raw_score) <= 1.0
        ):
            raise AleQemuInfrastructureError("original raw_scores[0] is invalid")
        score = float(raw_score)
        reward = json.dumps({"reward": score}, sort_keys=True) + "\n"
        status = json.dumps(
            {
                "raw_score_index": 0,
                "source": "original_evaluate_result_0",
                "status": "scored",
            },
            sort_keys=True,
        ) + "\n"
        stdout = f"original evaluate raw_scores[0]={score}\n"
        try:
            await self.ale_sandbox.write_file(stdout_path, stdout)
            await self.ale_sandbox.write_file(status_path, status)
            await self.ale_sandbox.write_file(reward_path, reward)
        except Exception as exc:
            await self.ale_sandbox.rm([reward_path, status_path, stdout_path])
            raise AleQemuInfrastructureError(
                f"failed to publish verifier result: {type(exc).__name__}: {exc}"
            ) from exc
        return ExecResult(stdout="", stderr="", return_code=0)

    async def _verify_remote_reference(self) -> None:
        """Bind verifier evaluation to the packaged reference closure."""

        reference_target = _remote_join(
            self._manifest["os"], self._manifest["task_root"], "reference"
        )
        try:
            if not await self.ale_sandbox.exists(reference_target):
                raise AleQemuInfrastructureError(
                    "verifier reference is missing before evaluate"
                )
            entries = await self.ale_sandbox.list_dir(reference_target)
        except AleQemuInfrastructureError:
            raise
        except Exception as exc:
            raise AleQemuInfrastructureError(
                f"verifier reference inspection failed: {type(exc).__name__}: {exc}"
            ) from exc

        actual: dict[str, str] = {}
        for entry in entries:
            if not isinstance(entry, dict):
                raise AleQemuInfrastructureError("invalid verifier reference listing")
            relative = self._safe_remote_relative(entry.get("relpath"))
            if entry.get("is_dir"):
                continue
            relative_posix = "/".join(relative)
            if relative_posix in actual:
                raise AleQemuInfrastructureError(
                    f"duplicate verifier reference entry: {relative_posix}"
                )
            actual[relative_posix] = _remote_join(
                self._manifest["os"], reference_target, *relative
            )

        expected = {
            _safe_relative(path, label="reference_sha256 path")
            .relative_to("reference")
            .as_posix(): digest
            for path, digest in self._reference_sha256.items()
        }
        if set(actual) != set(expected):
            raise AleQemuInfrastructureError(
                "verifier reference closure mismatch "
                f"(extra={sorted(set(actual) - set(expected))[:5]}, "
                f"missing={sorted(set(expected) - set(actual))[:5]})"
            )
        for relative, remote_path in actual.items():
            try:
                content = await self.ale_sandbox.read_file(remote_path)
            except Exception as exc:
                raise AleQemuInfrastructureError(
                    f"verifier reference read failed at {relative}: "
                    f"{type(exc).__name__}: {exc}"
                ) from exc
            if hashlib.sha256(content).hexdigest() != expected[relative]:
                raise AleQemuInfrastructureError(
                    f"verifier reference hash mismatch: {relative}"
                )

    async def upload_file(self, source_path: Path | str, target_path: str) -> None:
        if not self._started:
            raise RuntimeError("upload_file() requires a started environment")
        source = Path(source_path)
        if source.is_symlink() or not source.is_file():
            raise AleQemuInfrastructureError(f"upload source is not a regular file: {source}")
        parent = ntpath.dirname(target_path) if self._manifest["os"] == "windows" else str(PurePosixPath(target_path).parent)
        await self.ale_sandbox.mkdir(parent)
        try:
            await self.ale_sandbox.upload_local_file(str(source), target_path)
        except Exception as exc:
            raise AleQemuInfrastructureError(f"remote file upload failed: {exc}") from exc

    async def upload_dir(self, source_dir: Path | str, target_dir: str) -> None:
        if not self._started:
            raise RuntimeError("upload_dir() requires a started environment")
        await self._upload_dir_impl(Path(source_dir), target_dir)

    async def _upload_dir_impl(self, source: Path, target_dir: str) -> None:
        _checked_directory(source, label="upload directory")
        await self.ale_sandbox.mkdir(target_dir)
        for path in sorted(source.rglob("*")):
            relative = path.relative_to(source).parts
            remote = _remote_join(self._manifest["os"], target_dir, *relative)
            if path.is_dir():
                await self.ale_sandbox.mkdir(remote)
            else:
                try:
                    await self.ale_sandbox.upload_local_file(str(path), remote)
                except Exception as exc:
                    raise AleQemuInfrastructureError(
                        f"remote directory upload failed at {path}: {exc}"
                    ) from exc

    async def download_file(self, source_path: str, target_path: Path | str) -> None:
        if not self._started:
            raise RuntimeError("download_file() requires a started environment")
        if not await self.is_file(source_path):
            raise FileNotFoundError(source_path)
        target = Path(target_path)
        target.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as stream:
            staged = Path(stream.name)
        try:
            ok = await self.ale_sandbox.download_to_local(
                source_path, str(staged), timeout=60
            )
            if not ok:
                raise AleQemuInfrastructureError(
                    f"remote file download failed: {source_path}"
                )
            os.replace(staged, target)
        finally:
            staged.unlink(missing_ok=True)

    async def download_dir(self, source_dir: str, target_dir: Path | str) -> None:
        if not self._started:
            raise RuntimeError("download_dir() requires a started environment")
        if not await self.is_dir(source_dir):
            raise FileNotFoundError(source_dir)
        try:
            entries = await self.ale_sandbox.list_dir(source_dir)
        except Exception as exc:
            raise AleQemuInfrastructureError(f"remote directory listing failed: {exc}") from exc
        target = Path(target_dir)
        target.mkdir(parents=True, exist_ok=True)
        for entry in entries:
            relative_raw = entry.get("relpath") if isinstance(entry, dict) else None
            relative = self._safe_remote_relative(relative_raw)
            local = target.joinpath(*relative)
            remote = _remote_join(self._manifest["os"], source_dir, *relative)
            if entry.get("is_dir"):
                local.mkdir(parents=True, exist_ok=True)
                continue
            local.parent.mkdir(parents=True, exist_ok=True)
            await self.download_file(remote, local)

    def _safe_remote_relative(self, raw: Any) -> tuple[str, ...]:
        if not isinstance(raw, str) or not raw:
            raise AleQemuInfrastructureError("invalid remote directory entry")
        if self._manifest["os"] == "windows":
            path = PureWindowsPath(raw)
        else:
            if "\\" in raw:
                raise AleQemuInfrastructureError("invalid POSIX remote entry")
            path = PurePosixPath(raw)
        if path.is_absolute() or any(part in {"", ".", ".."} for part in path.parts):
            raise AleQemuInfrastructureError(f"unsafe remote directory entry: {raw!r}")
        return tuple(path.parts)

    async def is_dir(self, path: str, user: str | int | None = None) -> bool:
        return await self._path_kind(path, directory=True, user=user)

    async def is_file(self, path: str, user: str | int | None = None) -> bool:
        return await self._path_kind(path, directory=False, user=user)

    async def _path_kind(
        self, path: str, *, directory: bool, user: str | int | None
    ) -> bool:
        result = await self.exec(
            self._path_kind_check_command(path, require_dir=directory),
            timeout_sec=10,
            user=user,
        )
        return result.return_code == 0


__all__ = [
    "AleQemuContractError",
    "AleQemuEnvironment",
    "AleQemuInfrastructureError",
    "LINUX_MARKER_SCRIPT",
    "MARKER_PROTOCOL",
    "SCORE_STATUS_FILENAME",
    "WINDOWS_MARKER_SCRIPT",
]
