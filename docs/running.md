# Execution Guide

[← README](../README.md) · [Evaluation Protocol](protocol.md) · [Release Status](release-status.md) · [Agent Instructions](prompts.md)

This guide covers the fixed-budget command-line entry point and the deployment requirements of the included agent and environment adapters.

## Prerequisites

| Component | Requirement |
| :--- | :--- |
| Python | Version 3.12 or later, with the bundled Harbor runtime and AgentTime installed |
| Task package | Task instructions, configuration, input assets, environment definition, and verifier |
| Default execution environment | Docker and access to the required task image or build context |
| Model access | Provider authentication and a model identifier supported by the selected agent |
| Specialized adapters | Compatible native runtime, deployment configuration, and task-specific services or VMs |

Follow the [installation instructions](../README.md#installation) before proceeding. The following command checks which Harbor installation is imported:

```bash
python -c 'import harbor; print(harbor.__path__)'
```

Provider credentials should be configured outside the task workspace. In the Qwen and DeepSeek gateway deployments, the host supplies the upstream credentials and the agent container receives a task-local relay route.

## Task Preparation

Supply a complete Harbor task package from the appropriate task source or your own authorized implementation. Its instructions, expected output paths, dependencies, submission mode, and verifier must agree. The [task catalog](../tasks/README.md) provides all 82 complete instructions, input/output specifications and environment records. The [task-construction guide](task-construction.md) describes the package layout. Underlying input assets and complete build contexts must still be supplied.

Keep task assets, configurations containing credentials, and generated runs outside this repository.

## Fixed-Budget Execution

### 1. Prepare a Configuration

```bash
python -m agenttime prepare \
  --task /absolute/path/to/task \
  --budget 600 \
  --model YOUR_MODEL_ID \
  --jobs-dir /absolute/path/to/runs \
  --name example-10min \
  --output /absolute/path/to/job.json
```

| Argument | Description |
| :--- | :--- |
| `--task` | Path to the task package; `instruction.md` and `task.toml` must exist |
| `--budget` | Fixed budget in seconds: `600`, `1800`, or `7200` |
| `--model` | Model identifier for the Codex adapter |
| `--jobs-dir` | Parent directory for execution outputs |
| `--name` | Job name; use a new name for each run |
| `--output` | Configuration file to create; existing files are not overwritten |

Preparation writes a configuration without executing the task. Defaults are one attempt, one concurrent trial, a Docker environment, and a Codex agent with `time_budget_aware=true` and the selected timeout.

The generated prompt uses Harbor's `AgentTimeBudget.prompt_contract`, which explicitly requests planning and monitoring. Task-specific environment classes, verifier classes, mounts, authentication, and `continuation_mode` must be configured for the intended deployment. The generic configuration does not automatically reproduce the paper's network isolation or historical simple-prompt settings.

### 2. Validate the Configuration

```bash
python -m agenttime validate --config /absolute/path/to/job.json
```

Validation checks the Harbor configuration schema. Environment availability, task-asset completeness, and model access require separate deployment checks.

### 3. Execute

```bash
python -m agenttime run --config /absolute/path/to/job.json
```

Execution starts the configured agent and makes provider requests. The entry point refuses an existing job directory. To resume an interrupted run, use Harbor's explicit resume workflow and retain the original configuration and records.

## Prompt Configuration

[Agent Instructions](prompts.md) provides Simple, Instructed, and Instruction Without Planning templates, plus conditional submission guidance and the T3 update. The root CLI does not currently select these text files through a command-line flag. Its generated job uses the bundled Harbor prompt contract; specialized deployments install their own prompt hooks.

To reproduce a recorded prompt condition, configure its deployment hook and compare the emitted initial instruction with the corresponding recorded template. Keep the task description and time-budget instruction separately identifiable. In particular, Instruction Without Planning does not contain the initial time-allocation request present in Simple.

## Agent Adapters

| Adapter | Source path | Integration |
| :--- | :--- | :--- |
| Codex | `runtime/harbor/src/harbor/agents/installed/` | Used by the default fixed-budget configuration |
| Qwen Flash | `adapters/qwen_flash/qca/` | Add `adapters/qwen_flash` to `PYTHONPATH` for `qca.*` imports |
| Qwen Max | `adapters/qwen_max/qca/` | Add `adapters/qwen_max` to `PYTHONPATH` for `qca.*` imports |
| DeepSeek | `adapters/deepseek/dsh/` | Add `adapters/deepseek` to `PYTHONPATH` for `dsh.*` imports |

Use only one Qwen adapter path in a Python environment because both expose the `qca` namespace. Custom adapters are selected through `AgentConfig.import_path` and their runtime configuration.

Qwen and DeepSeek deployment snapshots require a prepared control directory, a model-route receipt, and a pinned runtime distribution. Qwen staging expects a Node/CLI runtime bundle; DeepSeek expects its SDK runtime binary and profile. Runtime and model checks verify deployment compatibility. Third-party binaries and per-run receipts are not distributed here.

Paths under `/srv/agenttime` and `/srv/agenttime-host` replace the original private deployment locations. Configure these locations and the associated services before integrating the adapter into a worker.

## ALE and Domain Environments

| Path | Components |
| :--- | :--- |
| `adapters/ale/` | Guest worker, transport, model gateway, deadline handling, and supervisor |
| `adapters/ale/migration/` | VM lifecycle, channel integration, and serial verification |
| `adapters/domains/` | APEX, DeepResearchBench, and HealthAgentBench environment/verification components |

ALE deployments require the task container or VM, guest software, application wrappers, runtime assets, resource configuration, and verifier. The execution protocol freezes the submission surface and stops/releases the agent guest before scoring in a separate verifier guest.

These adapter directories contain deployment source rather than standalone launch packages. Historical queue scripts also depend on task bundles and supporting deployment modules that are not included. Configure and validate a single environment before scheduling a batch.

## Budget-Change Execution

T3 requires coordinated changes to the charged clock, execution timeout, and agent notification:

1. Start with a total allowance of 3,600 charged seconds.
2. At charged second 1,800, change the total allowance to 2,700 seconds.
3. Deliver the update to the agent, leaving 900 charged seconds.

The Qwen and DeepSeek `dynamic.py` hooks implement deployment-specific coordination and check compatibility with the Harbor source. Load the appropriate hook in the worker with its gateway integration. The fixed-budget CLI does not expose T3; setting `--budget` to 2,700 would not reproduce the scenario.

Preserve the controller event and notification-delivery record separately. See [Budget-Change Delivery](protocol.md#budget-change-delivery) for exposure and notification semantics.

## Execution Records

For each run, retain:

- Task identity, runtime version, model configuration, and exact prompt.
- Initial plan, native messages, tool records, and budget-tool returns.
- Controller events, verification pauses, and budget-update delivery records.
- Submission artifacts, termination reason, verifier output, and cleanup status.

Execution outputs remain under the configured job directory. Numerical metric computation and LLM-judge pipelines are not included in this release; the [protocol](protocol.md#evidence-for-evaluation) describes the evidence required for each dimension.
