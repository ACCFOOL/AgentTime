# Running the execution code

## 1. Choose the execution level

| Level | What is supplied | What you provide |
|---|---|---|
| Offline preparation | CLI and Harbor config schema | A local task package path; no model call |
| Fixed-budget execution | Harbor job runner, Codex adapter, active clock | Docker, model authentication, a complete task package and its dependencies |
| Historical Qwen/DeepSeek configurations | Adapter source snapshots and budget-change hooks | Pinned native runtime, host model gateway, receipt-bound configuration, task-specific environment |
| ALE Docker/VM configurations | Worker, transport, VM and serial-verifier source snapshots | Task image/VM, guest software, channel gateway, private verifier and resource configuration |

The adapters are research deployment snapshots. They are not all installed as ready-to-use plugins by the root package. They retain assertions and site paths intentionally; adapting a deployment must preserve the model route, clock and stop/verify behavior. This release does not claim a clean-machine reproduction of every published result.

## 2. Install

Follow the root README. `runtime/harbor` contains the framework source required by the root CLI. Avoid mixing an unrelated `harbor` installation into the same environment. Verify the import location with:

```bash
python -c 'import harbor; print(harbor.__path__)'
```

Install Docker and configure model access outside the task workspace. Do not put credentials in a task package or this repository. The Qwen and DeepSeek gateway snapshots expect credentials supplied to the host gateway; an agent container receives a task-local relay route, not the upstream key.

## 3. Supply a task package

Acquire inputs from the appropriate upstream project or prepare your authorized Harbor package. A package normally contains `instruction.md`, `task.toml`, an environment definition, and the verifier entry point. Task metadata, expected output paths, submission modes, and all required software must match that package. The inventory CSV is not a substitute for a runnable task.

Keep your task packages, credentials and outputs outside this repository. This avoids accidentally adding full data or experiment results to the limited release.

## 4. Fixed budgets

The root `prepare` command supports 600, 1800 and 7200 seconds, with one attempt and one concurrent trial by default. It sets `time_budget_aware=true` and the agent timeout to the selected budget. It never overwrites an existing config. `validate` checks schema only, not asset completeness, Docker connectivity, network isolation or API access.

Read the generated config before `run`. The default is the vendored Harbor `AgentTimeBudget.prompt_contract`, which contains explicit planning and monitoring instructions. It must not be relabelled as a historical simple-prompt run. Configure `continuation_mode`, task-specific environment/verifier classes, mounts and authentication to match the intended protocol. In particular, a generic Docker job is not automatically the isolated paper environment.

The `run` command refuses an existing job directory. Use a fresh name for a new run; use Harbor's explicit resume workflow if continuation of an interrupted job is intended. Retain the original logs and receipts.

## 5. Qwen and DeepSeek adapters

- `adapters/qwen_flash/qca`: Flash deployment source; add `adapters/qwen_flash` to `PYTHONPATH` for `qca.*` imports.
- `adapters/qwen_max/qca`: Max deployment source; use this **instead of**, not alongside, the Flash path. Both expose `qca`.
- `adapters/deepseek/dsh`: add `adapters/deepseek` to `PYTHONPATH` for `dsh.*` imports.

Configure `AgentConfig.import_path` and `runtime_import_path` using the adapter classes. `DatasetRuntime` requires a prepared control directory, model-route receipt and pinned runtime distribution. The snapshots verify hashes and accepted model IDs; do not bypass a failing receipt check merely to start execution. Qwen's staging code expects a Node/CLI runtime bundle; DeepSeek expects its SDK runtime binary and profile. These third-party binaries are not redistributed.

The snapshots retain a historical `/srv/agenttime-host/...` deployment layout replacing private server paths. Set up the corresponding deployment or refactor these locations deliberately. No deployment-specific receipt/config is included because those are per-run records.

## 6. ALE execution

`adapters/ale` contains guest-worker, model-channel, transport, deadline and supervisor logic; `adapters/ale/migration` contains serial-verifier and VM lifecycle components. These are source references for installing into the corresponding deployment namespace, not a standalone `python formal_queue.py` quick start. Historical queue scripts refer to task-specific bundles and supporting deployment modules not shipped in this release.

The protocol uses an isolated task guest, then freezes the submission surface and stops/releases the agent guest before scoring in a separate verifier guest. Supply the appropriate Linux container or Windows/Linux VM, native application wrappers, runtime assets and verifier configuration. Prepare and check one environment before scheduling a batch. A successful import or an offline check is not VM/scorer interoperability validation.

## 7. Budget reduction

A fixed 2700-second task is **not** the budget-change condition. Start with 3600 charged seconds; at charged second 1800, replace the total allowance with 2700 seconds. The Qwen/DeepSeek `dynamic.py` hooks coordinate the clock state, timeout and gateway notification. They validate a specific Harbor source anchor and fail if incompatible. Load the appropriate hook in the actual deployment worker; the root fixed-budget CLI deliberately does not expose this condition until the complete environment/gateway integration is supplied.

Keep the controller change event and model-request delivery event separately. If a run ends before the change, it was not exposed. If the clock changes but there is no subsequent model request, do not claim the agent received the notification. Native assistant history alone may omit a gateway-injected notice.

## 8. Inspect a run before using it

Check the runtime version, task/package identity, prompt, budget state, termination reason, submission artifact, verifier result and any cleanup errors. Preserve native records and time-tool returns. Keep environment setup time and controller-authorized verification outside the charged clock; ordinary agent tests, inference, tool calls and waiting count. If stopping fails, do not score a still-changing submission as an ordinary completed trial.

Full experiment batches, paid judge pipelines, result aggregation and manuscript tables are deliberately outside this release.
