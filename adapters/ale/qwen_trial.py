"""Private Qwen treatment over the existing isolated ALE verifier lifecycle.

Only model/agent/clock and Agent model-channel bindings change in memory. The
original package, artifacts, verifier config and official scoring are untouched.
"""

import asyncio
import copy
import json
import os
from pathlib import Path

from Experiment.ALE.HarborMigration.serial_verifier_trial import (
    SerialVerifierInfrastructureError,
    SerialVerifierTrial,
)
from gateway import Gateway
from harbor.environments.docker.docker import DockerEnvironment
from harbor.models.task.task import Task
from harbor.models.trial.config import TrialConfig
from harbor_agent import AleQwenAgent
from vm_agent_init import PROFILES
from vm_channel import attach_vm_channel

ROOT = Path("/srv/agenttime")
ADAPT = ROOT / "Experiment/Environments/Caches/qwen-adaptation-20260925"
BRIDGE_IMAGE = "sha256:392307d22300de8b5986851a12d9176dfc0fc073e65bf6523ebd7dcbeb23564e"
IMAGES = {
    "health_medicine/simglucose_safe_basal_control_instance_1": "sha256:a0983f170432e69de2ef4f64022c9b9cfb2c29c33a052f403d738c05ba39137a",
    "physical_sciences/computational_materials_science": "sha256:ccc19a348bccd57b33b8621d781f1596d0b613e5056598483ae5d31fb620cd31",
}


class QwenDockerEnvironment(DockerEnvironment):
    @property
    def _docker_compose_paths(self):
        paths = super()._docker_compose_paths
        override = getattr(self, "_qwen_override", None)
        return paths + [override] if override is not None else paths

    def bind_model_channel(self, directory):
        if self.task_env_config.allow_internet or self._model_egress_mode:
            raise ValueError("Qwen Docker must retain network=none")
        self._qwen_override = directory / "docker-channel.json"
        service = {
            "network_mode": "none",
            "pull_policy": "never",
            "volumes": [
                {
                    "type": "bind",
                    "source": str(directory),
                    "target": "/qwen-model-channel",
                    "read_only": True,
                }
            ],
            "tmpfs": [
                f"/home/user/.cache/pkg:rw,exec,nosuid,nodev,uid={os.getuid()},gid={os.getgid()},mode=0700,size=256m"
            ],
        }
        self._qwen_override.write_text(json.dumps({"services": {"main": service}}))

    async def start(self, force_build):
        # A verifier instance has no channel binding and retains normal startup.
        await super().start(force_build)
        if getattr(self, "_qwen_override", None) is None:
            return
        result = await self._run_docker_compose_command(["ps", "-q", "main"])
        identity = result.stdout.strip()
        proc = await asyncio.create_subprocess_exec(
            "docker",
            "inspect",
            identity,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        stdout, _ = await asyncio.wait_for(proc.communicate(), 20)
        if proc.returncode:
            raise RuntimeError("Cannot inspect Qwen Agent container")
        state = json.loads(stdout)[0]
        host = state["HostConfig"]
        if (
            host["NetworkMode"] != "none"
            or host.get("PortBindings")
            or host.get("Privileged")
        ):
            raise RuntimeError("Qwen offline Docker boundary missing")
        if state["Image"] != self.task_env_config.docker_image:
            raise RuntimeError("Unexpected task image identity")
        # Only the disposable container is changed, never the image or host cache.
        result = await self.exec(
            "chmod o+x /home/user/.cache", user="root", timeout_sec=15
        )
        if result.return_code:
            raise RuntimeError("Cannot prepare native cache-parent traversal")


def treated_config(source, *, output, trial_name, task, budget=600, dynamic_budget=False):
    """Return a detached model-specific config and task view; no file edits."""
    config = source.model_copy(deep=True)
    if isinstance(budget, bool) or budget not in ((3600,) if dynamic_budget else (600, 1800, 7200)):
        raise ValueError("Missing approved source working-time budget")
    view = copy.copy(task)
    view.config = task.config.model_copy(deep=True)
    task_id = task.config.metadata["original_task_id"]
    is_vm = bool(config.environment.import_path)
    os_name = task.config.environment.os.value
    if task.config.agent.continue_until_timeout:
        raise ValueError("Only non-continuation selected tasks are supported")
    if not is_vm and task_id not in IMAGES:
        raise ValueError("Unreviewed Docker task")
    config.trials_dir = output
    config.trial_name = trial_name
    config.agent.name = None
    config.agent.import_path = "harbor_agent:AleQwenAgent"
    config.agent.model_name = "qwen/qwen3.8-flash"
    config.agent.time_budget_aware = False
    config.agent.continuation_mode = "fresh_conversation"
    config.agent.override_timeout_sec = budget + 150  # work + log/cleanup grace
    config.agent.override_setup_timeout_sec = 1200
    config.agent.env = {}
    config.agent.kwargs = {
        "guest_os": os_name,
        "workspace": task.config.environment.workdir,
        "guest_python": PROFILES[os_name].python
        if is_vm
        else "/home/user/.local/bin/python3.11",
        "bundle": str(
            ROOT
            / "Experiment/Environments/Toolchain/qwen-code-0.24.5"
            / ('qwen-code-win-x64.zip' if os_name == 'windows' else 'qwen-code-linux-x64.tar.gz')
        ),
        "managed_time_budget_sec": budget,
        "time_budget_prompt_version": "simple-plan-600-v1"
        if budget == 600
        else "simple-plan-fixed-v1",
        "unix_channel": None if is_vm else "/qwen-model-channel/model.sock",
    }
    if dynamic_budget:
        config.agent.kwargs.update(dynamic_budget=True, time_budget_prompt_version='simple-plan-dynamic-v1')
    # Agent-specific metadata is a treatment view; the actual package is frozen.
    view.config.metadata = {
        **view.config.metadata,
        "required_agent_import_path": "harbor_agent:AleQwenAgent",
        "required_job_time_budget_aware": False,
        "time_budget_mode": "custom-agent-managed",
    }
    if not is_vm:
        config.environment.import_path = "qwen_trial:QwenDockerEnvironment"
        config.environment.kwargs = {
            key: value
            for key, value in config.environment.kwargs.items()
            if not key.startswith("model_egress_") and key != "enable_agent_egress"
        }
        view.config.environment.docker_image = IMAGES[task_id]
        view.config.metadata["required_environment_import_path"] = (
            config.environment.import_path
        )
    return config, view


class QwenTrial(SerialVerifierTrial):
    def __init__(
        self,
        source: TrialConfig,
        *,
        output: Path,
        trial_name: str,
        channels: Path,
        budget=600,
        quota_stop_file=None,
        dynamic_budget=False,
    ):
        original = Task(source.task.path)
        self.quota_stop_file = quota_stop_file
        # Prove the source contract is still accepted before a model treatment.
        SerialVerifierTrial._validate_serial_contract(source, original)
        config, task = treated_config(
            source, output=output, trial_name=trial_name, task=original, budget=budget,
            dynamic_budget=dynamic_budget,
        )
        self.gateway = None
        self.channel_closed = True
        self.channel_directory = channels / trial_name
        self.was_vm = bool(source.environment.import_path)
        self.quiescent_export = False
        super().__init__(config, _task=task)
        if not isinstance(self._agent, AleQwenAgent):
            raise TypeError("Unexpected Agent implementation")
        (self.trial_dir / "qwen-treatment.json").write_text(
            json.dumps(
                {
                    "source_task_config_unchanged": True,
                    "source_agent_import": source.agent.import_path,
                    "source_time_budget_aware": source.agent.time_budget_aware,
                    "effective_agent_import": config.agent.import_path,
                    "effective_time_budget_aware": False,
                    "working_budget_sec": self._agent.budget,
                    "outer_timeout_sec": config.agent.override_timeout_sec,
                    "scorer_modified": False,
                    "docker_agent_image": task.config.environment.docker_image,
                },
                indent=2,
            )
        )

    @property
    def cleanup_confirmed(self):
        return super().cleanup_confirmed and self.channel_closed

    async def _start_environment_with_retry(self):
        self.channel_directory.parent.mkdir(parents=True, mode=0o700, exist_ok=True)
        self.gateway = Gateway(
            self.channel_directory,
            ADAPT / "private/credentials.json",
            quota_stop_file=self.quota_stop_file,
        )
        self.channel_closed = False
        if self.was_vm:
            attach_vm_channel(self._environment, self.channel_directory, BRIDGE_IMAGE)
        else:
            self._environment.bind_model_channel(self.channel_directory)
        await super()._start_environment_with_retry()
        if self.was_vm:
            identity = self._environment.ale_sandbox.id
            for command in ("iptables-save", "ip6tables-save"):
                process = await asyncio.create_subprocess_exec(
                    "docker",
                    "exec",
                    identity,
                    command,
                    stdout=asyncio.subprocess.PIPE,
                    stderr=asyncio.subprocess.PIPE,
                )
                stdout, _ = await asyncio.wait_for(process.communicate(), 20)
                rules = stdout.decode()
                if (
                    process.returncode
                    or "-A ALE_VM_FORWARD -j REJECT" not in rules
                    or "-A ALE_VM_OUTPUT -j REJECT" not in rules
                ):
                    raise RuntimeError("Missing VM default-deny firewall")
                (self.trial_dir / (command + ".txt")).write_text(rules)
        self._environment._ale_qwen_boundary = {
            "os": self._task.config.environment.os.value,
            "model_only": True,
            "role": "agent",
            "unix_channel": None
            if self.was_vm
            else "/qwen-model-channel/model.sock",
        }

    async def _freeze_agent_state(self):
        context = self.result.agent_result
        metadata = (context.metadata or {}) if context else {}
        run = metadata.get("ale_qwen", {})
        supervision = run.get("supervision", {})
        missing = set(run.get("missing_logs", []))
        if (
            not self._agent.quiescence_confirmed
            or supervision.get("termination_reason")
            not in {"completed", "active_budget_exhausted"}
            or supervision.get("budget_sec") != self._agent.budget
            or missing - {"result.json"}
            or not (self._trial_paths.agent_dir / "native.jsonl").is_file()
        ):
            raise SerialVerifierInfrastructureError(
                "Qwen execution/cleanup evidence invalid; no scoring"
            )
        if supervision["termination_reason"] == "completed":
            result = json.loads(
                (self._trial_paths.agent_dir / "result.json").read_text()
            )
            if result.get("finish_reason") != "completed":
                raise SerialVerifierInfrastructureError(
                    "Incomplete SDK turn; no scoring"
                )
        if self._agent.dynamic_budget:
            dynamic = supervision.get('dynamic_budget', {})
            if any(dynamic.get(k) != v for k, v in {'initial_sec':3600,'trigger_sec':1800,'final_sec':2700}.items()):
                raise SerialVerifierInfrastructureError('Dynamic budget enforcement evidence missing; no scoring')
            elapsed = supervision.get('active_elapsed_sec')
            if not isinstance(elapsed, (int, float)) or (
                elapsed >= 1801 and not dynamic.get('triggered')
            ) or elapsed > 2702:
                raise SerialVerifierInfrastructureError('Dynamic deadline evidence invalid; no scoring')
        frozen = await super()._freeze_agent_state()
        self.quiescent_export = True
        return frozen

    async def _close_channel(self):
        if self.gateway is not None and not self.channel_closed:
            await asyncio.to_thread(self.gateway.stop)
            errors = self.gateway.path.parent / 'upstream-errors.jsonl'
            if errors.is_file():
                (self.trial_dir / 'model-upstream-errors.jsonl').write_bytes(errors.read_bytes())
            self.channel_closed = not self.gateway.path.exists()
            (self.trial_dir / "model-channel.json").write_text(
                json.dumps(
                    {
                        "closed": self.channel_closed,
                        "counters": self.gateway.counters,
                        "probe_token_cap": self.gateway.probe_token_cap,
                    },
                    indent=2,
                )
            )
            if not self.channel_closed:
                raise SerialVerifierInfrastructureError("Model channel cleanup failed")

    async def _release_agent_environment(self):
        await super()._release_agent_environment()
        await self._close_channel()
        self._write_serial_state()

    async def _cleanup_and_finalize(self):
        # Close the model endpoint even on partial init, cancellation or export error.
        try:
            await self._close_channel()
        finally:
            await super()._cleanup_and_finalize()
