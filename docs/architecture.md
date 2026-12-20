# Project Architecture

[← README](../README.md) · [Runtime Environments](environments.md) · [Agent Instructions](prompts.md)

AgentTime combines a task package, an agent harness, and a time-budget controller in an isolated execution environment. Harbor coordinates task execution and verification; adapters connect the harness to task-specific tools and environments.

## Execution Flow

```mermaid
flowchart TD
    Config[Task package and run configuration] --> Runner[Harbor job and trial runner]
    Runner --> Env[Task environment: container or VM]
    Runner --> Clock[Charged-time controller]
    Runner --> Harness[Codex, Qwen-code, or DeepSeek Harness]
    Harness <--> Provider[Model API through configured route]
    Harness <--> Env
    Clock --> Harness
    Clock --> Env
    Env --> Artifacts[Submission artifacts]
    Artifacts --> Verifier[Task-specific verifier]
    Harness --> Logs[Execution records]
    Clock --> Logs
    Verifier --> Logs
```

The diagram describes execution and recording. Metric aggregation and LLM-judge scoring are downstream analysis components and are not included in this release.

## Components

| Component | Location | Responsibility |
| :--- | :--- | :--- |
| Command-line entry point | [`src/agenttime/`](../src/agenttime/) | Prepare and validate a fixed-budget job; start execution on explicit request |
| Job and trial runner | [`runtime/harbor/src/harbor/`](../runtime/harbor/src/harbor/) | Manage agent/environment setup, execution, verification, and outputs |
| Time-budget implementation | [`trial/time_budget.py`](../runtime/harbor/src/harbor/trial/time_budget.py) | Compose budget instructions, serialize clock state, and render the agent-visible clock helper |
| Codex integration | [`agents/installed/codex.py`](../runtime/harbor/src/harbor/agents/installed/codex.py) | Launch the native Codex harness and preserve its execution records |
| Qwen and DeepSeek integrations | [`adapters/`](../adapters/) | Stage native runtimes, connect model gateways, and install deployment-specific prompt and budget hooks |
| ALE integration | [`adapters/ale/`](../adapters/ale/) | Coordinate guest tools, transport, VM/container execution, and verification |
| Domain integrations | [`adapters/domains/`](../adapters/domains/) | Connect research and document worlds, specialized inputs, and task verification |
| Instruction templates | [`prompts/`](../prompts/) | Document manuscript and historical instruction variants |
| Task catalog | [`tasks/`](../tasks/) | Describe all 82 tasks, inputs, outputs, original instructions and environment configurations |
| Selected trajectories | [`examples/`](../examples/) | Provide a small set of plans, budget checks, and progress messages |

## Run Lifecycle

1. **Configure.** Select the task, harness, model, prompt condition, submission mode, and budget. Keep these settings with the run record.
2. **Initialize.** Prepare the task environment and its tools. Make task inputs available and configure the permitted model route.
3. **Execute.** Supply the task instruction and budget prompt. The charged clock tracks agent work, including model inference and ordinary tool execution.
4. **Handle verification or budget updates.** Continuation tasks may pause for controller-authorized verification. T3 updates both the budget state and the agent-facing notice.
5. **Stop and verify.** Apply the task's termination contract, preserve the submission, and invoke its verifier. ALE serial-verification deployments stop the agent guest before scoring the saved output in a separate verifier guest.
6. **Retain records.** Save the native trace, clock evidence, controller events, artifacts, and verifier output for later analysis.

## Harness and Model Roles

The harness manages the interaction loop, tool interfaces, context handling, and process execution. The model produces the next response or tool action through its configured API. Time-budget prompts enter this loop as explicit instructions; the controller enforces execution time independently of whether the model follows them.

Model authentication and task tools are separate interfaces. Some tasks permit research through designated tools even when direct shell internet access is blocked. The [environment description](environments.md) details these differences.

## Public Entry Point and Deployment Adapters

The root CLI prepares a fixed-budget Codex job using Docker. The adapter directories retain the more specialized source used in research deployments; they require their native runtime bundles, task assets, and supporting services. Merely selecting an adapter path does not provision those dependencies. See the [Execution Guide](running.md) for integration requirements.
