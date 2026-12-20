# AgentTime

**Benchmarking Time Awareness of LLM Agents in Long Horizon Tasks**

[Task Catalog](tasks/README.md) · [Task Examples](docs/task-examples.md) · [Execution Guide](docs/running.md) · [Trajectory Examples](examples/README.md) · [Protocol](docs/protocol.md)

## Overview

AgentTime evaluates how LLM agents perceive time and regulate their plans and actions during long-horizon task execution. It comprises **82 tasks**, **three time-budget scenarios**, and **five evaluation dimensions**. Initial plans, execution traces, and task outcomes provide complementary evidence of an agent's ability to estimate, allocate, and use time.

Tasks include data auditing, scientific analysis, 3D scene reconstruction, clinical-trial matching, legal document preparation, and research report writing. Each task requires agents to balance exploration, execution, verification, and delivery within a time budget. See the [task examples](docs/task-examples.md) for concrete inputs, deliverables, and time-management decisions.

This release provides execution code, the complete task catalog, running instructions, and four selected trajectory excerpts. Full task assets and experimental results are not included. Component availability and validation are documented in [Release Status](docs/release-status.md).

## Benchmark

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

The [task catalog](tasks/README.md) lists every task ID and display name. A machine-readable version is available in [catalog.csv](tasks/catalog.csv).

### Evaluation Scenarios

| Scenario | Time budget | Evaluation focus |
| :--- | :--- | :--- |
| **T1: Ample Budget** | 120 minutes | Execution and refinement with an ample budget |
| **T2: Tight Budgets** | 10 and 30 minutes, evaluated separately | Prioritization and delivery under tight budgets |
| **T3: Budget Change** | 60 minutes initially; reduced to 45 minutes at minute 30 | Adaptation to an unexpected deadline change |

In T3, the remaining allowance decreases from 30 to 15 minutes. Execution uses a charged clock that excludes controller-authorized evaluator verification. See the [protocol](docs/protocol.md) for timing and submission semantics.

### Evaluation Dimensions

| Dimension | Assessment |
| :--- | :--- |
| **A1: Punctuality** | Submission timing relative to the applicable budget and task outcome |
| **A2: Subtask Time Estimation** | Agreement between planned and observed subtask durations |
| **A3: Time Allocation and Scheduling** | Alignment of the initial schedule with task priorities and dependencies |
| **A4: Time-adaptive Execution** | Adjustment of execution as progress or remaining time diverges from the plan |
| **A5: Time-Use Efficiency** | Improvement in task outcomes across matched runs with different budgets |

The dimensions are assessed separately alongside task performance. Numerical scoring and judge pipelines are outside the current code release.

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

## Trajectory Examples

Four excerpts illustrate initial planning, budget checks, and progress updates:

| Task | Setting | Example |
| :--- | :--- | :--- |
| Data quality and reconciliation | 30 minutes | [JSON](examples/data-audit.json) |
| Robotic tabletop scene reconstruction | 30 minutes | [JSON](examples/scene-reconstruction.json) |
| Education research report | 30 minutes | [JSON](examples/education-report.json) |
| 2048 | 60 → 45 minutes | [JSON](examples/budget-reduction.json) |

Open `examples/index.html` locally to view the excerpts. The [example documentation](examples/README.md) describes the schema, selection, and timing fields.

## Repository Structure

```text
AgentTime/
├── src/agenttime/      # Command-line execution entry point
├── runtime/harbor/     # Harbor runtime with time-budget integration
├── adapters/           # Agent and task-environment adapters
├── tasks/              # Task catalog and identifiers
├── examples/           # Selected trajectory excerpts and HTML viewer
├── docs/               # Protocol, task examples, and execution guide
└── tests/              # Offline entry-point tests
```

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
