"""Fail-closed Codex CLI agent for ALE full-OS QEMU guests."""

from __future__ import annotations

import asyncio
import base64
import json
import logging
import math
import re
import shlex
import tempfile
import time
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path, PurePosixPath, PureWindowsPath
from typing import Any

import tomllib
from harbor.agents.base import BaseAgent
from harbor.environments.base import BaseEnvironment, ExecResult
from harbor.models.agent.context import AgentContext
from harbor.models.task.config import MCPServerConfig, TaskOS
from harbor.trial.time_budget import (
    TOOL_RELATIVE_PATH,
    AgentTimeBudget,
    append_time_budget_contract,
    render_time_budget_tool,
    serialize_time_budget_state,
)

EXPECTED_CODEX_VERSION = "0.153.4"
EXPECTED_MODEL = "gpt-5.6-sol"
EXPECTED_REASONING_EFFORT = "medium"
RAW_LOG_FILENAME = "rawcodex.txt"
STDERR_LOG_FILENAME = "codex-stderr.txt"
_TIME_BUDGET_MARKER = "TIME BUDGET:"
_ENV_NAME = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
_AUTH_ENV_NAMES = frozenset(
    {
        "OPENAI_API_KEY",
        "CODEX_API_KEY",
        "OPENROUTER_API_KEY",
        "CODEX_AUTH_JSON",
        "CODEX_AUTH_JSON_PATH",
    }
)


@dataclass(frozen=True)
class _RemotePaths:
    workspace: str
    state_dir: str
    codex_home: str
    prompt: str
    raw_log: str
    stderr_log: str
    pid_file: str
    time_budget_tool: str
    time_budget_state: str


@dataclass(frozen=True)
class _EventSummary:
    thread_id: str
    terminal_event: str
    turn_started_count: int
    usage: dict[str, int]


def _ps_literal(value: str) -> str:
    return "'" + value.replace("'", "''") + "'"


def _powershell_command(powershell_path: str, script: str) -> str:
    encoded = base64.b64encode(script.encode("utf-16-le")).decode("ascii")
    return (
        f"{powershell_path} -NoLogo -NoProfile -NonInteractive "
        f"-ExecutionPolicy Bypass -EncodedCommand {encoded}"
    )


def _parse_codex_version(stdout: str | None) -> str:
    lines = [line.strip().lstrip("\ufeff") for line in (stdout or "").splitlines()]
    nonempty = [line for line in lines if line]
    if len(nonempty) != 1:
        raise RuntimeError("Codex version probe did not return exactly one line")
    match = re.fullmatch(r"codex-cli\s+([^\s]+)", nonempty[0])
    if match is None:
        raise RuntimeError("Codex version probe returned an unsupported format")
    return match.group(1)


def _parse_events(path: Path) -> _EventSummary:
    raw = path.read_text(encoding="utf-8", errors="strict")
    thread_ids: list[str] = []
    turn_started_count = 0
    terminal_events: list[dict[str, Any]] = []

    for line_number, line in enumerate(raw.splitlines(), start=1):
        stripped = line.strip().lstrip("\ufeff")
        if not stripped:
            continue
        try:
            event = json.loads(stripped)
        except json.JSONDecodeError as exc:
            raise RuntimeError(
                f"Codex JSONL contains invalid JSON at line {line_number}"
            ) from exc
        if not isinstance(event, dict) or not isinstance(event.get("type"), str):
            raise TypeError(
                f"Codex JSONL contains an invalid event at line {line_number}"
            )
        event_type = event["type"]
        if event_type == "thread.started":
            thread_id = event.get("thread_id")
            if not isinstance(thread_id, str) or not thread_id:
                raise RuntimeError("Codex thread.started event has no thread_id")
            thread_ids.append(thread_id)
        elif event_type == "turn.started":
            turn_started_count += 1
        elif event_type in {"turn.completed", "turn.failed", "error"}:
            terminal_events.append(event)

    if len(thread_ids) != 1:
        raise RuntimeError("Codex JSONL must contain exactly one thread.started event")
    if turn_started_count < 1:
        raise RuntimeError("Codex JSONL contains no turn.started event")
    if len(terminal_events) != 1:
        raise RuntimeError("Codex JSONL must contain exactly one terminal event")

    terminal = terminal_events[0]
    terminal_type = terminal["type"]
    if terminal_type != "turn.completed":
        raise RuntimeError(f"Codex reported terminal event {terminal_type}")

    raw_usage = terminal.get("usage")
    usage: dict[str, int] = {}
    if raw_usage is not None:
        if not isinstance(raw_usage, dict):
            raise RuntimeError("Codex turn.completed usage is not an object")
        for key in (
            "input_tokens",
            "cached_input_tokens",
            "output_tokens",
            "reasoning_output_tokens",
        ):
            value = raw_usage.get(key, 0)
            if not isinstance(value, int) or isinstance(value, bool) or value < 0:
                raise RuntimeError(f"Codex usage field {key} is invalid")
            usage[key] = value

    return _EventSummary(
        thread_id=thread_ids[0],
        terminal_event=terminal_type,
        turn_started_count=turn_started_count,
        usage=usage,
    )


class AleVmCodex(BaseAgent):
    """Run one non-continuation Codex turn inside an ALE QEMU guest.

    The operator must provide a guest Codex binary path and exactly one explicit
    auth.json source. The class never downloads, installs, or discovers host auth.
    """

    SUPPORTS_WINDOWS = True
    SUPPORTS_ATIF = False

    @staticmethod
    def name() -> str:
        return "ale-vm-codex"

    def __init__(
        self,
        logs_dir: Path,
        model_name: str | None = "openai/gpt-5.6-sol",
        *,
        codex_binary_path: str,
        agent_timeout_sec: float,
        auth_file_path: str | Path | None = None,
        guest_auth_file_path: str | None = None,
        codex_binary_source_path: str | Path | None = None,
        managed_time_budget_sec: float | None = 600.0,
        cli_version: str = EXPECTED_CODEX_VERSION,
        reasoning_effort: str = EXPECTED_REASONING_EFFORT,
        powershell_path: str | None = None,
        python_binary_path: str | None = None,
        windows_taskkill_path: str | None = None,
        mcp_config_path: str | Path | None = None,
        requires_cua: bool = False,
        cua_mcp_server_name: str | None = None,
        scoped_env: dict[str, str] | None = None,
        extra_env: dict[str, str] | None = None,
        mcp_servers: list[MCPServerConfig] | None = None,
        skills_dir: str | None = None,
        logger: logging.Logger | None = None,
        cleanup_grace_sec: float = 5.0,
        **kwargs: Any,
    ) -> None:
        normalized_model = (model_name or "").split("/")[-1]
        if normalized_model != EXPECTED_MODEL:
            raise ValueError(f"AleVmCodex requires model {EXPECTED_MODEL}")
        if cli_version != EXPECTED_CODEX_VERSION:
            raise ValueError(f"AleVmCodex requires Codex CLI {EXPECTED_CODEX_VERSION}")
        if reasoning_effort != EXPECTED_REASONING_EFFORT:
            raise ValueError(
                f"AleVmCodex requires reasoning_effort={EXPECTED_REASONING_EFFORT}"
            )
        if not codex_binary_path.strip():
            raise ValueError("codex_binary_path must be an explicit guest path")
        if (auth_file_path is None) == (guest_auth_file_path is None):
            raise ValueError(
                "Provide exactly one of auth_file_path or guest_auth_file_path"
            )
        if managed_time_budget_sec is not None and managed_time_budget_sec <= 0:
            raise ValueError("managed_time_budget_sec must be positive or None")
        if not math.isfinite(agent_timeout_sec) or agent_timeout_sec <= 0:
            raise ValueError("agent_timeout_sec must be a positive finite number")
        if cleanup_grace_sec <= 0:
            raise ValueError("cleanup_grace_sec must be positive")
        if extra_env:
            raise ValueError(
                "AgentConfig.env is not accepted; use explicit scoped_env kwargs"
            )
        if mcp_servers:
            raise ValueError(
                "Harbor task MCP declarations are not implicitly installed; provide "
                "an explicit mcp_config_path"
            )
        if skills_dir is not None:
            raise ValueError("AleVmCodex does not claim implicit skill parity")
        if kwargs:
            raise TypeError(f"Unsupported AleVmCodex kwargs: {sorted(kwargs)}")

        explicit_env = dict(scoped_env or {})
        for key, value in explicit_env.items():
            if not _ENV_NAME.fullmatch(key):
                raise ValueError(f"Invalid scoped_env name: {key!r}")
            if key.upper() in _AUTH_ENV_NAMES:
                raise ValueError(
                    "Authentication must be supplied by explicit file path"
                )
            if not isinstance(value, str):
                raise TypeError(f"scoped_env value for {key!r} must be a string")

        if requires_cua and (mcp_config_path is None or not cua_mcp_server_name):
            raise ValueError(
                "GUI tasks require mcp_config_path and cua_mcp_server_name"
            )
        if cua_mcp_server_name and mcp_config_path is None:
            raise ValueError("cua_mcp_server_name requires mcp_config_path")

        super().__init__(
            logs_dir=logs_dir,
            model_name=model_name,
            logger=logger,
            mcp_servers=[],
            skills_dir=None,
            **kwargs,
        )
        self._codex_binary_path = codex_binary_path
        self._agent_timeout_sec = agent_timeout_sec
        self._auth_file_path = (
            Path(auth_file_path).expanduser() if auth_file_path is not None else None
        )
        self._guest_auth_file_path = guest_auth_file_path
        self._codex_binary_source_path = (
            Path(codex_binary_source_path).expanduser()
            if codex_binary_source_path is not None
            else None
        )
        self._managed_time_budget_sec = managed_time_budget_sec
        self._cli_version = cli_version
        self._reasoning_effort = reasoning_effort
        self._powershell_path = powershell_path
        self._python_binary_path = python_binary_path
        self._windows_taskkill_path = windows_taskkill_path
        self._mcp_config_path = (
            Path(mcp_config_path).expanduser() if mcp_config_path is not None else None
        )
        self._requires_cua = requires_cua
        self._cua_mcp_server_name = cua_mcp_server_name
        self._scoped_env = explicit_env
        self._cleanup_grace_sec = cleanup_grace_sec
        self._remote: _RemotePaths | None = None
        self._setup_environment: BaseEnvironment | None = None

    def version(self) -> str:
        return self._cli_version

    def set_continuation_mode(self, same_conversation: bool) -> None:
        if same_conversation:
            raise RuntimeError("AleVmCodex supports non-continuation trials only")

    async def setup(self, environment: BaseEnvironment) -> None:
        self._validate_environment_contract(environment)
        self._validate_local_inputs()
        workspace = await self._resolve_workspace(environment)
        self._remote = self._make_remote_paths(environment.os, workspace)
        self._setup_environment = environment

        try:
            await self._create_remote_directories(environment)
            if self._codex_binary_source_path is not None:
                await environment.upload_file(
                    self._codex_binary_source_path, self._codex_binary_path
                )
                if environment.os == TaskOS.LINUX:
                    result = await environment.exec(
                        f"chmod 755 {shlex.quote(self._codex_binary_path)}",
                        timeout_sec=30,
                    )
                    self._require_success(result, "making the Codex binary executable")

            await self._stage_private_configuration(environment)
            if environment.os == TaskOS.WINDOWS:
                await self._install_windows_time_budget_tool(environment)
            await self._verify_guest_runtime(environment)
        except BaseException:
            await self._best_effort_private_cleanup(environment)
            self._remote = None
            self._setup_environment = None
            raise

    async def run(
        self,
        instruction: str,
        environment: BaseEnvironment,
        context: AgentContext,
    ) -> None:
        if self._remote is None or self._setup_environment is not environment:
            raise RuntimeError("AleVmCodex.setup must run on this environment first")
        if (
            self._managed_time_budget_sec is not None
            and _TIME_BUDGET_MARKER in instruction
        ):
            await self._private_cleanup(environment)
            raise ValueError(
                "managed_time_budget_sec cannot be combined with an already injected "
                "TIME BUDGET contract"
            )

        remote = self._remote
        provided_time_contract = _TIME_BUDGET_MARKER in instruction
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        raw_log = self.logs_dir / RAW_LOG_FILENAME
        stderr_log = self.logs_dir / STDERR_LOG_FILENAME
        raw_log.write_text("", encoding="utf-8")
        stderr_log.write_text("", encoding="utf-8")

        budget: AgentTimeBudget | None = None
        started_monotonic = time.monotonic()
        effective_instruction = instruction
        if self._managed_time_budget_sec is not None:
            started_unix = time.time()
            budget = AgentTimeBudget.start(
                self._managed_time_budget_sec, now_unix_s=started_unix
            )
            effective_instruction = append_time_budget_contract(
                instruction,
                budget,
                continue_until_timeout=False,
                phase_started_unix_s=started_unix,
                remaining_sec=budget.duration_s,
            )

        result: ExecResult | None = None
        execution_error: BaseException | None = None
        log_error: BaseException | None = None
        cleanup_error: BaseException | None = None
        try:
            if budget is not None:
                await self._upload_budget_state(
                    environment,
                    budget.state(
                        active_elapsed_sec=0.0,
                        segment_started_unix_s=budget.started_unix_s,
                    ),
                )
            await self._upload_text(environment, remote.prompt, effective_instruction)
            elapsed_before_launch = max(0.0, time.monotonic() - started_monotonic)
            remaining = (
                None
                if budget is None
                else max(0.001, budget.duration_s - elapsed_before_launch)
            )
            result = await environment.exec(
                self._build_run_command(environment.os, remaining),
                cwd=remote.workspace,
                env=None,
                timeout_sec=math.ceil(
                    max(
                        self._agent_timeout_sec,
                        remaining if remaining is not None else 0.0,
                    )
                    + self._cleanup_grace_sec
                    + 5.0
                ),
            )
        except (Exception, asyncio.CancelledError) as exc:  # noqa: BLE001
            execution_error = exc
            await self._best_effort_process_tree_cleanup(environment)
        finally:
            try:
                await self._download_logs(environment, raw_log, stderr_log)
            except (Exception, asyncio.CancelledError) as exc:  # noqa: BLE001
                log_error = exc

            elapsed = max(0.0, time.monotonic() - started_monotonic)
            if budget is not None:
                try:
                    await self._upload_budget_state(
                        environment,
                        budget.state(
                            active_elapsed_sec=min(elapsed, budget.duration_s),
                            segment_started_unix_s=None,
                        ),
                    )
                except (Exception, asyncio.CancelledError) as exc:  # noqa: BLE001
                    if log_error is None:
                        log_error = exc
            try:
                await self._private_cleanup(environment)
            except (Exception, asyncio.CancelledError) as exc:  # noqa: BLE001
                cleanup_error = exc

        elapsed = max(0.0, time.monotonic() - started_monotonic)
        self._populate_common_metadata(
            context,
            environment,
            budget=budget,
            elapsed_sec=elapsed,
            status="failed",
            provided_time_contract=provided_time_contract,
        )

        if execution_error is not None:
            raise execution_error
        if log_error is not None:
            raise RuntimeError(
                "Failed to download or finalize Codex logs"
            ) from log_error
        if cleanup_error is not None:
            raise RuntimeError(
                "Failed to remove temporary Codex private state"
            ) from cleanup_error
        if result is None:
            raise RuntimeError("Codex execution returned no result")
        if result.return_code == 124:
            if context.metadata is not None:
                context.metadata["termination_reason"] = "active_budget_exhausted"
            raise TimeoutError("Codex exhausted the managed active-time budget")
        if result.return_code != 0:
            raise RuntimeError(
                f"Codex process failed with exit code {result.return_code}"
            )

        summary = _parse_events(raw_log)
        context.n_input_tokens = summary.usage.get("input_tokens")
        context.n_cache_tokens = summary.usage.get("cached_input_tokens")
        context.n_output_tokens = summary.usage.get("output_tokens")
        assert context.metadata is not None
        vm_metadata = context.metadata["ale_vm_codex"]
        vm_metadata.update(
            {
                "status": "completed",
                "thread_id": summary.thread_id,
                "turn_started_count": summary.turn_started_count,
                "terminal_event": summary.terminal_event,
            }
        )
        context.metadata["termination_reason"] = "confirmed_task_complete"

    def _validate_environment_contract(self, environment: BaseEnvironment) -> None:
        if not hasattr(environment, "ale_sandbox") or not hasattr(
            environment, "ale_session"
        ):
            raise TypeError(
                "AleVmCodex requires AleQemuEnvironment with ale_sandbox and "
                "ale_session"
            )
        if environment.os not in {TaskOS.WINDOWS, TaskOS.LINUX}:
            raise ValueError(f"Unsupported guest OS: {environment.os}")
        if environment.os == TaskOS.WINDOWS:
            for name, value in (
                ("powershell_path", self._powershell_path),
                ("python_binary_path", self._python_binary_path),
                ("windows_taskkill_path", self._windows_taskkill_path),
            ):
                if not value:
                    raise ValueError(f"Windows guests require explicit {name}")
            lowered_paths = " ".join(
                [
                    self._codex_binary_path,
                    self._powershell_path or "",
                    self._python_binary_path or "",
                ]
            ).lower()
            if "wsl.exe" in lowered_paths or "\\\\wsl$" in lowered_paths:
                raise ValueError(
                    "Windows guests must use native Windows binaries, not WSL"
                )
            if self._managed_time_budget_sec is None:
                raise ValueError(
                    "Windows guests require managed_time_budget_sec because Harbor's "
                    "time_budget_aware backend is Linux-only"
                )
        elif self._managed_time_budget_sec is not None:
            raise ValueError(
                "Linux guests must use Harbor time_budget_aware and set "
                "managed_time_budget_sec=None"
            )

    def _validate_local_inputs(self) -> None:
        if self._auth_file_path is not None and not self._auth_file_path.is_file():
            raise FileNotFoundError("Explicit auth_file_path is not a regular file")
        if (
            self._codex_binary_source_path is not None
            and not self._codex_binary_source_path.is_file()
        ):
            raise FileNotFoundError(
                "Explicit codex_binary_source_path is not a regular file"
            )
        if self._mcp_config_path is None:
            return
        if not self._mcp_config_path.is_file():
            raise FileNotFoundError("Explicit mcp_config_path is not a regular file")
        try:
            config = tomllib.loads(self._mcp_config_path.read_text(encoding="utf-8"))
        except (OSError, UnicodeError, tomllib.TOMLDecodeError) as exc:
            raise ValueError("mcp_config_path is not valid UTF-8 TOML") from exc
        if self._cua_mcp_server_name:
            servers = config.get("mcp_servers")
            if (
                not isinstance(servers, dict)
                or self._cua_mcp_server_name not in servers
            ):
                raise ValueError(
                    "The declared CUA MCP server is absent from mcp_config_path"
                )

    async def _resolve_workspace(self, environment: BaseEnvironment) -> str:
        manifest = getattr(environment, "manifest", None)
        if not isinstance(manifest, Mapping):
            raise TypeError("AleQemuEnvironment must expose its task manifest")
        workspace = manifest.get("task_root")
        if not isinstance(workspace, str) or not workspace:
            raise ValueError("AleQemuEnvironment manifest has no task_root")
        if not await environment.is_dir(workspace):
            raise RuntimeError("The manifest task_root is not a guest directory")
        return workspace

    @staticmethod
    def _make_remote_paths(os_name: TaskOS, workspace: str) -> _RemotePaths:
        path_type = PureWindowsPath if os_name == TaskOS.WINDOWS else PurePosixPath
        root = path_type(workspace) / ".ale"
        run_dir = root / "vm-codex"
        return _RemotePaths(
            workspace=workspace,
            state_dir=str(root),
            codex_home=str(root / "codex-home"),
            prompt=str(run_dir / "prompt.txt"),
            raw_log=str(run_dir / RAW_LOG_FILENAME),
            stderr_log=str(run_dir / STDERR_LOG_FILENAME),
            pid_file=str(run_dir / "codex.pid"),
            time_budget_tool=str(root / TOOL_RELATIVE_PATH.name),
            time_budget_state=str(root / "time_budget_state.json"),
        )

    async def _create_remote_directories(self, environment: BaseEnvironment) -> None:
        assert self._remote is not None
        remote = self._remote
        if environment.os == TaskOS.WINDOWS:
            assert self._powershell_path is not None
            run_dir = str(PureWindowsPath(remote.prompt).parent)
            dirs = [
                remote.state_dir,
                run_dir,
                remote.codex_home,
                str(PureWindowsPath(self._codex_binary_path).parent),
            ]
            body = (
                f"foreach ($path in @({_ps_literal(run_dir)}, "
                f"{_ps_literal(remote.codex_home)})) {{\n"
                "  if (Test-Path -LiteralPath $path) { "
                "Remove-Item -LiteralPath $path -Recurse -Force }\n"
                "}\n"
            ) + "\n".join(
                f"New-Item -ItemType Directory -Force -Path {_ps_literal(path)} "
                "| Out-Null"
                for path in dirs
            )
            command = _powershell_command(self._powershell_path, body)
        else:
            run_dir = str(PurePosixPath(remote.prompt).parent)
            dirs = [
                remote.state_dir,
                run_dir,
                remote.codex_home,
                str(PurePosixPath(self._codex_binary_path).parent),
            ]
            command = (
                "rm -rf -- "
                f"{shlex.quote(run_dir)} {shlex.quote(remote.codex_home)} && "
                "mkdir -p " + " ".join(shlex.quote(path) for path in dirs)
            )
        result = await environment.exec(command, timeout_sec=30)
        self._require_success(result, "creating guest agent directories")

    async def _stage_private_configuration(self, environment: BaseEnvironment) -> None:
        assert self._remote is not None
        auth_target = self._join_guest_path(
            environment.os, self._remote.codex_home, "auth.json"
        )
        if self._auth_file_path is not None:
            await environment.upload_file(self._auth_file_path, auth_target)
        else:
            assert self._guest_auth_file_path is not None
            await self._copy_guest_file(
                environment, self._guest_auth_file_path, auth_target
            )

        if self._mcp_config_path is not None:
            config_target = self._join_guest_path(
                environment.os, self._remote.codex_home, "config.toml"
            )
            await environment.upload_file(self._mcp_config_path, config_target)

        if environment.os == TaskOS.LINUX:
            result = await environment.exec(
                "chmod 700 "
                f"{shlex.quote(self._remote.codex_home)} && chmod 600 "
                f"{shlex.quote(auth_target)}",
                timeout_sec=30,
            )
            self._require_success(result, "restricting Codex private state")

    async def _copy_guest_file(
        self, environment: BaseEnvironment, source: str, target: str
    ) -> None:
        if environment.os == TaskOS.WINDOWS:
            assert self._powershell_path is not None
            command = _powershell_command(
                self._powershell_path,
                "$ErrorActionPreference = 'Stop'\n"
                f"Copy-Item -Force -LiteralPath {_ps_literal(source)} "
                f"-Destination {_ps_literal(target)}",
            )
        else:
            command = f"cp {shlex.quote(source)} {shlex.quote(target)}"
        result = await environment.exec(command, timeout_sec=30)
        self._require_success(result, "staging explicit guest credentials")

    async def _install_windows_time_budget_tool(
        self, environment: BaseEnvironment
    ) -> None:
        assert self._remote is not None
        await self._upload_text(
            environment,
            self._remote.time_budget_tool,
            render_time_budget_tool(),
        )

    async def _verify_guest_runtime(self, environment: BaseEnvironment) -> None:
        if environment.os == TaskOS.WINDOWS:
            assert self._powershell_path is not None
            assert self._python_binary_path is not None
            assert self._windows_taskkill_path is not None
            script = (
                "$ErrorActionPreference = 'Stop'\n"
                f"$codex = {_ps_literal(self._codex_binary_path)}\n"
                f"$python = {_ps_literal(self._python_binary_path)}\n"
                f"$taskkill = {_ps_literal(self._windows_taskkill_path)}\n"
                "foreach ($path in @($codex, $python, $taskkill)) {\n"
                "  if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { exit 41 }\n"
                "}\n"
                "$version = & $codex --version 2>$null\n"
                "if ($LASTEXITCODE -ne 0) { exit 42 }\n"
                "& $python --version *> $null\n"
                "if ($LASTEXITCODE -ne 0) { exit 43 }\n"
                "[Console]::Out.Write(($version | Out-String).Trim())"
            )
            command = _powershell_command(self._powershell_path, script)
        else:
            command = (
                "set -eu; "
                f"test -f {shlex.quote(self._codex_binary_path)}; "
                "command -v setsid >/dev/null 2>&1; "
                f"{shlex.quote(self._codex_binary_path)} --version"
            )
        result = await environment.exec(command, timeout_sec=30)
        self._require_success(result, "checking required guest runtime")
        actual = _parse_codex_version(result.stdout)
        if actual != self._cli_version:
            raise RuntimeError(
                f"Guest Codex CLI version mismatch: required {self._cli_version}, "
                f"got {actual}"
            )

    async def _upload_text(
        self, environment: BaseEnvironment, target: str, content: str
    ) -> None:
        with tempfile.TemporaryDirectory(prefix="ale-vm-codex-") as temp_dir:
            local = Path(temp_dir) / "payload"
            local.write_text(content, encoding="utf-8", newline="")
            await environment.upload_file(local, target)

    async def _upload_budget_state(
        self, environment: BaseEnvironment, state: dict[str, int | float | None]
    ) -> None:
        assert self._remote is not None
        await self._upload_text(
            environment,
            self._remote.time_budget_state,
            serialize_time_budget_state(state),
        )

    def _build_run_command(
        self, os_name: TaskOS, remaining_budget_sec: float | None
    ) -> str:
        assert self._remote is not None
        if os_name == TaskOS.WINDOWS:
            assert remaining_budget_sec is not None
            return self._build_windows_run_command(remaining_budget_sec)
        return self._build_linux_run_command()

    def _build_windows_run_command(self, remaining_budget_sec: float) -> str:
        assert self._remote is not None
        assert self._powershell_path is not None
        assert self._windows_taskkill_path is not None
        remote = self._remote
        arguments = [
            "exec",
            "--model",
            EXPECTED_MODEL,
            "--json",
            "--dangerously-bypass-approvals-and-sandbox",
            "--skip-git-repo-check",
            "-c",
            f"model_reasoning_effort={EXPECTED_REASONING_EFFORT}",
        ]
        args_expression = ", ".join(_ps_literal(arg) for arg in arguments)
        scoped = "\n".join(
            f"$env:{key} = {_ps_literal(value)}"
            for key, value in sorted(self._scoped_env.items())
        )
        timeout_ms = max(1, int(remaining_budget_sec * 1000))
        script = f"""$ErrorActionPreference = 'Stop'
$saved = @{{}}
foreach ($name in @('Path','PATH','SystemRoot','WINDIR','TEMP','TMP','USERPROFILE','COMSPEC','PATHEXT')) {{
  $value = [Environment]::GetEnvironmentVariable($name)
  if ($null -ne $value) {{ $saved[$name] = $value }}
}}
Get-ChildItem Env: | Remove-Item -ErrorAction SilentlyContinue
foreach ($entry in $saved.GetEnumerator()) {{ Set-Item -Path ('Env:' + $entry.Key) -Value $entry.Value }}
$env:CODEX_HOME = {_ps_literal(remote.codex_home)}
$env:NO_COLOR = '1'
{scoped}
$arguments = @({args_expression})
$process = Start-Process -FilePath {_ps_literal(self._codex_binary_path)} -ArgumentList $arguments -WorkingDirectory {_ps_literal(remote.workspace)} -RedirectStandardInput {_ps_literal(remote.prompt)} -RedirectStandardOutput {_ps_literal(remote.raw_log)} -RedirectStandardError {_ps_literal(remote.stderr_log)} -PassThru
[IO.File]::WriteAllText({_ps_literal(remote.pid_file)}, [string]$process.Id, [Text.Encoding]::ASCII)
if (-not $process.WaitForExit({timeout_ms})) {{
  & {_ps_literal(self._windows_taskkill_path)} /PID $process.Id /T /F *> $null
  $process.WaitForExit()
  exit 124
}}
$process.WaitForExit()
exit $process.ExitCode
"""
        return _powershell_command(self._powershell_path, script)

    def _build_linux_run_command(self) -> str:
        assert self._remote is not None
        remote = self._remote
        args = [
            self._codex_binary_path,
            "exec",
            "--model",
            EXPECTED_MODEL,
            "--json",
            "--dangerously-bypass-approvals-and-sandbox",
            "--skip-git-repo-check",
            "-c",
            f"model_reasoning_effort={EXPECTED_REASONING_EFFORT}",
        ]
        scoped = sorted(self._scoped_env.items())
        inherited = [
            'PATH="$PATH"',
            'HOME="$HOME"',
            'USER="${USER:-}"',
            'LOGNAME="${LOGNAME:-}"',
            'TMPDIR="${TMPDIR:-/tmp}"',
            'LANG="${LANG:-C.UTF-8}"',
        ]
        env_assignments = inherited + [
            f"CODEX_HOME={shlex.quote(remote.codex_home)}",
            "NO_COLOR=1",
            *(f"{key}={shlex.quote(value)}" for key, value in scoped),
        ]
        argv = " ".join(shlex.quote(arg) for arg in args)
        return (
            "set -u; "
            f"setsid env -i {' '.join(env_assignments)} {argv} "
            f"< {shlex.quote(remote.prompt)} > {shlex.quote(remote.raw_log)} "
            f"2> {shlex.quote(remote.stderr_log)} & "
            "pid=$!; "
            f"printf '%s' \"$pid\" > {shlex.quote(remote.pid_file)}; "
            'wait "$pid"'
        )

    async def _download_logs(
        self, environment: BaseEnvironment, raw_target: Path, stderr_target: Path
    ) -> None:
        assert self._remote is not None
        await environment.download_file(self._remote.raw_log, raw_target)
        await environment.download_file(self._remote.stderr_log, stderr_target)

    async def _best_effort_process_tree_cleanup(
        self, environment: BaseEnvironment
    ) -> None:
        try:
            await asyncio.shield(
                environment.exec(
                    self._process_tree_cleanup_command(environment.os), timeout_sec=30
                )
            )
        except (Exception, asyncio.CancelledError):  # noqa: BLE001
            self.logger.warning("Failed to clean the guest Codex process tree")

    def _process_tree_cleanup_command(self, os_name: TaskOS) -> str:
        assert self._remote is not None
        if os_name == TaskOS.WINDOWS:
            assert self._powershell_path is not None
            assert self._windows_taskkill_path is not None
            script = f"""$pidPath = {_ps_literal(self._remote.pid_file)}
if (Test-Path -LiteralPath $pidPath -PathType Leaf) {{
  $codexPid = [int](Get-Content -Raw -LiteralPath $pidPath)
  & {_ps_literal(self._windows_taskkill_path)} /PID $codexPid /T /F *> $null
}}
"""
            return _powershell_command(self._powershell_path, script)
        pid = shlex.quote(self._remote.pid_file)
        return (
            f"if test -s {pid}; then pid=$(cat {pid}); "
            'kill -TERM -- "-$pid" 2>/dev/null || true; '
            f"sleep {self._cleanup_grace_sec}; "
            'kill -KILL -- "-$pid" 2>/dev/null || true; fi'
        )

    async def _private_cleanup(self, environment: BaseEnvironment) -> None:
        assert self._remote is not None
        if environment.os == TaskOS.WINDOWS:
            assert self._powershell_path is not None
            command = _powershell_command(
                self._powershell_path,
                f"if (Test-Path -LiteralPath {_ps_literal(self._remote.codex_home)}) "
                "{ Remove-Item -LiteralPath "
                f"{_ps_literal(self._remote.codex_home)} -Recurse -Force }}",
            )
        else:
            command = f"rm -rf -- {shlex.quote(self._remote.codex_home)}"
        result = await asyncio.shield(environment.exec(command, timeout_sec=30))
        self._require_success(result, "removing Codex private state")

    async def _best_effort_private_cleanup(self, environment: BaseEnvironment) -> None:
        if self._remote is None:
            return
        try:
            await self._private_cleanup(environment)
        except (Exception, asyncio.CancelledError):  # noqa: BLE001
            self.logger.warning("Failed to clean temporary Codex private state")

    def _populate_common_metadata(
        self,
        context: AgentContext,
        environment: BaseEnvironment,
        *,
        budget: AgentTimeBudget | None,
        elapsed_sec: float,
        status: str,
        provided_time_contract: bool,
    ) -> None:
        assert self._remote is not None
        if context.metadata is None:
            context.metadata = {}
        execution_mode = (
            "native_windows_powershell"
            if environment.os == TaskOS.WINDOWS
            else "native_linux_shell"
        )
        context.metadata["ale_vm_codex"] = {
            "schema_version": "ale-vm-codex-context-v1",
            "status": status,
            "cli_version": self._cli_version,
            "model": EXPECTED_MODEL,
            "reasoning_effort": EXPECTED_REASONING_EFFORT,
            "agent_timeout_sec": self._agent_timeout_sec,
            "continuation": False,
            "supports_atif": False,
            "execution_transport": "harbor_base_environment",
            "execution_mode": execution_mode,
            "workspace": self._remote.workspace,
            "raw_log": RAW_LOG_FILENAME,
            "stderr_log": STDERR_LOG_FILENAME,
            "tool_configuration": {
                "mcp_configured": self._mcp_config_path is not None,
                "mcp_source": (
                    "operator_provided" if self._mcp_config_path is not None else None
                ),
                "cua_required": self._requires_cua,
                "cua_mcp_server_name": self._cua_mcp_server_name,
                "cua_runtime_verified": False,
                "apps_configured": False,
                "tool_parity_claimed": False,
            },
            "time_budget_backend": (
                "windows_agent_managed"
                if budget is not None
                else ("harbor_trial_managed" if provided_time_contract else "none")
            ),
        }
        if budget is not None:
            active_elapsed = min(elapsed_sec, budget.duration_s)
            context.metadata["time_budget"] = {
                "budget_s": budget.duration_s,
                "started_unix_s": budget.started_unix_s,
                "initial_deadline_unix_s": budget.initial_deadline_unix_s,
                "active_elapsed_sec": active_elapsed,
                "remaining_sec": max(0.0, budget.duration_s - active_elapsed),
                "tool": TOOL_RELATIVE_PATH.as_posix(),
                "backend": "ale_vm_codex_windows_agent_managed",
                "full_harbor_timing_parity": False,
            }

    @staticmethod
    def _join_guest_path(os_name: TaskOS, base: str, name: str) -> str:
        path_type = PureWindowsPath if os_name == TaskOS.WINDOWS else PurePosixPath
        return str(path_type(base) / name)

    @staticmethod
    def _require_success(result: ExecResult, operation: str) -> None:
        if result.return_code != 0:
            raise RuntimeError(
                f"Guest command failed while {operation} (exit {result.return_code})"
            )
