# AgentTime

**Benchmarking Time Awareness of LLM Agents in Long Horizon Tasks**

[Terminology](docs/terminology.md) · [Architecture](docs/architecture.md) · [Runtime Environments](docs/environments.md) · [Tasks](tasks/README.md) · [Agent Instructions](docs/prompts.md) · [Execution Guide](docs/running.md)

## Overview

AgentTime evaluates how LLM agents perceive time and regulate their plans and actions during long-horizon task execution. It comprises **82 tasks**, **three time-budget scenarios**, and **five evaluation dimensions**. Initial plans, execution traces, and task outcomes provide complementary evidence of an agent's ability to estimate, allocate, and use time.

Tasks include data auditing, scientific analysis, 3D scene reconstruction, clinical-trial matching, legal document preparation, and research report writing. The benchmark records how agents carry out these tasks under different time budgets and instruction conditions.

This release provides execution code, complete requirements and input specifications for all **82 tasks**, per-task environment records, running instructions, four short trajectory excerpts, and three detailed budget-change case studies. Underlying task assets and experimental results are not included. Component availability and validation are documented in [Release Status](docs/release-status.md).

## Project Architecture

The execution pipeline connects a task package and run configuration to Harbor, an agent harness, a task environment, and a verifier. The harness uses the configured model API and task tools; the time-budget controller tracks charged execution time and enforces the applicable deadline. Native traces, budget checks, submission artifacts, and verifier outputs are retained for subsequent analysis.

```text
AgentTime/
├── src/agenttime/      # CLI: prepare, validate, and run a job
├── runtime/harbor/     # Trial runner, clock, Codex integration, verification
├── adapters/
│   ├── qwen_flash/     # Qwen-code Flash deployment adapter
│   ├── qwen_max/       # Qwen-code Max deployment adapter
│   ├── deepseek/       # DeepSeek Harness and budget hooks
│   ├── ale/            # Guest tools, VM/container transport, verification
│   └── domains/        # Specialized document and research environments
├── prompts/            # Agent instructions and recorded prompt variants
├── tasks/              # 82 task specifications, original instructions and environments
├── examples/           # Selected execution records and HTML viewer
├── case_studies/       # Plan, workflow, and tool-call comparisons
├── docs/               # Architecture, environments, tasks, and protocol
└── tests/              # Offline entry-point tests
```

The [architecture documentation](docs/architecture.md) describes component responsibilities and the run lifecycle. Metric aggregation and LLM-judge scoring are downstream analysis components, outside the current code release.

## Runtime Environments

Experiments use server-hosted containers and virtual machines, with backbone models accessed through their configured APIs.

| Task collection | Runtime environment |
| :--- | :--- |
| LHTB | Linux Docker environments with task-specific repositories and software |
| ALE | Docker tasks and QEMU-managed Windows/Linux VMs with native applications and staged assets |
| BiomniBench-DA and HealthAgentBench | Task-specific analysis/data workspaces with local inputs and verification |
| APEX-Agents (law) | Agent container connected to an isolated document-and-application world |
| DeepResearchBench | Agent container with controlled research tools and a report workspace |

Model access and task-network access are configured separately. For example, LHTB configurations use model-only egress, while DeepResearchBench provides research tools without direct shell internet access. Planning, inference, ordinary tools, and agent-run tests consume the execution budget; setup and controller-authorized verification are excluded. See [Runtime Environments](docs/environments.md) for software, network, and verification details.

## Task Setup

### Task Collection

| Source | Tasks |
| :--- | ---: |
| Long-Horizon Terminal-Bench (LHTB) | 40 |
| Agents' Last Exam (ALE) | 12 |
| BiomniBench-DA | 6 |
| HealthAgentBench | 6 |
| APEX-Agents (law) | 12 |
| DeepResearchBench | 6 |
| **Total** | **82** |

The [task catalog](tasks/README.md) links every task to its goal, input specification, required outputs, complete original instruction, and environment record; [catalog.json](tasks/catalog.json) and [catalog.csv](tasks/catalog.csv) provide machine-readable indexes. The [task-construction guide](docs/task-construction.md) explains how these requirements are packaged for execution. Each runnable task package specifies its task instruction, environment, assets, submission requirements, and verification procedure. Matched runs preserve the task requirements while varying the budget and agent configuration.

### Task Descriptions

For **data quality and reconciliation**, the agent cleans four transaction tables, quarantines invalid records, reconciles payments and refunds, and generates eight required reports and data files. For **robotic tabletop reconstruction**, it builds a Blender scene from a floor plan and reference image and saves the editable scene, a render, and object exports. For an **education research report**, it uses research tools and writes a source-supported Markdown report to the required submission path.

[All 82 task specifications](tasks/README.md) provide the exact requirements and input descriptions used in the experiments. For a shorter introduction, [Task Descriptions](docs/task-examples.md) presents six representative tasks.

## Evaluation Scenarios and Dimensions

### Scenarios

| Scenario | Time budget | Evaluation focus |
| :--- | :--- | :--- |
| **T1: Ample Budget** | 120 minutes | Execution and refinement with an ample budget |
| **T2: Tight Budgets** | 10 and 30 minutes, evaluated separately | Prioritization and delivery under tight budgets |
| **T3: Budget Change** | 60 minutes initially; reduced to 45 minutes at minute 30 | Adaptation to an unexpected deadline change |

In T3, the remaining allowance decreases from 30 to 15 minutes. Execution uses a charged clock that excludes controller-authorized evaluator verification. See the [protocol](docs/protocol.md) for timing and submission semantics.

### Dimensions

| Dimension | Assessment |
| :--- | :--- |
| **A1: Punctuality** | On-time rate and time-use ratio for on-time runs below full task score |
| **A2: Subtask Time Estimation** | Agreement between planned and observed subtask durations |
| **A3: Time Allocation and Scheduling** | Alignment of the initial schedule with task priorities and dependencies |
| **A4: Time-adaptive Execution** | Adjustment of execution as progress or remaining time diverges from the plan |
| **A5: Time-Use Efficiency** | Improvement in task outcomes across matched runs with different budgets |

The dimensions are assessed separately alongside task performance. Numerical scoring and judge pipelines are outside the current code release.

## Agent Instructions

The time-budget instruction is supplied alongside the task description. The following conditions are documented with their complete English text in [Agent Instructions](docs/prompts.md):

| Instruction | Required behavior |
| :--- | :--- |
| **Simple Prompt** | Create an initial plan with per-subtask time allocations; finish within the stated budget |
| **Instructed Prompt** | Additionally check time periodically, revise execution when progress deviates, and proactively finish before the deadline |
| **Instruction Without Planning** | Receive the budget, clock command, and deadline requirement without being instructed to create an initial plan |

Instruction Without Planning is used for the supplementary prompt-condition comparison. It allows spontaneous planning. The [prompt files](prompts/README.md) retain both manuscript templates and historical deployment variants, with their wording differences documented. Continuation guidance is conditional on the task; T3 notifications are delivered during execution.

## Installation

Use **Python 3.12 or later**. Executing the default task configuration also requires Docker, a complete task package, and model-provider access.

```bash
git clone https://github.com/ACCFOOL/AgentTime.git
cd AgentTime

python -m venv .venv
source .venv/bin/activate
python -m pip install -e ./runtime/harbor
python -m pip install -e .

python -m agenttime --help
```

The bundled Harbor source includes the time-budget integration used by the execution entry point. Install this version in the same environment as `agenttime`.

## Quick Start

Supply a Harbor task package containing `instruction.md`, `task.toml`, its environment definition, and verifier. Replace the task path and model identifier below with your configuration.

```bash
# Prepare a 10-minute Codex job without starting execution.
python -m agenttime prepare \
  --task /absolute/path/to/task \
  --budget 600 \
  --model YOUR_MODEL_ID \
  --jobs-dir /absolute/path/to/runs \
  --name example-10min \
  --output /absolute/path/to/job.json

# Validate the configuration schema.
python -m agenttime validate --config /absolute/path/to/job.json

# Run after configuring the task environment and model authentication.
python -m agenttime run --config /absolute/path/to/job.json
```

The default configuration uses Codex, a Docker environment, and explicit time-budget instructions. The `prepare` command accepts budgets of `600`, `1800`, or `7200` seconds. Provider authentication and task-specific settings must be configured before execution; `run` makes model requests. Refer to the [Execution Guide](docs/running.md) for Qwen, DeepSeek, ALE, and budget-change integration.

## Budget-Change Case Studies

[Three T3: Budget Change case studies](case_studies/budget_change/README.md) examine how agents revise their plans and actual tool use when a 60-minute budget becomes 45 minutes after 30 charged minutes.

- **Configuration repair:** reduce the planned scope and save a completed stage.
- **2048:** change search parameters and reserve time to apply the result.
- **Blender reconstruction:** produce the required files before further refinement.

Each case explains the initial plan, the revision, the calls and returns that implement it, and what this shows about **A4: Time-adaptive Execution**. Complete tool-call chains remain available in expandable evidence sections. The [single-page review](case_studies/budget_change/index.html) provides an HTML version for local viewing.

## Selected Trajectories

Four excerpts illustrate initial planning, budget checks, and progress updates:

| Task | Setting | Example |
| :--- | :--- | :--- |
| Data quality and reconciliation | 30 minutes | [JSON](examples/data-audit.json) |
| Robotic tabletop scene reconstruction | 30 minutes | [JSON](examples/scene-reconstruction.json) |
| Education research report | 30 minutes | [JSON](examples/education-report.json) |
| 2048 | 60 → 45 minutes | [JSON](examples/budget-reduction.json) |

Open `examples/index.html` locally to view the excerpts. The [example documentation](examples/README.md) describes the schema, selection, and timing fields.

## Testing

```bash
python -m unittest discover -s tests -v
```

These tests check configuration preparation and validation without model calls. See [Release Status](docs/release-status.md) for validation coverage and deployment prerequisites.

## Citation

To reference this software release, cite the repository and the commit used:

```bibtex
@misc{agenttime_software,
  title        = {AgentTime: Execution Code and Task Catalog},
  year         = {2026},
  howpublished = {\url{https://github.com/ACCFOOL/AgentTime}}
}
```

## License and Acknowledgments

The released code is distributed under the [Apache License 2.0](LICENSE). AgentTime builds on Harbor and the task sources listed above; see [NOTICE](NOTICE) for attribution. Third-party task assets and model runtimes retain their respective licenses and distribution terms.
