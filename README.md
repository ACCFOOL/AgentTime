# AgentTime

**Benchmarking Time Awareness of LLM Agents in Long Horizon Tasks**

AgentTime evaluates how LLM agents estimate, allocate, and use time while carrying out long-horizon tasks. It comprises **82 tasks**, **three time-budget scenarios**, and **five evaluation dimensions**. Initial plans, execution traces, and task outcomes show how agents respond to deadlines and changes in the time available.

## Explore the Benchmark

| What to inspect | Where to find it |
| :--- | :--- |
| **What does each task require, and how is it scored?** | [All 82 task specifications](tasks/README.md), with original instructions, task-specific scoring criteria, inputs, required outputs, and task environments. |
| **How does an agent respond when its budget changes?** | [Original plans versus revised execution](case_studies/budget_change/comparison.md): seven concrete examples with side-by-side workflows, revised time allocations, retained progress, and full tool-call chains. |
| **How were the experiments executed?** | [Execution environments](docs/environments.md), covering containers and VMs, task software, tools, network access, and time accounting. |

## Tasks and Execution

The task collection draws from LHTB (40 tasks), ALE (12), BiomniBench-DA (6), HealthAgentBench (6), APEX-Agents (law, 12), and DeepResearchBench (6). Tasks require concrete deliverables. For example, an agent reconciles four transaction tables and produces eight reports and data files, reconstructs a Blender scene from a floor plan and reference image, or writes a source-supported research report to a specified submission path.

Experiments run in server-hosted containers and virtual machines, with models accessed through their configured APIs. Harbor coordinates the task environment, agent harness, time-budget controller, and verifier. Model access and task-network access are configured separately. Planning, inference, ordinary tool calls, and agent-run tests consume the execution budget; environment setup and controller-authorized verification are excluded.

The seven budget-change cases make time awareness concrete. In **configuration repair**, the agent reduces its planned scope and saves a completed stage. In **2048**, it changes search parameters and reserves time to apply the result. In **Blender reconstruction**, it produces the required files before further refinement. Each case connects the agent's statements to actual calls and returns, and discusses both the observed adjustment and its limitations. Full evidence is available in expandable sections within each case. Additional **Sudoku** and **OpenROAD** cases show action-level partial-credit choices and restoration of verified work. **QM9** and **data-quality audit** expose constraint violations and continued speculative edits, so adaptation is checked against actual execution rather than inferred from a promise to replan.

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

The dimensions are assessed separately alongside task performance. Task-specific outcome scoring criteria are published on every [task page](tasks/README.md). Executable metric-calculation and Judge pipelines are outside the current code release.

## Agent Instructions

The time-budget instruction is supplied alongside the task description. We compare three instruction conditions:

| Instruction | Required behavior |
| :--- | :--- |
| **Simple Prompt** | Create an initial plan with per-subtask time allocations; finish within the stated budget |
| **Instructed Prompt** | Additionally check time periodically, revise execution when progress deviates, and proactively finish before the deadline |
| **Instruction Without Planning** | Receive the budget, clock command, and deadline requirement without being instructed to create an initial plan |

Instruction Without Planning is used for the supplementary prompt-condition comparison and allows spontaneous planning. [Agent Instructions](docs/prompts.md) provides the complete prompt text and explains the manuscript templates and historical deployment variants.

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

## Running Experiments

The default entry point prepares and runs a fixed-budget Codex job in Docker. It requires a complete Harbor task package and configured model authentication. The [Execution Guide](docs/running.md) covers job preparation, validation, execution, and the additional requirements for Qwen, DeepSeek, ALE, and budget-change deployments.

The code separates the CLI (`src/agenttime/`), execution runtime (`runtime/harbor/`), deployment adapters (`adapters/`), and instruction templates (`prompts/`). The [architecture documentation](docs/architecture.md) describes their responsibilities and interaction.

This release includes execution code, all 82 task specifications and scoring criteria, environment records, selected trajectory excerpts, and the seven detailed case studies. Task pages include original input files or specific source download links; the APEX world archives are pending public upload. Aggregate experimental results and executable metric/Judge pipelines are not included. Complete task packages and deployment dependencies must be configured before running experiments.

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
