"""Pinned official Qwen CLI in the task container, using a host-only API key."""

import asyncio
import hashlib
import json
import re
import shlex
import time
from pathlib import Path

from qca.boundary import check_container
from qca.contracts import Capabilities, HarnessRuntime, NativeEvent, Submission
from qca.model_gateway import MODEL, RelayServer, load_key

RESOURCES = Path(__file__).parent / "resources"
BASE = Path("/srv/agenttime-host/QwenCode-Experiment")
REMOTE = "/opt/lhtb-qca"


async def stage_runtime(environment):
    await environment.upload_file(BASE / "runtime-bundle.tar", "/tmp/qwen-runtime.tar")
    result = await environment.exec(
        "mkdir -p "
        + REMOTE
        + " && tar -xf /tmp/qwen-runtime.tar -C "
        + REMOTE
        + " && rm /tmp/qwen-runtime.tar",
        user="root",
        timeout_sec=120,
    )
    if result.return_code:
        raise RuntimeError("Cannot stage Qwen runtime")
    result = await environment.exec(
        REMOTE
        + "/node/bin/node "
        + REMOTE
        + "/qwen/node_modules/@qwen-code/qwen-code/cli-entry.js --version",
        timeout_sec=45,
    )
    if result.return_code or (result.stdout or "").strip() != "0.24.5":
        raise RuntimeError(
            "Pinned Qwen Code cannot run in task image: " + str(result.stderr)[-500:]
        )
    return result.stdout.strip()


class DatasetRuntime(HarnessRuntime):
    capabilities = Capabilities(
        continuation="none",
        native_loop_events=False,
        tool_quiescence="process_tree",
        runtime_budget_updates=True,
    )
    version = "qwen-code@0.24.5"

    def __init__(
        self, *, control, credentials, model_name, logs_dir, runtime_dir, extra_env
    ):
        if model_name != "qwen-official/" + MODEL or extra_env:
            raise ValueError("Unexpected model or task credentials")
        self.control, self.credentials, self.logs_dir = (
            Path(control),
            Path(credentials),
            Path(logs_dir),
        )
        receipt = json.loads((self.control / "qwen.json").read_text())
        if (
            hashlib.sha256((self.control / "config.yaml").read_bytes()).hexdigest()
            != receipt["config_sha256"]
        ):
            raise ValueError("Prepared config changed")
        if not self.logs_dir.is_relative_to(Path(receipt["live"])):
            raise ValueError("Logs are outside task scope")
        self.environment = self._proc = self._gateway = self._root = None
        self._frozen = []
        self._closed = False

    async def prepare(self, environment, session_id):
        from harbor.environments.docker.docker import DockerEnvironment

        if not isinstance(environment, DockerEnvironment):
            raise TypeError("Qwen adapter requires Docker")
        load_key(self.credentials)
        gate = json.loads((self.control / "agent-network-gate.json").read_text())
        if gate.get("passed") is not True or gate.get("scope") != environment._scope:
            raise RuntimeError("Task isolation check failed")
        result = await environment._run_docker_compose_command(["ps", "-q", "main"])
        self.container = (result.stdout or "").strip()
        if result.return_code or not re.fullmatch("[a-f0-9]{64}", self.container):
            raise RuntimeError("Cannot identify task container")
        proc = await asyncio.create_subprocess_exec(
            "docker", "inspect", self.container, stdout=asyncio.subprocess.PIPE
        )
        output, _ = await proc.communicate()
        if proc.returncode:
            raise RuntimeError("Cannot inspect task container")
        check_container(json.loads(output)[0])
        self.environment, self.session_id = environment, session_id
        self.user = str(environment.default_user or "root")
        result = await environment.exec("pwd", timeout_sec=10)
        self.cwd = (result.stdout or "").strip()
        if result.return_code or not self.cwd.startswith("/") or "\n" in self.cwd:
            raise RuntimeError("Invalid task working directory")
        await stage_runtime(environment)
        for name in ("supervisor.py", "process_control.py", "model_bridge.py"):
            await environment.upload_file(RESOURCES / name, REMOTE + "/" + name)
        result = await environment.exec(
            "mkdir -p /logs/agent/qwen-home && chown "
            + shlex.quote(self.user)
            + " /logs/agent/qwen-home && chmod 700 /logs/agent/qwen-home",
            user="root",
            timeout_sec=10,
        )
        if result.return_code:
            raise RuntimeError("Cannot prepare Qwen session directory")
        self._gateway = RelayServer(
            self.logs_dir,
            credentials=self.credentials,
            budget_audit=self.control / "budget-model-requests.jsonl",
        )
        result = await environment.exec(
            "python3 "
            + REMOTE
            + "/model_bridge.py >/logs/agent/model-bridge.stderr 2>&1 &",
            timeout_sec=10,
        )
        if result.return_code:
            raise RuntimeError("Cannot start task model channel")
        probe = """import json,time,urllib.request
time.sleep(.3)
body=json.dumps({"model":"qwen3.8-max-0902","messages":[{"role":"user","content":"Reply OK."}],"max_tokens":16,"stream":False}).encode()
try:
 with urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:18765/v1/chat/completions",data=body,headers={"Content-Type":"application/json"}),timeout=90) as r:
  d=json.loads(r.read());print(json.dumps({"http_status":r.status,"valid_response":bool(d.get("choices"))}))
except Exception as e:
 print(json.dumps({"http_status":getattr(e,"code",None),"valid_response":False,"error_type":type(e).__name__}))
"""
        result = await environment.exec(
            "python3 -c " + shlex.quote(probe), timeout_sec=100
        )
        evidence = json.loads(result.stdout) if result.stdout else {}
        evidence.update(
            model=MODEL,
            endpoint="https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
            passed=result.return_code == 0
            and evidence.get("http_status") == 200
            and evidence.get("valid_response") is True,
            counts_toward_active_budget=False,
            synthetic_prompt_only=True,
            checked_unix=time.time(),
        )
        (self.control / "qwen-network-gate.json").write_text(
            json.dumps(evidence, indent=2) + "\n"
        )
        if not evidence["passed"]:
            raise RuntimeError("Official Qwen model-channel probe failed")

    async def run_submission(self, prompt, *, resume, emit):
        if resume or self._proc or self._closed or self.environment is None:
            raise RuntimeError("Only one fresh non-continuation task is supported")
        self._gateway.resume()
        with (self.logs_dir / "qwen-supervisor.stderr").open("xb") as err:
            self._proc = await asyncio.create_subprocess_exec(
                "docker",
                "exec",
                "-i",
                "-u",
                self.user,
                "-w",
                self.cwd,
                self.container,
                "python3",
                REMOTE + "/supervisor.py",
                stdin=asyncio.subprocess.PIPE,
                stdout=asyncio.subprocess.PIPE,
                stderr=err,
                limit=16 * 1024 * 1024,
                start_new_session=True,
            )
        self._proc.stdin.write(
            (json.dumps({"prompt": prompt, "model": MODEL}) + "\n").encode()
        )
        await self._proc.stdin.drain()
        self._proc.stdin.close()
        result = None
        while line := await self._proc.stdout.readline():
            with (self.logs_dir / "qwen-stream.jsonl").open("ab") as raw:
                raw.write(line)
            event = json.loads(line)
            emit(
                NativeEvent(
                    payload=event,
                    kind=event.get("type", event.get("kind", "native")),
                    session_id=event.get("session_id"),
                    item_id=event.get("uuid"),
                )
            )
            if event.get("kind") == "qwen_supervisor_start":
                self._root = {"pid": event["pid"], "start": event["start"]}
            if event.get("type") == "result" and not event.get("parent_tool_use_id"):
                result = event
            if event.get("kind") == "qwen_supervisor_exit":
                success = (
                    result is not None
                    and result.get("subtype") == "success"
                    and result.get("is_error") is False
                    and event["returncode"] == 0
                )
                return Submission(
                    session_id=self.session_id,
                    text=(result or {}).get("result", ""),
                    finish_reason="completed" if success else "error",
                )
        raise RuntimeError("Qwen supervisor ended without a result")

    async def quiesce(self):
        if self._gateway:
            self._gateway.suspend()
        if self._proc is None or self._frozen:
            return
        if self._root is None:
            raise RuntimeError("Supervisor identity unavailable; refusing scoring")
        result = await self.environment.exec(
            "python3 "
            + REMOTE
            + "/process_control.py freeze "
            + shlex.quote(json.dumps(self._root)),
            user=self.user,
            timeout_sec=10,
        )
        if result.return_code:
            raise RuntimeError("Qwen process stop failed; refusing scoring")
        self._frozen = json.loads(result.stdout)

    def update_budget(self, record):
        self._gateway.update_budget(record)

    async def close(self):
        if self._closed:
            return
        try:
            if self._proc:
                await self.quiesce()
                result = await self.environment.exec(
                    "python3 "
                    + REMOTE
                    + "/process_control.py terminate "
                    + shlex.quote(json.dumps(self._frozen)),
                    user=self.user,
                    timeout_sec=10,
                )
                if result.return_code:
                    raise RuntimeError("Qwen process cleanup failed")
                await asyncio.wait_for(self._proc.wait(), timeout=5)
        finally:
            if self._gateway:
                await asyncio.to_thread(self._gateway.stop)
                (self.logs_dir / "model-channel-receipt.json").write_text(
                    json.dumps(
                        {
                            "model": MODEL,
                            "endpoint": "https://dashscope.aliyuncs.com/compatible-mode/v1/chat/completions",
                            "api_key_exposed_to_agent": False,
                            "counters": self._gateway.counters,
                        },
                        indent=2,
                    )
                    + "\n"
                )
            self._closed = True
