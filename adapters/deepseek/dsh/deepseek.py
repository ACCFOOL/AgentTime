"""Pinned SDK lifecycle, adapted to existing task-internal Docker networks.

Real access is provided only by DatasetRuntime and its registered model channel.
SDK 0.1.5rc1 resumes a live session, not a process that has died.
"""

import asyncio
import json
import os
import re
import shlex
import tempfile
from pathlib import Path
from typing import Any, Literal

from harbor.environments.base import BaseEnvironment
from harbor.environments.docker.docker import DockerEnvironment

from dsh.boundary import check_container
from dsh.contracts import (
    Capabilities,
    Emit,
    HarnessRuntime,
    NativeEvent,
    Submission,
)

RESOURCES = Path(__file__).parent / "resources"
REMOTE = "/opt/lhtb-dsh"
BINARY = "deepseek-harness-sdk-runtime-linux-x64"


def normalize_deepseek(record: dict[str, Any]) -> NativeEvent:
    """Native step IDs are NOT API response IDs or Codex Item IDs."""
    if record.get("kind") != "notification" or record.get("method") != "session.event":
        return NativeEvent(payload=record)
    payload = record.get("payload") or {}
    event = payload.get("event") or {}
    data = event.get("data") or {}
    session = payload.get("sessionId")
    loop = None
    if session and data.get("turn") is not None and data.get("step") is not None:
        loop = f"{session}:{data['turn']}:{data['step']}"
    kind = event.get("type", "native")
    boundaries: dict[str, Literal["start", "end"]] = {
        "step/start": "start",
        "step/end": "end",
    }
    boundary = boundaries.get(kind)
    # No step ID => no claimed boundary. Missing data stays explicitly null.
    return NativeEvent(
        payload=record,
        kind=kind,
        session_id=session,
        loop_id=loop,
        native_time_unix_ms=event.get("time"),
        loop_boundary=boundary if loop else None,
    )


class DeepSeekRuntime(HarnessRuntime):
    capabilities = Capabilities(
        continuation="live_process",
        native_loop_events=True,
        tool_quiescence="process_tree",
    )
    version = "deepseek-harness-sdk==0.1.5rc1"

    def __init__(
        self,
        *,
        model_name: str | None,
        logs_dir: Path,
        extra_env: dict[str, str],
        sdk_python: str,
        runtime_dir: str,
        validation_only: bool = False,
    ):
        if model_name not in ("deepseek-v4-pro", "deepseek-official/deepseek-v4-pro"):
            raise ValueError("This adapter is pinned to deepseek-v4-pro")
        if not validation_only:
            raise ValueError(
                "Production blocked: model-channel and real-task/snapshot acceptance pending"
            )
        if extra_env:
            raise ValueError(
                "Offline validation does not accept credentials or extra environment"
            )
        self.sdk_python = Path(sdk_python)
        self.runtime_dir = Path(runtime_dir)
        self.logs_dir = logs_dir
        self.environment: BaseEnvironment | None = None
        self._proc: asyncio.subprocess.Process | None = None
        self._private: tempfile.TemporaryDirectory | None = None
        self._frozen: list[dict[str, Any]] = []
        self._started = False
        self._closed = False

    async def prepare(self, environment: BaseEnvironment, session_id: str) -> None:
        if not isinstance(environment, DockerEnvironment):
            raise TypeError("DeepSeek v1 requires the existing Docker environment")
        if self.environment is not None:
            raise RuntimeError("Already prepared")
        for path in (
            self.sdk_python,
            self.runtime_dir / BINARY,
            self.runtime_dir / (BINARY + "-rg"),
        ):
            if not path.is_absolute() or not path.is_file():
                raise ValueError(f"Missing pinned SDK resource: {path}")
        result = await environment._run_docker_compose_command(["ps", "-q", "main"])
        self.container = (result.stdout or "").strip()
        if result.return_code or not re.fullmatch("[a-f0-9]{64}", self.container):
            raise RuntimeError("Cannot identify exact task container")
        # Host-side check, before writing anything into the task container.
        proc = await asyncio.create_subprocess_exec(
            "docker", "inspect", self.container, stdout=asyncio.subprocess.PIPE
        )
        stdout, _ = await proc.communicate()
        if proc.returncode:
            raise RuntimeError("Cannot inspect task container")
        info = json.loads(stdout)[0]
        check_container(info)
        result = await environment.exec("pwd", timeout_sec=10)
        self.cwd = (result.stdout or "").strip()
        if result.return_code or not self.cwd.startswith("/") or "\n" in self.cwd:
            raise RuntimeError("Cannot resolve task workdir")
        self.user = str(environment.default_user or "root")
        if not re.fullmatch(r"[a-zA-Z0-9_-]+(?::[a-zA-Z0-9_-]+)?", self.user):
            raise ValueError("Invalid container user")
        self.environment = environment
        self.session_id = session_id
        await environment.upload_dir(self.runtime_dir, REMOTE)
        await environment.upload_file(
            RESOURCES / "lhtb.patch.yml", REMOTE + "/lhtb.patch.yml"
        )
        await environment.upload_file(
            RESOURCES / "process_control.py", REMOTE + "/process_control.py"
        )
        result = await environment.exec(
            "mkdir -p /logs/agent/dsh-home && chown "
            + shlex.quote(self.user)
            + " /logs/agent/dsh-home && chmod 700 /logs/agent/dsh-home",
            user="root",
            timeout_sec=10,
        )
        if result.return_code:
            raise RuntimeError("Cannot prepare native session store")
        # Never execute host code from an Agent-writable logs mount.
        self._private = tempfile.TemporaryDirectory(prefix="harbor-dsh-")
        self.wrapper = Path(self._private.name) / "docker_dsh"
        import shutil

        shutil.copyfile(
            Path(__file__).with_name("boundary.py"),
            Path(self._private.name) / "boundary.py",
        )
        self.wrapper.write_text(
            "#!"
            + str(self.sdk_python)
            + "\n"
            + (RESOURCES / "docker_dsh.py").read_text()
        )
        self.wrapper.chmod(0o700)

    async def _control(self, action: str) -> None:
        if self.environment is None or self._proc is None:
            return
        command = "python3 " + REMOTE + "/process_control.py " + action
        if action in ("resume", "terminate"):
            command += " " + shlex.quote(json.dumps(self._frozen))
        # Docker root lacks CAP_SYS_PTRACE for another UID's /proc/<pid>/exe.
        # Inspect and signal the runtime as the same user that launched it.
        result = await self.environment.exec(command, user=self.user, timeout_sec=10)
        if result.return_code:
            detail = (result.stderr or result.stdout or "")[-2000:]
            raise RuntimeError(
                "DeepSeek process control failed; scoring is unsafe: " + detail
            )
        if action == "freeze":
            self._frozen = json.loads(result.stdout or "[]")
        else:
            self._frozen = []

    async def run_submission(
        self, prompt: str, *, resume: bool, emit: Emit
    ) -> Submission:
        if self.environment is None or self._closed or resume != self._started:
            raise RuntimeError(
                "Invalid/lost DeepSeek session; refusing fresh replacement"
            )
        if resume:
            if self._proc is None or self._proc.returncode is not None:
                raise RuntimeError(
                    "SDK process lost; cross-process resume is unsupported"
                )
            await self._control("resume")
        else:
            env = {
                key: os.environ[key] for key in ("PATH", "LANG") if key in os.environ
            }
            env.update(
                LHTB_DSH_CONTAINER=self.container,
                LHTB_DSH_USER=self.user,
                LHTB_DSH_WORKDIR=self.cwd,
                LHTB_DSH_WRAPPER=str(self.wrapper),
                DEEPSEEK_API_KEY="offline-fixture-not-a-secret",
                DEEPSEEK_BASE_URL="http://127.0.0.1:18765",
            )
            with (self.logs_dir / "deepseek-worker.stderr").open("x") as err:
                self._proc = await asyncio.create_subprocess_exec(
                    str(self.sdk_python),
                    str(RESOURCES / "worker.py"),
                    env=env,
                    stdin=asyncio.subprocess.PIPE,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=err,
                    start_new_session=True,
                    limit=16 * 1024 * 1024,
                )
            self._started = True
        proc = self._proc
        if proc is None or proc.stdin is None or proc.stdout is None:
            raise RuntimeError("Missing SDK transport")
        proc.stdin.write(
            (
                json.dumps(
                    {
                        "instruction": prompt,
                        "cwd": self.cwd,
                        "session_id": self.session_id,
                    }
                )
                + "\n"
            ).encode()
        )
        await proc.stdin.drain()
        while line := await proc.stdout.readline():
            record = json.loads(line)
            emit(normalize_deepseek(record))
            if record.get("kind") == "result":
                return Submission(
                    session_id=record["session_id"],
                    text=record["final_response"],
                    finish_reason=record["finish_reason"],
                )
        raise RuntimeError(
            "DeepSeek worker ended without submission; inspect native logs"
        )

    async def quiesce(self) -> None:
        await self._control("freeze")

    async def close(self) -> None:
        if self._closed:
            return
        # Do not thaw a stopped runtime merely to ask it to shut down.
        try:
            if self._frozen:
                await self._control("terminate")
        finally:
            if self._proc is not None and self._proc.returncode is None:
                self._proc.terminate()
                try:
                    await asyncio.wait_for(self._proc.wait(), timeout=3)
                except TimeoutError:
                    self._proc.kill()
                    await self._proc.wait()
            if self._private is not None:
                self._private.cleanup()
        self._closed = True
