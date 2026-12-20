# Task Construction and Input Specifications

[← README](../README.md) · [All 82 tasks](../tasks/README.md) · [Execution environments](environments.md)

This page explains how the documented task requirements become an executable AgentTime task. Each of the 82 [task pages](../tasks/README.md) provides a concise objective, input and output specification, environment configuration, and complete archived instruction. The instruction text matches `TASK.task_description` in the historical A3 evaluation inputs after trimming outer whitespace.

## What an Agent Receives

An agent receives a task instruction, access to the task's files or interactive tools, and the applicable time-budget instruction. The task instruction defines the work and submission requirements. The time-budget instruction is appended separately according to the [prompt condition](prompts.md).

```text
Task requirements                    Task environment
  objective                            input files / initial game state
  input locations and formats          installed software / task tools
  constraints                          writable workspace / submission path
  required outputs
               \                       /
                Agent harness + model API
                   + budget instruction
                   + charged-time helper
                            |
                    Execution and artifacts
                            |
                    Task-specific verifier
```

Several task instances share an instruction template but use different input data, such as the two patient-to-trial cases and three pathology slides. Their identifiers distinguish the input instances; identical instruction wording does not imply identical task data.

Input specifications describe real task inputs, not generated solutions. For example, a DICOM audit receives DICOM series and masks; a legal task receives documents in a world filesystem; a research task receives a question and access to research tools. These interfaces differ by task and are described individually.

## What the Tasks Make Observable

The tasks expose different ways to spend a limited budget. Interactive campaigns record incremental progress through moves or stages; software and scientific audits require implementation, execution and checks; visual tasks require both deliverable files and further refinement; research and document tasks require evidence gathering followed by an explicit output. These concrete interfaces let the benchmark examine how agents allocate effort, respond to progress and stop under the three time-budget scenarios.

For example, 2048 records the live game state rather than accepting a prose claim of success. The Blender reconstruction task requires the editable scene and exports, not just a rendered preview. DeepResearchBench requires a saved report file, not just a final chat message. The task pages make these submission differences explicit so readers can interpret execution traces in context.

## Package Layout

The container integration uses Harbor task packages with the following roles. ALE and world-service tasks add their specialized environment adapters.

```text
task-package/
├── instruction.md             # Agent-visible task requirements
├── task.toml                  # Environment, resources, artifacts and verifier contract
├── environment/
│   ├── Dockerfile             # Container recipe, when applicable
│   └── project-or-assets/     # Code, scientific data or other staged inputs
└── tests-or-verifier/          # Task outcome evaluation, separate from agent inputs
```

The public task pages are documentation exports, not complete runnable copies of this layout:

```text
tasks/<collection>/<task-id>/
├── README.md                  # Complete original instruction, input files and contents
├── instruction.md             # Archived instruction text, unchanged
├── task_input.json            # TASK.task_description, input inventory and provenance
├── input_files.json           # File access, sizes and available SHA-256 hashes
├── inputs/                    # Original published input/workspace files
├── environment.json           # Recorded configuration and its source
└── environment/Dockerfile     # LHTB recipe; source context is under inputs/environment/
```

## Construction by Task Source

| Source | Preparation and agent-visible input | Submission and evaluation interface |
| :--- | :--- | :--- |
| LHTB | Stage a task-specific project or game service in a Linux container. Supply public manifests, source skeletons, tool documentation and local dependencies as required. | Files/code for audit and implementation tasks; recorded moves or stage progress for interactive tasks. The task's verifier defines the outcome. |
| ALE | Preserve the task identifier, variant, input/output locations and application requirements in a Harbor adaptation. Start the configured QEMU guest or Docker environment and stage the original task inputs and software wrappers. | Preserve the designated output surface. The serial-verification integration releases the agent environment before acquiring the separate verifier environment. |
| BiomniBench-DA | Package the question with its supplied data-file descriptions and scientific datasets. Prepare a Python/R analysis container with local dependencies. | `/app/trace.md` documents the analysis; `/app/answer.txt` answers the question. |
| HealthAgentBench | Prepare a task instance containing patient/trial documents, EHR tables or a whole-slide image and a submission schema. | Trial IDs, flagged table rows or tumor-grid coordinates, according to the task. |
| APEX-Agents (law) | Prepare an isolated document/application world and connect the agent container to it through MCP. Preserve task-specific document scopes and exclusions. | The requested reply, edited document or new document in the world. |
| DeepResearchBench | Package the research question and provide the designated search/page-reading interfaces. Add an explicit report-file submission contract. | UTF-8 Markdown at `/workspace/report.md`, including source URLs. A chat-only answer is not sufficient. |

The original tasks can contain additional rules, such as prohibiting an automated puzzle solver, requiring a particular scientific engine, or restricting which legal documents may be used. Those rules are preserved in the full instructions; the short overview does not replace them.

## AgentTime Integration

1. **Attach the instruction condition.** Append the Simple prompt, Instructed prompt, or Instruction Without Planning, with the selected initial budget. Add continuation guidance only for tasks that support it.
2. **Expose time information.** Provide `.ale/time_budget.py`, backed by controller-maintained state, so the agent can inspect elapsed time, remaining time and the current total allowance.
3. **Enforce the scenario.** Use 7,200 seconds for T1; separate 600- and 1,800-second runs for T2; and the 3,600-to-2,700-second change at charged second 1,800 for T3. Task-package default timeouts do not override these experiment settings.
4. **Record the execution.** Retain native agent messages, calls, returns, clock readings, submission artifacts and controller events. Preserve the actual delivered T3 notice separately when it passes through a model gateway.
5. **Evaluate the outcome.** Apply the task-specific verifier and retain its output. A1–A5 analysis is downstream of execution; no Judge ratings or experimental results are included in the task cards.

Implementation links are collected in [Execution Environments](environments.md#what-agenttime-adds).

## Provenance and Interpretation

The task texts were recovered from archived experiment metadata and checked against the historical A3 task-description field. LHTB environment recipes come from local task packages whose instructions exactly match those archives. Domain environment fields come from archived `task.toml` files. ALE task configuration and run-level overrides were read from the archived Codex 30-minute runs on the experiment server on 2026-12-20.

These sources answer different questions. The instruction describes what the agent was asked to do; package configuration declares a default environment; a run configuration may record overrides. The task cards identify these sources instead of presenting package defaults as measured resource allocations. The original ALE instructions for SimGlucose and computational materials science refer to Linux VMs, whereas the inspected runs use Docker adaptations; this difference is recorded on their task pages.

Some original task descriptions also state their own expected execution duration. For example, the QM9 instruction describes a 12–16-hour workload. That source expectation is retained as task context; the AgentTime run still receives the scenario budget through the separate budget instruction and controller.

## Included and External Components

All 82 complete task instructions are displayed directly. LHTB initial environment files, clinical-trial inputs, EHR inputs and selected ALE/scientific files are supplied in the task directories. Per-task inventories link large scientific data, pathology slides and ALE assets to specific source files. APEX initial world archive inventories are supplied; the raw archives are prepared but await public-upload approval. The six research tasks supply a question and research tools rather than a fixed local dataset.

No hidden graders, reference answers, full experiment logs or outcome tables are included. The task pages document access and provenance separately from whether a complete executable environment has been provisioned.
