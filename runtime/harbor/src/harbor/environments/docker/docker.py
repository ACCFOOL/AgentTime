import asyncio
import asyncio.subprocess
import hashlib
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

from harbor.environments.base import BaseEnvironment, ExecResult
from harbor.environments.capabilities import EnvironmentCapabilities
from harbor.environments.docker import (
    COMPOSE_BASE_PATH,
    COMPOSE_BUILD_PATH,
    COMPOSE_NO_NETWORK_PATH,
    COMPOSE_PREBUILT_PATH,
    COMPOSE_WINDOWS_KEEPALIVE_PATH,
    write_mounts_compose_file,
)
from harbor.environments.docker.compose_env import (
    ComposeInfraEnvVars,
    legacy_log_mount_env_vars,
    merge_compose_env,
)
from harbor.environments.docker.model_only import (
    ALLOWED_HOSTS,
    check_network,
    validate_topology,
)
from harbor.models.environment_type import EnvironmentType
from harbor.models.task.config import EnvironmentConfig, TaskOS
from harbor.models.trial.paths import TrialPaths
from harbor.utils.env import resolve_env_vars


def _sanitize_docker_image_name(name: str) -> str:
    """
    Sanitize a name to be a valid Docker image name.

    See: https://github.com/opencontainers/distribution-spec/blob/5e57cc0a07ea002e507a65d4757e823f133fcb52/spec.md#pulling-manifests
    """
    # Convert to lowercase
    name = name.lower()
    # If the first character is not alphanumeric, prepend '0'
    if not re.match(r"^[a-z0-9]", name):
        name = "0" + name
    # Replace any character that is not a-z, 0-9, ., _, - with -
    # Note: / is not allowed here because we want only one directory hierarchy.
    name = re.sub(r"[^a-z0-9._-]", "-", name)
    return name


def _sanitize_docker_compose_project_name(name: str) -> str:
    """
    Sanitize a name to be a valid Docker Compose project name.

    See: https://docs.docker.com/compose/how-tos/project-name/
    """
    # Convert to lowercase
    name = name.lower()
    # If the first character is not alphanumeric, prepend '0'
    if not re.match(r"^[a-z0-9]", name):
        name = "0" + name
    # Replace any character that is not a-z, 0-9, -, or _ with -
    name = re.sub(r"[^a-z0-9_-]", "-", name)
    return name


class DockerEnvironment(BaseEnvironment):
    _DOCKER_COMPOSE_BASE_PATH = COMPOSE_BASE_PATH
    _DOCKER_COMPOSE_BUILD_PATH = COMPOSE_BUILD_PATH
    _DOCKER_COMPOSE_PREBUILT_PATH = COMPOSE_PREBUILT_PATH
    _DOCKER_COMPOSE_NO_NETWORK_PATH = COMPOSE_NO_NETWORK_PATH

    _DOCKER_COMPOSE_WINDOWS_KEEPALIVE_PATH = COMPOSE_WINDOWS_KEEPALIVE_PATH

    # Class-level lock per image name to prevent parallel builds of the same image.
    _image_build_locks: dict[str, asyncio.Lock] = {}

    @staticmethod
    def _detect_daemon_os() -> str | None:
        """Return the Docker daemon's OSType (e.g. 'linux' or 'windows'), or None on error."""
        try:
            result = subprocess.run(
                ["docker", "info", "--format", "{{.OSType}}"],
                capture_output=True,
                text=True,
                timeout=10,
            )
            value = result.stdout.strip().lower()
            return value or None
        except Exception:
            return None

    @staticmethod
    def _detect_windows_containers() -> bool:
        """Detect if Docker is running in Windows container mode.

        Retained for back-compat with existing test fixtures.  New code should
        rely on :attr:`os` derived from ``task.toml``'s ``[environment].os``
        field; this helper is now used only for daemon-mode validation.
        """
        if sys.platform != "win32":
            return False
        return DockerEnvironment._detect_daemon_os() == "windows"

    @classmethod
    def preflight(cls) -> None:
        if not shutil.which("docker"):
            raise SystemExit(
                "Docker is not installed or not on PATH. "
                "Please install Docker and try again."
            )
        try:
            subprocess.run(
                ["docker", "info"],
                capture_output=True,
                timeout=10,
                check=True,
            )
        except (subprocess.CalledProcessError, subprocess.TimeoutExpired):
            raise SystemExit(
                "Docker daemon is not running. Please start Docker and try again."
            )

    def __init__(
        self,
        environment_dir: Path,
        environment_name: str,
        session_id: str,
        trial_paths: TrialPaths,
        task_env_config: EnvironmentConfig,
        keep_containers: bool = False,
        enable_agent_egress: bool = False,
        require_model_only: bool = False,
        model_egress_mode: str | None = None,
        model_egress_proxy_binary: str | None = None,
        model_egress_proxy_image: str | None = None,
        model_egress_upstream_proxy: str | None = None,
        model_egress_allowed_hosts: list[str] | None = None,
        model_egress_policy_id: str = "unversioned",
        image_lock_path: str | None = None,
        remove_task_image_after_trial: bool = False,
        docker_host: str | None = None,
        preserve_images_after_trial: bool = False,
        *args,
        **kwargs,
    ):
        if docker_host is not None and not re.fullmatch(
            r"unix:///[-a-zA-Z0-9_./]+", docker_host
        ):
            raise ValueError("docker_host must be an explicit local Unix socket")
        self._docker_host = docker_host
        requested_mode = (
            model_egress_mode.strip().lower() if model_egress_mode else None
        )
        if requested_mode not in {None, "auto", "record", "enforce"}:
            raise ValueError("model_egress_mode must be auto, enforce, or unset")
        if enable_agent_egress and requested_mode == "record":
            raise ValueError("record mode is retired for Agent tasks; use enforce")
        if enable_agent_egress and require_model_only and requested_mode is None:
            raise ValueError(
                "subscription Agent requires explicit model-only proxy configuration"
            )
        mode = "enforce" if enable_agent_egress and requested_mode else None
        self._declared_allow_internet = task_env_config.allow_internet
        if mode:
            # A job-level security policy overrides task defaults, without altering
            # the original task definition or historical evidence.
            task_env_config = task_env_config.model_copy(deep=True)
            task_env_config.allow_internet = False
        super().__init__(
            environment_dir=environment_dir,
            environment_name=environment_name,
            session_id=session_id,
            trial_paths=trial_paths,
            task_env_config=task_env_config,
            **kwargs,
        )

        self._keep_containers = keep_containers
        self._is_windows_container = task_env_config.os == TaskOS.WINDOWS
        self._mounts_compose_temp_dir: tempfile.TemporaryDirectory | None = None
        self._mounts_compose_path: Path | None = None
        self._model_egress_compose_temp_dir: tempfile.TemporaryDirectory | None = None
        self._model_egress_compose_path: Path | None = None

        self._model_egress_mode = mode
        self._model_egress_proxy_binary = (
            Path(model_egress_proxy_binary).expanduser().resolve()
            if model_egress_proxy_binary
            else None
        )
        self._model_egress_proxy_image = model_egress_proxy_image
        self._model_egress_upstream_proxy = model_egress_upstream_proxy
        self._model_egress_allowed_hosts = sorted(
            {
                host.strip().lower().rstrip(".")
                for host in (model_egress_allowed_hosts or [])
                if host.strip()
            }
        )
        self._model_egress_policy_id = model_egress_policy_id
        if (
            mode
            and require_model_only
            and set(self._model_egress_allowed_hosts) != set(ALLOWED_HOSTS)
        ):
            raise ValueError("subscription model endpoint allowlist drift")
        self._image_lock_path = (
            Path(image_lock_path).expanduser().resolve() if image_lock_path else None
        )
        if preserve_images_after_trial and remove_task_image_after_trial:
            raise ValueError("preserve_images_after_trial conflicts with image removal")
        self._preserve_images_after_trial = preserve_images_after_trial
        self._remove_task_image_after_trial = remove_task_image_after_trial
        self._task_image_to_cleanup: str | None = None

        if self._model_egress_mode is not None:
            if self._is_windows_container:
                raise ValueError(
                    "model-only egress currently supports Linux tasks only"
                )
            if self._model_egress_proxy_binary is None or not (
                self._model_egress_proxy_binary.is_file()
            ):
                raise ValueError(
                    "model_egress_proxy_binary must point to an existing host file"
                )
            if not self._model_egress_proxy_image:
                raise ValueError("model_egress_proxy_image is required")
            if not self._model_egress_upstream_proxy:
                raise ValueError("model_egress_upstream_proxy is required")
            if self._model_egress_mode == "enforce":
                if self.task_env_config.allow_internet:
                    raise ValueError(
                        "model_egress_mode=enforce requires allow_internet=false"
                    )
                if not self._model_egress_allowed_hosts:
                    raise ValueError(
                        "model_egress_allowed_hosts is required in enforce mode"
                    )
            elif not self.task_env_config.allow_internet:
                raise ValueError(
                    "model_egress_mode=record is only valid for allow_internet=true"
                )

        # Select the platform-specific file-transfer and exec helpers.
        if self._is_windows_container:
            import uuid

            from harbor.environments.docker.docker_windows import WindowsOps

            self._windows_container_name = f"harbor-{uuid.uuid4().hex[:12]}"
            self._platform = WindowsOps(self, self._windows_container_name)
        else:
            from harbor.environments.docker.docker_unix import UnixOps

            self._windows_container_name: str | None = None
            self._platform = UnixOps(self)

        self._env_vars = ComposeInfraEnvVars(
            main_image_name=_sanitize_docker_image_name(f"hb__{environment_name}"),
            context_dir=str(self.environment_dir.resolve().absolute()),
            prebuilt_image_name=task_env_config.docker_image,
            cpus=task_env_config.cpus,
            memory=f"{task_env_config.memory_mb}M",
        )
        self._use_prebuilt = False

        self._compose_task_env: dict[str, str] = {}
        if task_env_config.env and self._uses_compose:
            self._compose_task_env = resolve_env_vars(task_env_config.env)

    @staticmethod
    def type() -> EnvironmentType:
        return EnvironmentType.DOCKER

    @property
    def _docker_command_prefix(self) -> list[str]:
        host = getattr(self, "_docker_host", None)
        return ["docker", "--host", host] if host else ["docker"]

    @property
    def _uses_compose(self) -> bool:
        return self._environment_docker_compose_path.exists()

    @property
    def capabilities(self) -> EnvironmentCapabilities:
        return EnvironmentCapabilities(
            disable_internet=True,
            windows=True,
            mounted=True,
        )

    @property
    def _dockerfile_path(self) -> Path:
        return self.environment_dir / "Dockerfile"

    @property
    def _environment_docker_compose_path(self) -> Path:
        return self.environment_dir / "docker-compose.yaml"

    @property
    def _docker_compose_paths(self) -> list[Path]:
        """
        Returns the docker-compose file(s) to use.

        Two options for task authors:

        Option 1: Simple task (just Dockerfile)
        - No docker-compose needed
        - Uses: base + build/prebuilt

        Option 2: Task with extra services (docker-compose.yaml)
        - Create docker-compose.yaml with additional services or overrides
        - Uses: base + build/prebuilt + docker-compose.yaml
        - Task file is last so it can override scalars from build/prebuilt
        - Relative paths (e.g. build context) resolve relative to the file
          where they are defined, regardless of -f order

        For Windows-container tasks, a keepalive override is inserted between
        build/prebuilt and the task's own docker-compose.yaml. This lets the
        keepalive override the Linux `tail -f /dev/null` baked into
        build/prebuilt, while still allowing a Windows task's own compose
        file to override the keepalive command if it needs a different
        long-running process.

        When allow_internet is False, the no-network compose file is appended
        last unless model-only egress is enabled. Model-only egress instead
        places the main service on an internal network whose only dual-homed
        peer is an allowlist proxy.
        """
        build_or_prebuilt = (
            self._DOCKER_COMPOSE_PREBUILT_PATH
            if self._use_prebuilt
            else self._DOCKER_COMPOSE_BUILD_PATH
        )

        paths = [self._DOCKER_COMPOSE_BASE_PATH, build_or_prebuilt]

        if self._is_windows_container:
            paths.append(self._DOCKER_COMPOSE_WINDOWS_KEEPALIVE_PATH)

        if self._environment_docker_compose_path.exists():
            paths.append(self._environment_docker_compose_path)

        if self._mounts_compose_path:
            paths.append(self._mounts_compose_path)

        if self._model_egress_compose_path:
            paths.append(self._model_egress_compose_path)
        elif not self.task_env_config.allow_internet:
            paths.append(self._DOCKER_COMPOSE_NO_NETWORK_PATH)

        return paths

    def _write_mounts_compose_file(self) -> Path:
        """Write the trial mounts compose override."""
        self._cleanup_mounts_compose_file()
        self._mounts_compose_temp_dir = tempfile.TemporaryDirectory()
        path = Path(self._mounts_compose_temp_dir.name) / "docker-compose-mounts.json"
        return write_mounts_compose_file(path, list(self._mounts))

    def _cleanup_mounts_compose_file(self) -> None:
        if self._mounts_compose_temp_dir is None:
            return

        try:
            self._mounts_compose_temp_dir.cleanup()
        except OSError as e:
            self.logger.debug(f"Failed to remove mounts compose file: {e}")
        finally:
            self._mounts_compose_temp_dir = None
            self._mounts_compose_path = None

    def _write_model_egress_compose_file(self) -> Path | None:
        self._cleanup_model_egress_compose_file()
        if self._model_egress_mode is None:
            return None

        if self._model_egress_proxy_binary is None:
            raise RuntimeError("model egress proxy binary was not configured")
        if self._model_egress_proxy_image is None:
            raise RuntimeError("model egress proxy image was not configured")
        if self._model_egress_upstream_proxy is None:
            raise RuntimeError("model egress upstream proxy was not configured")

        audit_dir = self.trial_paths.trial_dir / "model_egress"
        audit_dir.mkdir(parents=True, exist_ok=True)
        audit_log = audit_dir / "proxy.jsonl"
        audit_log.touch(exist_ok=True)
        audit_log.chmod(0o666)
        self._model_egress_compose_temp_dir = tempfile.TemporaryDirectory()
        path = (
            Path(self._model_egress_compose_temp_dir.name)
            / "docker-compose-model-egress.json"
        )

        main: dict[str, object] = {"depends_on": ["model-egress"]}
        if self._model_egress_mode == "enforce":
            main["networks"] = ["model-internal"]

        compose = {
            "services": {
                "main": main,
                "model-egress": {
                    "image": self._model_egress_proxy_image,
                    "pull_policy": "never",
                    "entrypoint": ["/harbor-model-egress-proxy"],
                    "environment": {
                        "UPSTREAM_PROXY": self._model_egress_upstream_proxy,
                        "ALLOWED_HOSTS": ",".join(self._model_egress_allowed_hosts),
                        "ALLOWED_PORTS": "443",
                        "DISCOVERY_MODE": (
                            "1" if self._model_egress_mode == "record" else "0"
                        ),
                        "AUDIT_LOG": "/logs/model-egress/proxy.jsonl",
                        "POLICY_ID": self._model_egress_policy_id,
                    },
                    "volumes": [
                        {
                            "type": "bind",
                            "source": str(self._model_egress_proxy_binary),
                            "target": "/harbor-model-egress-proxy",
                            "read_only": True,
                        },
                        {
                            "type": "bind",
                            "source": str(audit_log.resolve().absolute()),
                            "target": "/logs/model-egress/proxy.jsonl",
                        },
                    ],
                    "networks": ["model-internal", "default"],
                    "read_only": True,
                    "cap_drop": ["ALL"],
                    "security_opt": ["no-new-privileges:true"],
                    "restart": "no",
                },
            },
            "networks": {
                "model-internal": {"internal": True},
                "default": {},
            },
        }
        path.write_text(json.dumps(compose, indent=2) + "\n")
        return path

    def _cleanup_model_egress_compose_file(self) -> None:
        if self._model_egress_compose_temp_dir is None:
            return

        try:
            self._model_egress_compose_temp_dir.cleanup()
        except OSError as e:
            self.logger.debug(f"Failed to remove model egress compose file: {e}")
        finally:
            self._model_egress_compose_temp_dir = None
            self._model_egress_compose_path = None

    @property
    def _main_image_name(self) -> str:
        project = _sanitize_docker_compose_project_name(self.session_id)
        return f"{project}-main"

    def _compose_infra_env_vars(self) -> dict[str, str]:
        env_vars = self._env_vars.to_env_dict(include_os_env=False)
        if not self._use_prebuilt:
            env_vars.pop("PREBUILT_IMAGE_NAME", None)
        env_vars.update(legacy_log_mount_env_vars(self._mounts, host_value="source"))
        return env_vars

    def _compose_env_vars(self, include_os_env: bool = True) -> dict[str, str]:
        user_env: dict[str, str] = {}
        if self._compose_task_env:
            user_env.update(self._compose_task_env)
        if self._persistent_env:
            user_env.update(self._persistent_env)

        infra = self._compose_infra_env_vars()
        env_vars = merge_compose_env(
            base_env=os.environ if include_os_env else None,
            user_env=user_env,
            infra_env=infra,
            logger=self.logger,
        )
        # Inject after user env so it cannot be accidentally overridden.
        if self._windows_container_name:
            env_vars["HARBOR_CONTAINER_NAME"] = self._windows_container_name
        return env_vars

    def _validate_definition(self):
        if (
            not self._dockerfile_path.exists()
            and not self._environment_docker_compose_path.exists()
        ):
            raise FileNotFoundError(
                f"{self._dockerfile_path} and {self._environment_docker_compose_path} "
                "not found. Please ensure at least one of these files exist."
            )

    async def _run_docker_compose_command(
        self, command: list[str], check: bool = True, timeout_sec: int | None = None
    ) -> ExecResult:
        """Run a docker compose command and return the result."""
        full_command = [
            *self._docker_command_prefix,
            "compose",
            "--project-name",
            _sanitize_docker_compose_project_name(self.session_id),
            "--project-directory",
            str(self.environment_dir.resolve().absolute()),
        ]
        for path in self._docker_compose_paths:
            full_command.extend(["-f", str(path.resolve().absolute())])
        full_command.extend(command)

        env = self._compose_env_vars(include_os_env=True)

        process = await asyncio.create_subprocess_exec(
            *full_command,
            env=env,
            stdin=asyncio.subprocess.DEVNULL,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.STDOUT,
        )

        try:
            if timeout_sec:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(), timeout=timeout_sec
                )
            else:
                stdout_bytes, stderr_bytes = await process.communicate()
        except TimeoutError:
            process.terminate()
            try:
                stdout_bytes, stderr_bytes = await asyncio.wait_for(
                    process.communicate(), timeout=5
                )
            except TimeoutError:
                process.kill()
                stdout_bytes, stderr_bytes = await process.communicate()
            raise RuntimeError(f"Command timed out after {timeout_sec} seconds")

        stdout = stdout_bytes.decode(errors="replace") if stdout_bytes else None
        stderr = stderr_bytes.decode(errors="replace") if stderr_bytes else None

        result = ExecResult(
            stdout=stdout,
            stderr=stderr,
            return_code=process.returncode or 0,
        )

        if check and result.return_code != 0:
            raise RuntimeError(
                f"Docker compose command failed for environment {self.environment_name}. "
                f"Command: {' '.join(full_command)}. "
                f"Return code: {result.return_code}. "
                f"Stdout: {result.stdout}. "
                f"Stderr: {result.stderr}. "
            )

        return result

    def _validate_daemon_mode(self) -> None:
        """Verify the Docker daemon mode matches the task's declared OS.

        Raises ``RuntimeError`` with remediation guidance when the task
        targets Windows but Docker Desktop is in Linux container mode (or
        vice versa), or when a Windows task is launched on a non-Windows
        host.
        """
        if self._is_windows_container and sys.platform != "win32":
            raise RuntimeError(
                "Task declares [environment].os = 'windows' but the host is "
                f"not Windows ({sys.platform!r}). Windows containers require "
                "a Windows host with Docker Desktop in Windows container mode."
            )

        if getattr(self, "_docker_host", None):
            result = subprocess.run(
                [*self._docker_command_prefix, "info", "--format", "{{.OSType}}"],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
            daemon_os = result.stdout.strip().lower()
        else:
            daemon_os = self._detect_daemon_os()
        if daemon_os is None:
            # Could not query the daemon; defer to docker compose to error.
            return

        expected = "windows" if self._is_windows_container else "linux"
        if daemon_os != expected:
            switch_to = "Windows" if expected == "windows" else "Linux"
            raise RuntimeError(
                f"Task declares [environment].os = {expected!r} but the Docker "
                f"daemon is running in {daemon_os!r} container mode. "
                f"Switch Docker Desktop to {switch_to} containers "
                "(right-click the system tray icon → 'Switch to "
                f"{switch_to} containers...') and try again."
            )

    async def _validate_image_os(self, image_name: str) -> None:
        """Verify the Docker image's OS matches the task's declared OS.

        Runs ``docker inspect --format "{{.Os}}" <image>`` and raises
        ``RuntimeError`` on mismatch.  Silently skipped when the image cannot
        be inspected (e.g. not yet pulled in unusual edge cases).
        """
        try:
            result = await asyncio.create_subprocess_exec(
                *self._docker_command_prefix,
                "inspect",
                "--format",
                "{{.Os}}",
                image_name,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
            )
            stdout, _ = await result.communicate()
        except Exception as e:
            self.logger.debug(f"Skipping image OS validation for {image_name}: {e}")
            return

        if result.returncode != 0:
            self.logger.debug(
                f"Skipping image OS validation for {image_name}: "
                f"docker inspect returned {result.returncode}"
            )
            return

        image_os = stdout.decode("utf-8", errors="replace").strip().lower()
        expected = "windows" if self._is_windows_container else "linux"
        if image_os and image_os != expected:
            raise RuntimeError(
                f"Task declares [environment].os = {expected!r} but Docker image "
                f"{image_name!r} reports OS {image_os!r}. Use a "
                f"{expected}-compatible base image, or update [environment].os "
                "in task.toml to match the image."
            )

    async def _inspect_docker_image(self, image_name: str) -> dict:
        process = await asyncio.create_subprocess_exec(
            *self._docker_command_prefix,
            "image",
            "inspect",
            image_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        if process.returncode != 0:
            detail = stderr.decode("utf-8", errors="replace").strip()
            raise RuntimeError(
                f"Could not inspect Docker image {image_name!r} for image locking: "
                f"{detail or f'exit code {process.returncode}'}"
            )

        try:
            return json.loads(stdout)[0]
        except (json.JSONDecodeError, IndexError, KeyError, TypeError) as exc:
            raise RuntimeError(
                f"Docker returned invalid image metadata for {image_name!r}"
            ) from exc

    @staticmethod
    def _built_image_content_digest(image: dict) -> str:
        """Return a stable semantic digest for a locally built image.

        Docker Compose injects the project name into ``com.docker.compose.*``
        labels. Interim and final verifier builds therefore have different image
        IDs even when their filesystem and runtime configuration are identical.
        Excluding only those orchestration labels preserves drift detection for
        layers, commands, environment variables, ports, and user configuration.
        """
        config = dict(image.get("Config") or {})
        labels = {
            key: value
            for key, value in (config.get("Labels") or {}).items()
            if not key.startswith("com.docker.compose.")
        }
        if labels:
            config["Labels"] = labels
        else:
            config.pop("Labels", None)

        semantic_image = {
            "architecture": image.get("Architecture"),
            "config": config,
            "os": image.get("Os"),
            "rootfs": image.get("RootFS"),
            "variant": image.get("Variant"),
        }
        encoded = json.dumps(
            semantic_image, sort_keys=True, separators=(",", ":")
        ).encode()
        return f"sha256:{hashlib.sha256(encoded).hexdigest()}"

    async def _record_or_validate_image_lock(
        self, image_name: str, *, lock_key: str | None = None
    ) -> None:
        """Lock a prebuilt image ID or stable locally built image content."""
        if self._image_lock_path is None:
            return

        stable_key = lock_key or image_name
        is_built_image = stable_key.startswith("built:")
        image = await self._inspect_docker_image(image_name)
        record = {
            "image": image_name,
            "lock_key": stable_key,
            "id": image["Id"],
            "repo_digests": sorted(image.get("RepoDigests") or []),
        }
        if is_built_image:
            record["content_digest"] = self._built_image_content_digest(image)

        lock_path = self._image_lock_path
        lock_path.parent.mkdir(parents=True, exist_ok=True)
        manifest: dict = {"schema_version": 1, "images": {}}
        if lock_path.exists():
            try:
                manifest = json.loads(lock_path.read_text())
            except (json.JSONDecodeError, OSError) as exc:
                raise RuntimeError(
                    f"Image lock file is unreadable: {lock_path}"
                ) from exc
            if not isinstance(manifest, dict) or not isinstance(
                manifest.get("images"), dict
            ):
                raise RuntimeError(
                    f"Image lock file has invalid structure: {lock_path}"
                )

        images = manifest["images"]
        existing = images.get(stable_key)
        if is_built_image and isinstance(existing, dict):
            existing_digest = existing.get("content_digest")
            if not existing_digest:
                # Migrate schema-v1 locks written before locally built images
                # used semantic identities. Docker accepts an image ID here.
                previous_image = await self._inspect_docker_image(existing["id"])
                existing_digest = self._built_image_content_digest(previous_image)
            if existing_digest != record["content_digest"]:
                raise RuntimeError(
                    f"Docker image content drift detected for {stable_key!r}: "
                    f"expected {existing_digest!r}, found "
                    f"{record['content_digest']!r}. Refusing to mix different "
                    "task images in the benchmark matrix."
                )
        elif isinstance(existing, dict) and existing.get("id") != record["id"]:
            raise RuntimeError(
                f"Docker image drift detected for {stable_key!r}: expected "
                f"{existing.get('id')!r}, found {record['id']!r}. Refusing to mix "
                "different task images in the benchmark matrix."
            )

        images[stable_key] = record
        temporary_path = lock_path.with_name(
            f".{lock_path.name}.{os.getpid()}.{id(self)}.tmp"
        )
        temporary_path.write_text(json.dumps(manifest, indent=2, sort_keys=True) + "\n")
        os.replace(temporary_path, lock_path)

        trial_record_path = self.trial_paths.trial_dir / "environment_image.json"
        trial_manifest: dict = {"schema_version": 1, "images": {}}
        if trial_record_path.exists():
            try:
                existing_trial_record = json.loads(trial_record_path.read_text())
                if isinstance(existing_trial_record.get("images"), dict):
                    trial_manifest = existing_trial_record
                elif existing_trial_record.get("id") and existing_trial_record.get(
                    "image"
                ):
                    legacy_key = existing_trial_record.get(
                        "lock_key", existing_trial_record["image"]
                    )
                    trial_manifest["images"][legacy_key] = existing_trial_record
            except (AttributeError, json.JSONDecodeError, OSError):
                pass
        trial_manifest["images"][stable_key] = record
        trial_record_path.write_text(
            json.dumps(trial_manifest, indent=2, sort_keys=True) + "\n"
        )

    async def start(self, force_build: bool):
        self._use_prebuilt = not force_build and self.task_env_config.docker_image

        # Volume declarations always come from the runtime override now —
        # the static base compose declares none. Write before any compose
        # command runs.
        self._mounts_compose_path = self._write_mounts_compose_file()
        self._model_egress_compose_path = self._write_model_egress_compose_file()

        if self._model_egress_mode == "enforce":
            merged = await self._run_docker_compose_command(
                ["config", "--format", "json"]
            )
            validate_topology(json.loads(merged.stdout or "{}"))

        # Fail fast if the daemon mode disagrees with the task's declared OS.
        self._validate_daemon_mode()

        if not self._use_prebuilt:
            # Serialize image builds: if multiple environments with the same image name
            # start concurrently, only one builds while others wait for the cached image.
            lock = self._image_build_locks.setdefault(
                self.environment_name, asyncio.Lock()
            )
            async with lock:
                await self._run_docker_compose_command(["build"])

        # Validate image OS after build/pull but before container start.
        image_to_check = (
            self.task_env_config.docker_image
            if self._use_prebuilt
            else self._main_image_name
        )
        self._task_image_to_cleanup = image_to_check
        if image_to_check:
            await self._validate_image_os(image_to_check)

        # Remove any stale containers from previous runs with the same session ID.
        try:
            await self._run_docker_compose_command(["down", "--remove-orphans"])
        except RuntimeError:
            pass

        await self._run_docker_compose_command(["up", "--detach", "--wait"])

        # Compose may pull a prebuilt image during `up`, so lock the resolved
        # image identity only after the container has started successfully.
        if image_to_check:
            lock_key = image_to_check
            if not self._use_prebuilt:
                lock_key = (
                    f"built:{self.environment_name}:"
                    f"{self.environment_dir.resolve().absolute()}"
                )
            await self._record_or_validate_image_lock(image_to_check, lock_key=lock_key)

        # Auto-create + chmod each writable mount target inside the container.  Bind
        # mounts auto-create the target as part of the mount, so mkdir is
        # generally a no-op, but chmod makes the dir writable for non-root
        # agent/verifier users.  Skipped for Windows containers which use
        # ACLs rather than POSIX permissions.
        if not self._is_windows_container:
            await self.ensure_dirs(self._mount_targets(writable_only=True))

        if self._model_egress_mode == "enforce":
            if self._model_egress_upstream_proxy is None:
                raise RuntimeError("missing model proxy upstream")
            await check_network(self, self._model_egress_upstream_proxy)

    async def prepare_logs_for_host(self) -> None:
        """Chown the bind-mounted logs directory to the host user.

        On Linux, files created inside the container are owned by the agent
        UID.  The host process (which may run as a different UID) cannot read
        them until ownership is corrected.  This is a no-op on macOS/Windows
        where Docker Desktop's VM layer handles ownership transparently.
        """
        try:
            for target in self._mount_targets(writable_only=True):
                await self._chown_to_host_user(target, recursive=True)
        except Exception as e:
            self.logger.warning(f"Failed to chown logs directory: {e}")

    async def stop(self, delete: bool):
        try:
            # Best-effort: fix ownership of bind-mounted directories so the host
            # user can read/write/delete them after the container is gone.
            await self.prepare_logs_for_host()

            if self._keep_containers and delete:
                self.logger.warning(
                    "Both `keep_containers` and `--delete` option are set. "
                    "keep_containers takes precedence."
                )
            if self._keep_containers:
                try:
                    await self._run_docker_compose_command(["stop"])
                except Exception as e:
                    self.logger.warning(f"Docker compose stop failed: {e}")
            elif delete:
                try:
                    if self._preserve_images_after_trial:
                        # Offline graders still need the exact original image.
                        # Remove trial containers/volumes, but defer image cleanup.
                        await self._run_docker_compose_command(
                            ["down", "--volumes", "--remove-orphans"]
                        )
                    elif self._remove_task_image_after_trial:
                        # Keep auxiliary images (notably the model-egress proxy),
                        # then remove only the main task/verifier image by its exact
                        # reference. Trial logs and artifacts are host-side bind
                        # mounts and have already been collected before stop().
                        await self._run_docker_compose_command(
                            ["down", "--volumes", "--remove-orphans"]
                        )
                        await self._remove_cached_task_image()
                    else:
                        await self._run_docker_compose_command(
                            [
                                "down",
                                "--rmi",
                                "all",
                                "--volumes",
                                "--remove-orphans",
                            ]
                        )
                except Exception as e:
                    self.logger.warning(f"Docker compose down failed: {e}")
            else:
                try:
                    await self._run_docker_compose_command(["down"])
                except Exception as e:
                    self.logger.warning(f"Docker compose down failed: {e}")
        finally:
            self._cleanup_mounts_compose_file()
            self._cleanup_model_egress_compose_file()

    async def _remove_cached_task_image(self) -> None:
        """Remove one trial's main image and persist a cleanup audit record."""
        image_name = self._task_image_to_cleanup
        if not image_name:
            return

        process = await asyncio.create_subprocess_exec(
            *self._docker_command_prefix,
            "image",
            "rm",
            image_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, stderr = await process.communicate()
        detail = (stdout or stderr).decode("utf-8", errors="replace").strip()
        record = {
            "session_id": self.session_id,
            "environment_name": self.environment_name,
            "image": image_name,
            "status": "removed" if process.returncode == 0 else "failed",
            "detail": detail,
        }

        audit_path = self.trial_paths.trial_dir / "docker_cleanup.json"
        audit: dict = {"schema_version": 1, "events": []}
        if audit_path.exists():
            try:
                loaded = json.loads(audit_path.read_text())
                if isinstance(loaded, dict) and isinstance(loaded.get("events"), list):
                    audit = loaded
            except (json.JSONDecodeError, OSError):
                pass
        audit["events"].append(record)
        temporary_path = audit_path.with_name(
            f".{audit_path.name}.{os.getpid()}.{id(self)}.tmp"
        )
        temporary_path.write_text(json.dumps(audit, indent=2, sort_keys=True) + "\n")
        os.replace(temporary_path, audit_path)

        if process.returncode != 0:
            self.logger.warning(
                "Failed to remove cached task image %r after trial: %s",
                image_name,
                detail or f"exit code {process.returncode}",
            )

    async def upload_file(self, source_path: Path | str, target_path: str):
        await self._platform.upload_file(source_path, target_path)

    async def upload_dir(self, source_dir: Path | str, target_dir: str):
        await self._platform.upload_dir(source_dir, target_dir)

    async def _chown_to_host_user(self, path: str, recursive: bool = False) -> None:
        """Best-effort chown of a container path to the host user's UID:GID.

        No-op on Windows (where os.getuid/os.getgid are unavailable).
        """
        if not hasattr(os, "getuid"):
            return
        flag = "-R " if recursive else ""
        await self.exec(
            f"chown {flag}{os.getuid()}:{os.getgid()} {shlex.quote(path)}", user="root"
        )

    async def download_file(self, source_path: str, target_path: Path | str):
        await self._platform.download_file(source_path, target_path)

    async def download_dir(self, source_dir: str, target_dir: Path | str):
        await self._platform.download_dir(source_dir, target_dir)

    async def exec(
        self,
        command: str,
        cwd: str | None = None,
        env: dict[str, str] | None = None,
        timeout_sec: int | None = None,
        user: str | int | None = None,
    ) -> ExecResult:
        user = self._resolve_user(user)
        env = self._merge_env(env)

        exec_command = ["exec"]

        effective_cwd = cwd or self.task_env_config.workdir
        if effective_cwd:
            exec_command.extend(["-w", effective_cwd])

        if env:
            for key, value in env.items():
                exec_command.extend(["-e", f"{key}={value}"])

        if user is not None:
            exec_command.extend(["-u", str(user)])

        exec_command.append("main")
        exec_command.extend(self._platform.exec_shell_args(command))

        return await self._run_docker_compose_command(
            exec_command, check=False, timeout_sec=timeout_sec
        )

    async def attach(self) -> None:
        if self._is_windows_container:
            raise NotImplementedError(
                "Interactive attach is not yet supported for Windows containers."
            )

        variables = " ".join(
            f"export {k}={shlex.quote(str(v))}"
            for k, v in self._compose_env_vars(include_os_env=False).items()
        )

        # Build the -f flags for docker compose
        compose_file_args = []
        for path in self._docker_compose_paths:
            compose_file_args.extend(
                ["-f", shlex.quote(str(path.resolve().absolute()))]
            )

        project_name = _sanitize_docker_compose_project_name(self.session_id)
        compose_base = [
            *self._docker_command_prefix,
            "compose",
            "--project-name",
            project_name,
        ] + compose_file_args
        cleanup_mounts_compose = (
            f"; rm -rf {shlex.quote(self._mounts_compose_temp_dir.name)}"
            if self._mounts_compose_temp_dir
            else ""
        )

        os.execvp(
            "bash",
            [
                "bash",
                "-c",
                f"{variables}; "
                + " ".join(compose_base + ["exec", "-it", "main", "bash"])
                + "; "
                + " ".join(compose_base + ["down"])
                + cleanup_mounts_compose,
            ],
        )
