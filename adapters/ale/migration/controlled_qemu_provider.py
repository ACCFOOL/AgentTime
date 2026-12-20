"""Task-local Docker constraints for the existing ALE QEMU provider.

This module does not copy the provider lifecycle.  It builds a narrow subclass
that retains the official provider's disk resolution/verification, overlay,
readiness, session, release, and cleanup behavior while replacing only resource
shape resolution and the VM runner's ``docker run`` command.
"""

from __future__ import annotations

import json
import re
import shutil
from contextvars import ContextVar
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable, Mapping


_NETWORK_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_.-]{0,127}$")
_LOG_SIZE_RE = re.compile(r"^[1-9][0-9]*[kKmMgG]$")
_DOCKER_SIZE_RE = re.compile(r"^([1-9][0-9]*)([kKmMgG])$")
_RESERVED_NETWORKS = frozenset({"bridge", "default", "host", "none"})
_MIB = 1024 * 1024
_OVERLAY_CPUS = "1"
_OVERLAY_MEMORY_MB = 1024
_OVERLAY_PIDS_LIMIT = 128

DockerRunner = Callable[..., Awaitable[tuple[int, str, str]]]


def _positive_int(value: Any, *, field: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or value <= 0:
        raise ValueError(f"{field} must be a positive integer")
    return value


@dataclass(frozen=True, slots=True)
class ControlledQemuConfig:
    """Explicit per-job limits for one QEMU runner container."""

    docker_network: str
    memory_overhead_mb: int
    host_memory_reserve_mb: int
    min_host_disk_free_mb: int
    pids_limit: int
    log_max_size: str
    log_max_file: int

    @classmethod
    def from_mapping(cls, raw: Mapping[str, Any]) -> "ControlledQemuConfig":
        if not isinstance(raw, Mapping):
            raise TypeError("controlled_qemu_config must be a mapping")
        expected = {
            "docker_network",
            "memory_overhead_mb",
            "host_memory_reserve_mb",
            "min_host_disk_free_mb",
            "pids_limit",
            "log_max_size",
            "log_max_file",
        }
        missing = sorted(expected - raw.keys())
        extra = sorted(raw.keys() - expected)
        if missing or extra:
            raise ValueError(
                "controlled_qemu_config fields mismatch "
                f"(missing={missing}, extra={extra})"
            )

        network = raw["docker_network"]
        if not isinstance(network, str) or not _NETWORK_RE.fullmatch(network):
            raise ValueError("docker_network must be an explicit Docker network name")
        if network.casefold() in _RESERVED_NETWORKS:
            raise ValueError("docker_network must be a non-default local bridge network")

        log_size = raw["log_max_size"]
        if not isinstance(log_size, str) or not _LOG_SIZE_RE.fullmatch(log_size):
            raise ValueError("log_max_size must be a positive Docker size such as '20m'")

        return cls(
            docker_network=network,
            memory_overhead_mb=_positive_int(
                raw["memory_overhead_mb"], field="memory_overhead_mb"
            ),
            host_memory_reserve_mb=_positive_int(
                raw["host_memory_reserve_mb"], field="host_memory_reserve_mb"
            ),
            min_host_disk_free_mb=_positive_int(
                raw["min_host_disk_free_mb"], field="min_host_disk_free_mb"
            ),
            pids_limit=_positive_int(raw["pids_limit"], field="pids_limit"),
            log_max_size=log_size.lower(),
            log_max_file=_positive_int(
                raw["log_max_file"], field="log_max_file"
            ),
        )


@dataclass(frozen=True, slots=True)
class _AcquireContext:
    snapshot: Any
    vcpus: int
    memory_gb: int


def _host_available_memory_mb() -> int:
    try:
        for line in Path("/proc/meminfo").read_text(encoding="ascii").splitlines():
            if line.startswith("MemAvailable:"):
                fields = line.split()
                if len(fields) >= 2:
                    return int(fields[1]) // 1024
    except (OSError, UnicodeError, ValueError):
        pass
    raise RuntimeError("cannot determine host MemAvailable for QEMU capacity gate")


def _host_disk_free_mb(path: Path) -> int:
    try:
        return shutil.disk_usage(path).free // _MIB
    except OSError as exc:
        raise RuntimeError(f"cannot determine host disk availability for {path}") from exc


def _docker_size_mb(value: str) -> int:
    match = _DOCKER_SIZE_RE.fullmatch(value)
    if match is None:
        raise ValueError(f"unsupported QEMU shm_size for controlled provider: {value!r}")
    amount = int(match.group(1))
    unit = match.group(2).lower()
    if unit == "k":
        return max(1, (amount + 1023) // 1024)
    if unit == "g":
        return amount * 1024
    return amount


def _checked_mount_path(
    raw: Path,
    *,
    allowed_root: Path,
    label: str,
    directory: bool,
) -> Path:
    path = Path(raw)
    if path.is_symlink():
        raise RuntimeError(f"controlled QEMU rejects symlink {label}: {path}")
    try:
        resolved = path.resolve(strict=True)
    except OSError as exc:
        raise RuntimeError(f"controlled QEMU missing {label}: {path}") from exc
    if resolved == allowed_root or not resolved.is_relative_to(allowed_root):
        raise RuntimeError(f"controlled QEMU {label} escapes the workspace root")
    if any(part.casefold() == "docker.sock" for part in resolved.parts):
        raise RuntimeError(f"controlled QEMU rejects Docker socket {label}")
    if directory and not resolved.is_dir():
        raise RuntimeError(f"controlled QEMU {label} must be a directory")
    if not directory and not resolved.is_file():
        raise RuntimeError(f"controlled QEMU {label} must be a regular file")
    return resolved


class _ControlledQemuProviderMixin:
    _controlled_config: ControlledQemuConfig
    _controlled_allowed_root: Path
    _controlled_run_docker: DockerRunner
    _controlled_acquire_context: ContextVar[_AcquireContext | None]

    async def acquire(self, spec: Any) -> Any:
        """Delegate the lifecycle while carrying immutable per-call shape data."""

        snapshot = self.config.snapshots.get(spec.snapshot)
        if snapshot is None or getattr(spec, "gpu", None):
            return await super().acquire(spec)
        vcpus, memory_gb = self._resolve_shape(snapshot, spec)
        self._validate_capacity(
            snapshot=snapshot,
            container_memory_mb=self._container_memory_mb(
                snapshot=snapshot,
                memory_gb=memory_gb,
            ),
        )
        context = _AcquireContext(
            snapshot=snapshot,
            vcpus=vcpus,
            memory_gb=memory_gb,
        )
        token = self._controlled_acquire_context.set(context)
        try:
            return await super().acquire(spec)
        finally:
            self._controlled_acquire_context.reset(token)

    def _resolve_shape(self, snapshot: Any, spec: Any) -> tuple[int, int]:
        vcpus, memory_gb = super()._resolve_shape(snapshot, spec)
        if not isinstance(spec.vcpus, int) or spec.vcpus <= 0:
            raise RuntimeError("controlled QEMU requires the original task vCPU shape")
        if not isinstance(spec.memory_gb, int) or spec.memory_gb <= 0:
            raise RuntimeError("controlled QEMU requires the original task memory shape")
        if vcpus != spec.vcpus or memory_gb != spec.memory_gb:
            raise RuntimeError(
                "QEMU snapshot resource overrides differ from the original task shape"
            )
        return spec.vcpus, spec.memory_gb

    async def _validate_network(self) -> None:
        policy = self._controlled_config
        rc, stdout, stderr = await self._controlled_run_docker(
            "network",
            "inspect",
            "--format",
            "{{json .}}",
            policy.docker_network,
            check=False,
        )
        if rc != 0:
            raise RuntimeError(
                f"approved Docker network is unavailable: {stderr or stdout or rc}"
            )
        try:
            details = json.loads(stdout)
        except json.JSONDecodeError as exc:
            raise RuntimeError("Docker network inspection returned invalid JSON") from exc
        if (
            not isinstance(details, dict)
            or details.get("Name") != policy.docker_network
            or details.get("Driver") != "bridge"
            or details.get("Scope") != "local"
        ):
            raise RuntimeError(
                "approved Docker network must be the named local bridge network"
            )

    def _validate_capacity(self, *, snapshot: Any, container_memory_mb: int) -> None:
        policy = self._controlled_config
        required_memory_mb = container_memory_mb + policy.host_memory_reserve_mb
        available_memory_mb = _host_available_memory_mb()
        if available_memory_mb < required_memory_mb:
            raise RuntimeError(
                "insufficient host memory for unchanged guest shape plus overhead "
                f"and reserve: need {required_memory_mb} MiB, "
                f"available {available_memory_mb} MiB"
            )

        checked_devices: set[int] = set()
        for label, root in (
            ("runtime_root", Path(snapshot.runtime_root)),
            ("image_cache_dir", Path(snapshot.image_cache_dir)),
        ):
            checked = _checked_mount_path(
                root,
                allowed_root=self._controlled_allowed_root,
                label=label,
                directory=True,
            )
            device = checked.stat().st_dev
            if device in checked_devices:
                continue
            checked_devices.add(device)
            free_mb = _host_disk_free_mb(checked)
            if free_mb < policy.min_host_disk_free_mb:
                raise RuntimeError(
                    f"insufficient host disk reserve at {label}: need "
                    f"{policy.min_host_disk_free_mb} MiB free, found {free_mb} MiB"
                )

    def _validate_launch_inputs(
        self,
        *,
        snapshot: Any,
        base_qcow2: Path,
        storage_dir: Path,
        exchange_dir: Path,
        memory_gb: int,
    ) -> tuple[Path, Path, Path, int]:
        container_memory_mb = self._container_memory_mb(
            snapshot=snapshot,
            memory_gb=memory_gb,
        )
        self._validate_capacity(
            snapshot=snapshot,
            container_memory_mb=container_memory_mb,
        )
        return (
            _checked_mount_path(
                Path(base_qcow2),
                allowed_root=self._controlled_allowed_root,
                label="base_qcow2",
                directory=False,
            ),
            _checked_mount_path(
                Path(storage_dir),
                allowed_root=self._controlled_allowed_root,
                label="storage_dir",
                directory=True,
            ),
            _checked_mount_path(
                Path(exchange_dir),
                allowed_root=self._controlled_allowed_root,
                label="exchange_dir",
                directory=True,
            ),
            container_memory_mb,
        )

    def _container_memory_mb(self, *, snapshot: Any, memory_gb: int) -> int:
        policy = self._controlled_config
        shm_mb = _docker_size_mb(snapshot.shm_size)
        if policy.memory_overhead_mb < shm_mb:
            raise RuntimeError(
                "memory_overhead_mb must cover the configured QEMU shm_size"
            )
        return memory_gb * 1024 + policy.memory_overhead_mb

    async def _create_overlay(
        self,
        *,
        snapshot: Any,
        base_qcow2: Path,
        storage_dir: Path,
    ) -> None:
        """Create the overlay with limits, after the complete pre-run gate."""

        context = self._controlled_acquire_context.get()
        if context is None or context.snapshot is not snapshot:
            raise RuntimeError("controlled QEMU overlay requires acquire context")
        base_qcow2, storage_dir, _, _ = self._validate_launch_inputs(
            snapshot=snapshot,
            base_qcow2=base_qcow2,
            storage_dir=storage_dir,
            exchange_dir=storage_dir.parent / "exchange",
            memory_gb=context.memory_gb,
        )
        policy = self._controlled_config
        overlay_memory = f"{_OVERLAY_MEMORY_MB}m"
        await self._controlled_run_docker(
            "run",
            "--rm",
            f"--pull={snapshot.runner_pull_policy}",
            "--network",
            "none",
            "--security-opt",
            "no-new-privileges=true",
            "--cpus",
            _OVERLAY_CPUS,
            "--memory",
            overlay_memory,
            "--memory-swap",
            overlay_memory,
            "--pids-limit",
            str(_OVERLAY_PIDS_LIMIT),
            "--log-driver",
            "json-file",
            "--log-opt",
            f"max-size={policy.log_max_size}",
            "--log-opt",
            f"max-file={policy.log_max_file}",
            "--entrypoint",
            "qemu-img",
            "--mount",
            f"type=bind,src={base_qcow2},dst=/images/base.qcow2,readonly",
            "--mount",
            f"type=bind,src={storage_dir},dst=/storage",
            snapshot.runner_image,
            "create",
            "-f",
            "qcow2",
            "-F",
            "qcow2",
            "-b",
            "/images/base.qcow2",
            "/storage/data.qcow2",
        )
        overlay = storage_dir / "data.qcow2"
        if not overlay.is_file() or overlay.stat().st_size == 0:
            raise RuntimeError(f"qemu-img did not create overlay disk: {overlay}")

    async def _start_container(
        self,
        *,
        snapshot: Any,
        name: str,
        task_id: str,
        base_qcow2: Path,
        storage_dir: Path,
        exchange_dir: Path,
        cua_port: int,
        vcpus: int,
        memory_gb: int,
    ) -> None:
        if snapshot.bind_address != "127.0.0.1":
            raise RuntimeError("controlled QEMU requires bind_address=127.0.0.1")
        if vcpus <= 0 or memory_gb <= 0:
            raise RuntimeError("controlled QEMU refuses nonpositive task resources")

        policy = self._controlled_config
        base_qcow2, storage_dir, exchange_dir, container_memory_mb = (
            self._validate_launch_inputs(
                snapshot=snapshot,
                base_qcow2=base_qcow2,
                storage_dir=storage_dir,
                exchange_dir=exchange_dir,
                memory_gb=memory_gb,
            )
        )
        await self._validate_network()

        memory_limit = f"{container_memory_mb}m"
        run_args = [
            "run",
            "-d",
            f"--pull={snapshot.runner_pull_policy}",
            "--name",
            name,
            "--label",
            "io.agents-last-exam.provider=qemu",
            "--label",
            f"io.agents-last-exam.task={task_id or 'unknown'}",
            "--network",
            policy.docker_network,
            "--device=/dev/kvm",
            "--cap-add",
            "NET_ADMIN",
            "--security-opt",
            "no-new-privileges=true",
            "--cpus",
            str(vcpus),
            "--memory",
            memory_limit,
            "--memory-swap",
            memory_limit,
            "--pids-limit",
            str(policy.pids_limit),
            "--log-driver",
            "json-file",
            "--log-opt",
            f"max-size={policy.log_max_size}",
            "--log-opt",
            f"max-file={policy.log_max_file}",
            f"--shm-size={snapshot.shm_size}",
            "--mount",
            f"type=bind,src={base_qcow2},dst=/images/base.qcow2,readonly",
            "--mount",
            f"type=bind,src={storage_dir},dst=/storage",
            "--mount",
            f"type=bind,src={exchange_dir},dst=/shared",
            "--publish",
            f"127.0.0.1:0:{cua_port}",
            "--publish",
            "127.0.0.1:0:8006",
            "--env",
            f"RAM_SIZE={memory_gb}G",
            "--env",
            f"CPU_CORES={vcpus}",
            "--env",
            "CPU_MODEL=host",
            "--env",
            "HV=N",
            "--env",
            "VM_NET_IP=172.30.0.2",
            snapshot.runner_image,
        ]
        await self._controlled_run_docker(*run_args)


def make_controlled_qemu_provider(
    *,
    base_provider_class: type,
    run_docker: DockerRunner,
    provider_config: Mapping[str, Any],
    controlled_config: ControlledQemuConfig,
    allowed_host_root: Path,
) -> Any:
    """Instantiate a constrained subclass of the checked-in QEMU provider."""

    root = Path(allowed_host_root).resolve(strict=True)
    if root == Path(root.anchor):
        raise ValueError("controlled QEMU allowed_host_root may not be a filesystem root")
    if not root.is_dir():
        raise ValueError("controlled QEMU allowed_host_root must be a directory")
    if not callable(run_docker):
        raise TypeError("controlled QEMU requires the provider's Docker runner")

    class ControlledQemuProvider(_ControlledQemuProviderMixin, base_provider_class):
        pass

    instance = ControlledQemuProvider(provider_config)
    instance._controlled_config = controlled_config
    instance._controlled_allowed_root = root
    instance._controlled_run_docker = run_docker
    instance._controlled_acquire_context = ContextVar(
        f"controlled_qemu_acquire_{id(instance)}",
        default=None,
    )
    return instance


__all__ = ["ControlledQemuConfig", "make_controlled_qemu_provider"]
