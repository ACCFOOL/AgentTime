"""Per-run registered DeepSeek channel; reuse existing dataset isolation."""

import asyncio
import hashlib
import json
from pathlib import Path

from dsh.contracts import Capabilities
from dsh.deepseek import RESOURCES, DeepSeekRuntime
from dsh.model_gateway import RelayServer, load_key


class DatasetRuntime(DeepSeekRuntime):
    capabilities = Capabilities(
        continuation="live_process",
        native_loop_events=True,
        tool_quiescence="process_tree",
        runtime_budget_updates=True,
    )

    def __init__(self, *, control, credentials, **kwargs):
        self.control = Path(control)
        self.credentials = Path(credentials)
        receipt = json.loads((self.control / "deepseek.json").read_text())
        actual = hashlib.sha256((self.control / "config.yaml").read_bytes()).hexdigest()
        if receipt["config_sha256"] != actual:
            raise ValueError("DeepSeek config changed after preparation")
        logs = Path(kwargs["logs_dir"])
        if not logs.is_relative_to(Path(receipt["live"])):
            raise ValueError("Agent logs outside registered fresh scope")
        if "validation_only" in kwargs or kwargs.get("extra_env"):
            raise ValueError(
                "Credentials/validation flags cannot enter task environment"
            )
        super().__init__(validation_only=True, **kwargs)
        self._gateway = None

    async def prepare(self, environment, session_id):
        load_key(self.credentials)
        gate = json.loads((self.control / "agent-network-gate.json").read_text())
        if gate.get("passed") is not True or gate.get("scope") != environment._scope:
            raise ValueError("Existing task-bound network gate did not pass")
        await super().prepare(environment, session_id)
        self._gateway = RelayServer(
            self.logs_dir,
            credentials=self.credentials,
            budget_audit=self.control / "budget-model-requests.jsonl",
        )
        await environment.upload_file(
            RESOURCES / "model_bridge.py", "/opt/lhtb-dsh/model_bridge.py"
        )
        result = await environment.exec(
            "python3 /opt/lhtb-dsh/model_bridge.py >/logs/agent/model-bridge.stderr 2>&1 &",
            timeout_sec=10,
        )
        if result.return_code:
            raise RuntimeError("Cannot start model bridge")
        result = await environment.exec(
            "python3 -c \"import socket,time; time.sleep(.3); socket.create_connection(('127.0.0.1',18765),3).close()\"",
            timeout_sec=5,
        )
        if result.return_code:
            raise RuntimeError("Model bridge unavailable")

    async def run_submission(self, prompt, *, resume, emit):
        if self._gateway is None:
            raise RuntimeError("Model channel not prepared")
        self._gateway.resume()
        return await super().run_submission(prompt, resume=resume, emit=emit)

    def update_budget(self, record):
        if self._gateway is None:
            raise RuntimeError("Budget update without model channel")
        self._gateway.update_budget(record)

    async def quiesce(self):
        try:
            await super().quiesce()
        finally:
            if self._gateway:
                self._gateway.suspend()

    async def close(self):
        try:
            await super().close()
        finally:
            if self._gateway:
                gateway, self._gateway = self._gateway, None
                await asyncio.to_thread(gateway.stop)
                (self.logs_dir / "model-channel-receipt.json").write_text(
                    json.dumps(
                        {
                            "model": "deepseek-v4-pro",
                            "endpoint": "https://api.deepseek.com/chat/completions",
                            "api_key_exposed_to_agent": False,
                            "counters": gateway.counters,
                            "container_network": "existing-task-internal",
                        },
                        indent=2,
                    )
                    + "\n"
                )
