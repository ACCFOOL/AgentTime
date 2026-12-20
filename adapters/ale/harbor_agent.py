"""Additive Harbor BaseAgent adapter for pre-provisioned ALE Qwen guests.

Not a queue entrypoint. The launcher must establish the model-only boundary before
setup, and block export/scoring unless quiescence_confirmed is true.
"""

import asyncio
import json
import math
import tempfile
import uuid
from pathlib import Path, PurePosixPath, PureWindowsPath
from dynamic_budget import PLAN
from prompt_contract import append_simple_dynamic

from harbor.agents.base import BaseAgent
from harbor.trial.time_budget import (
    AgentTimeBudget,
    append_time_budget_contract,
    render_time_budget_tool,
)

try:
    from .guest_transport import GuestTools
    from .prompt_contract import append_simple_600, append_simple_fixed
except ImportError:
    from guest_transport import GuestTools
    from prompt_contract import append_simple_600, append_simple_fixed


class AleQwenAgent(BaseAgent):
    SUPPORTS_WINDOWS = True
    SUPPORTS_ATIF = False

    @staticmethod
    def name():
        return "ale-qwen-native"

    def version(self):
        return "0.24.5"

    def __init__(
        self,
        logs_dir,
        *,
        guest_os,
        workspace,
        guest_python,
        bundle,
        managed_time_budget_sec,
        unix_channel=None,
        model_name="qwen/qwen3.8-flash",
        time_budget_prompt_version="server",
        dynamic_budget=False,
        **kwargs,
    ):
        if model_name not in {"qwen3.8-flash", "qwen/qwen3.8-flash"}:
            raise ValueError("This isolated formal adapter only supports qwen3.8-flash")
        if guest_os not in {"windows", "linux"}:
            raise ValueError("Unsupported guest OS")
        budget = managed_time_budget_sec
        if (
            isinstance(budget, bool)
            or not math.isfinite(budget)
            or not 0 < budget <= 7200
        ):
            raise ValueError("Finite fixed working-time budget required")
        if kwargs.get("mcp_servers") or kwargs.get("skills_dir"):
            raise ValueError("Additional MCP/skills are not part of this adapter")
        if time_budget_prompt_version not in {
            "server",
            "simple-plan-600-v1",
            "simple-plan-fixed-v1",
            "simple-plan-dynamic-v1",
        }:
            raise ValueError("Unknown time-budget Prompt version")
        if time_budget_prompt_version == "simple-plan-600-v1":
            append_simple_600("validation", budget)
        if time_budget_prompt_version == "simple-plan-fixed-v1":
            append_simple_fixed("validation", budget)
        if dynamic_budget != (time_budget_prompt_version == 'simple-plan-dynamic-v1'):
            raise ValueError('Dynamic budget requires its own prompt contract')
        if dynamic_budget:
            append_simple_dynamic('validation', budget)
        self.dynamic_budget = dynamic_budget
        self.time_budget_prompt_version = time_budget_prompt_version
        super().__init__(logs_dir=logs_dir, model_name=model_name, **kwargs)
        self.os_name, self.workspace = guest_os, workspace
        path_type = PureWindowsPath if guest_os == "windows" else PurePosixPath
        if (
            not path_type(workspace).is_absolute()
            or not path_type(guest_python).is_absolute()
        ):
            raise ValueError("Explicit absolute guest workspace and Python required")
        if (
            unix_channel is not None
            and unix_channel != "/qwen-model-channel/model.sock"
        ):
            raise ValueError("Unexpected Docker model channel")
        self.root = str(
            path_type(workspace) / ".ale" / ("qwen-" + uuid.uuid4().hex)
        )
        self.python, self.bundle = guest_python, Path(bundle)
        self.budget, self.unix_channel = float(budget), unix_channel
        self.environment = None
        self.quiescence_confirmed = False
        self._used = False

    def set_continuation_mode(self, same_conversation):
        if same_conversation:
            raise ValueError("Qwen ALE adapter is non-continuation only")

    async def setup(self, environment):
        if self.environment is not None:
            raise RuntimeError("Fresh adapter and guest required for each trial")
        boundary = getattr(environment, "_ale_qwen_boundary", None)
        if boundary != {
            "os": self.os_name,
            "model_only": True,
            "role": "agent",
            "unix_channel": self.unix_channel,
        }:
            raise RuntimeError(
                "Launcher must first attest this exact isolated Agent environment"
            )
        self.transport = GuestTools(environment, self.os_name, self.root, self.python)
        await self.transport.install(Path(__file__).parent, self.bundle)
        await environment.upload_file(Path(__file__).parent / 'task_runtime.py', self.transport.path('task_runtime.py'))
        result = await self.transport.argv([
            self.python, self.transport.path('task_runtime.py'), self.workspace
        ], timeout=180)
        receipt = json.loads(result.stdout.strip().lstrip('\ufeff'))
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.logs_dir / 'task-runtime.json').write_text(json.dumps(receipt, indent=2), encoding='utf-8')
        if not receipt.get('passed'):
            raise RuntimeError('Task runtime preflight failed before Agent budget; inspect task-runtime.json')
        self.runtime_paths = receipt.get('runtime_paths', [])
        self.environment = environment

    async def _upload_text(self, text, target):
        if self.environment is None:
            raise RuntimeError("Agent environment was not prepared")
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix="stage-", dir=self.logs_dir) as temp:
            source = Path(temp) / "payload"
            source.write_text(text, encoding="utf-8")
            await self.environment.upload_file(source, target)

    async def run(self, instruction, environment, context):
        if environment is not self.environment or self._used:
            raise RuntimeError("One run on the prepared environment is required")
        if "TIME BUDGET:" in instruction:
            raise ValueError(
                "Do not combine Harbor-injected and adapter-managed budgets"
            )
        self._used = True
        if self.time_budget_prompt_version == "simple-plan-600-v1":
            prompt = append_simple_600(instruction, self.budget)
        elif self.time_budget_prompt_version == "simple-plan-fixed-v1":
            prompt = append_simple_fixed(instruction, self.budget)
        elif self.dynamic_budget:
            prompt = append_simple_dynamic(instruction, self.budget)
        else:
            # Retain the old path for reproducibility and historical smoke probes.
            budget = AgentTimeBudget.start(self.budget, now_unix_s=0.0)
            prompt = append_time_budget_contract(
                instruction,
                budget,
                continue_until_timeout=False,
                phase_started_unix_s=0.0,
                remaining_sec=self.budget,
            )
            if (
                "TIME BUDGET:\n" not in prompt
                or "active working-time budget" not in prompt
            ):
                raise RuntimeError("Current server time-prompt contract is not loaded")
        path_type = PureWindowsPath if self.os_name == "windows" else PurePosixPath
        clock_root = path_type(self.workspace) / ".ale"
        config = {
            "workspace": self.workspace,
            "budget_sec": self.budget,
            "prompt": self.transport.path("prompt.txt"),
            "state": self.transport.path("session"),
            "result": self.transport.path("result.json"),
            "receipt": self.transport.path("supervision.json"),
            "clock_state": str(clock_root / "time_budget_state.json"),
            "unix_channel": self.unix_channel,
            "bundle_root": self.transport.runtime_path('qwen-code'),
            "runtime_paths": self.runtime_paths,
        }
        if self.dynamic_budget:
            config.update(dynamic_budget=PLAN,
                          dynamic_notice=self.transport.path('dynamic-notice.json'),
                          dynamic_audit=self.transport.path('dynamic-model-requests.jsonl'))
        self.logs_dir.mkdir(parents=True, exist_ok=True)
        (self.logs_dir / "prompt.txt").write_text(prompt, encoding="utf-8")
        await self._upload_text(
            render_time_budget_tool(), str(clock_root / "time_budget.py")
        )
        await self._upload_text(prompt, config["prompt"])
        await self._upload_text(json.dumps(config), self.transport.path("run.json"))
        context.metadata = {
            **(context.metadata or {}),
            "ale_qwen": {
                "model": "qwen3.8-flash",
                "sdk_version": self.version(),
                "budget_sec": self.budget,
                "time_budget_prompt_version": self.time_budget_prompt_version,
                "continuation": False,
                "process_tree_stopped": False,
            },
        }
        error = None
        try:
            await asyncio.wait_for(
                self.transport.script(
                    "guest_supervisor.py",
                    "--config",
                    self.transport.path("run.json"),
                    "--isolated-guest",
                    timeout=math.ceil(self.budget + 45),
                ),
                timeout=self.budget + 60,
            )
        except (Exception, asyncio.CancelledError) as exc:  # noqa: BLE001 -- preserve logs before propagating
            error = exc
        finally:
            # Cancellation/transport failure must not authorize scoring. Preserve
            # every obtainable diagnostic; the launcher owns emergency env teardown.
            missing = []
            downloads = [
                (config["receipt"], "supervision.json"),
                (config["result"], "result.json"),
                (self.transport.path("session", "native.jsonl"), "native.jsonl"),
                (self.transport.path("session", "cli-stderr.txt"), "cli-stderr.txt"),
                (
                    self.transport.path("supervision.stdout.txt"),
                    "supervision.stdout.txt",
                ),
                (
                    self.transport.path("supervision.stderr.txt"),
                    "supervision.stderr.txt",
                ),
                (config["clock_state"], "time_budget_state.json"),
            ]
            if self.dynamic_budget:
                downloads.append((config['dynamic_audit'], 'dynamic-model-requests.jsonl'))
            for source, name in downloads:
                try:
                    await asyncio.wait_for(
                        environment.download_file(source, self.logs_dir / name), 20
                    )
                except Exception:  # noqa: BLE001 -- collect all available diagnostics
                    missing.append(name)
            metadata = context.metadata["ale_qwen"]
            metadata["missing_logs"] = missing
            if "supervision.json" not in missing:
                receipt = json.loads((self.logs_dir / "supervision.json").read_text())
                metadata["supervision"] = receipt
                self.quiescence_confirmed = receipt.get("process_tree_stopped") is True
                metadata["process_tree_stopped"] = self.quiescence_confirmed
                context.metadata["termination_reason"] = receipt.get(
                    "termination_reason"
                )
                if self.dynamic_budget:
                    dynamic = dict(receipt.get('dynamic_budget', {}))
                    events = []
                    if 'dynamic-model-requests.jsonl' not in missing:
                        events = [json.loads(line) for line in (self.logs_dir/'dynamic-model-requests.jsonl').read_text().splitlines()]
                    responses = [e for e in events if e.get('event') == 'budget_notice_upstream_response'
                                 and e.get('status_line', '').split()[1:2] == ['200']]
                    dynamic['notification_channel'] = 'guest_model_request_user_context'
                    dynamic['model_request_accepted'] = bool(responses)
                    dynamic['notice_request_count'] = sum(e.get('event') == 'budget_notice_request_sent' for e in events)
                    dynamic['exposure_status'] = ('accepted_in_model_request' if responses else
                                                  'triggered_without_accepted_request' if dynamic.get('triggered') else
                                                  'finished_before_trigger')
                    metadata['dynamic_budget'] = dynamic
                    (self.logs_dir/'dynamic-budget.json').write_text(json.dumps(dynamic, indent=2))
        if not self.quiescence_confirmed:
            raise RuntimeError(
                "Cannot confirm stopped tools; forbid export/scoring and destroy guest"
            ) from error
        receipt = context.metadata["ale_qwen"]["supervision"]
        if not isinstance(receipt, dict):
            raise TypeError("Invalid supervision receipt")
        if isinstance(error, asyncio.CancelledError):
            raise error
        if receipt["termination_reason"] == "active_budget_exhausted":
            raise TimeoutError(
                "Qwen exhausted the fixed active working-time budget"
            )
        if error is not None:
            raise error
        if receipt["termination_reason"] != "completed" or missing:
            raise RuntimeError("Incomplete execution evidence; no valid result")
        result = json.loads((self.logs_dir / "result.json").read_text())
        if result.get("finish_reason") != "completed":
            raise RuntimeError("SDK did not complete normally")
        context.metadata["ale_qwen"]["final_response"] = result["final_response"]

    async def close(self):
        # No host transport is owned here. Gateway and guest teardown are launcher
        # responsibilities, including partial setup and cancellation failures.
        return None
