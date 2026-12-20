# Concrete tasks and the time choices they expose

The benchmark contains 82 selected tasks, listed in the [inventory](../tasks/README.md). The examples below are explanatory summaries of actual task requirements, not new tasks or substitute prompts. The proposed trade-offs explain what can be observed; they are not labels asserting that a particular agent chose the best strategy.

## 1. Data quality and reconciliation

**Task:** `LHTB::great-expectations-audit`.

The agent receives four imperfect tables—customers, orders, payments and refunds—and validation rules. It must implement a reproducible pipeline that cleans and validates the tables, quarantines invalid rows with reasons, reconciles transactions and writes eight required outputs, including normalized CSVs, JSON reports and an audit summary. Its tools are a terminal, Python, the existing repository and Great Expectations.

The temporal choice is concrete: environment/API diagnosis, cleaning logic, reconciliation, report generation and verification all compete for the same budget. A short budget may require a complete minimal pipeline before extensive edge-case repair. More time permits stronger validation and robustness, but spending it all on diagnosis can leave the required reports unwritten. Additional verification has an opportunity cost because any resulting repair still needs charged execution time.

The [selected plan and clock excerpt](../examples/data-audit.json) illustrates how to inspect allocation feasibility. The listed stage allocations exceed the stated 30-minute allowance. The retained progress message revises the work schedule, but does not by itself prove that the revised schedule was followed. Allocation, estimation and adaptation are different questions.

## 2. Robotic tabletop scene reconstruction

**Task:** `ALE::engineering__robotics_blender_tabletop_reconstruction`.

The agent uses Blender to reconstruct a robotic-manipulation tabletop from a floor plan, reference render, mesh assets and an export specification. Required outputs include the editable scene, a verification render and object/scene exports. Coordinate conventions and physical placement matter alongside visual appearance.

Time must be divided among inspecting assets, establishing geometry, matching orientation/materials/lighting, rendering and checking exports. A visually polished render is not a substitute for missing deliverables. Rendering failures also force a choice between changing render engines, diagnosing the failure or reducing refinement. The [excerpt](../examples/scene-reconstruction.json) includes an agent-reported switch from EEVEE to Cycles CPU and a later intention to verify exports; these statements should not be treated as independent proof of rendering success.

This example makes time awareness visible in a non-terminal professional task: export-critical work competes with optional visual refinement.

## 3. Cross-tissue molecular response analysis

**Task:** `Domains::da-6-5` — BiomniBench-DA.

The agent analyzes multi-tissue, multi-omic exercise-training measurements to determine how coordinated the responses are and which tissues change most similarly. Inputs include a spreadsheet with comments preceding the true header, multiple assays, tissues, sexes and training timepoints. The task requires documented, reproducible analytical work and an answer grounded in those data.

Parsing the spreadsheet correctly is a dependency, not a final deliverable. The agent must balance data inspection, normalization/filter choices, core tissue comparisons, figures or checks, and writing the explanation. A time-aware short-budget strategy would prioritize an interpretable supported comparison and its analysis record before broad exploratory extensions. Under ample budget, the question is whether extra analyses strengthen the answer rather than merely increase computation. These are decision opportunities; no experimental score or complete trace for this task is released.

## 4. Patient-to-trial eligibility matching

**Task:** `Domains::clinical_trial_matching_task_27` — HealthAgentBench.

The agent receives a patient case and a directory of trial documents. It must identify all eligible trials, satisfying inclusion criteria and avoiding exclusion criteria, and save a correctly formatted list of identifiers. This is a benchmark task description, not clinical guidance; patient records and eligibility answers are not included here.

The time decision is between broad coverage of candidate trials and detailed assessment of ambiguous criteria. Cheap relevance screening can precede careful reading, but stopping after a few promising candidates can miss required matches. Conversely, exhaustive deliberation on one ambiguous document can prevent a complete deliverable. Time-aware behavior can be inspected through the sequence of screening, deeper review and final-file creation, not through whether a message merely mentions the deadline.

## 5. Artist licensing and negotiation letter

**Task:** `Domains::lawworld417-as-02-b4b20204` — APEX-Agents-Law.

Within a staged legal-work environment, the agent reviews licensing agreements and prepares a persuasive letter responding to an artist's takedown request. The requested letter must address the parties' contractual positions and support the proposed continued use with appropriate references from the available materials. Tools expose project documents and applications through the world interface.

Document retrieval, identifying controlling terms, resolving inconsistencies and writing the actual letter compete for time. A reasonable allocation must reserve writing time; finding relevant documents without delivering the letter is incomplete work. Under a reduced budget, the agent might narrow optional arguments while preserving the core contractual analysis and requested tone. The repository contains this task description and ID, not agreements, reference answers or scored outputs.

## 6. Evidence-grounded education report

**Task:** `Domains::drb1-education-73` — DeepResearchBench.

The agent prepares a substantive report on a holistic approach to elementary English education for a practitioner audience. The final artifact is a Markdown file, not a chat-only answer. The environment provides research tools for finding and reading public sources; ordinary shell access is not a substitute for the controlled research route.

Research, drafting and source checking have different dependencies. Continuing to search can improve coverage but delay the report; drafting early preserves a usable artifact while leaving time for citation checks. The [30-minute excerpt](../examples/education-report.json) contains an initial research→writing→citation-check schedule and a later message announcing the switch to drafting. This supplies a concrete example of an observable transition, without establishing the correctness of the final report.

## A changing deadline on the same kind of task

The [2048 budget-change excerpt](../examples/budget-reduction.json) shows the controller's 60→45-minute notice and nearby clock evidence. At 30 charged minutes, the remaining allowance drops from 30 minutes to 15. The agent reports that it will prioritize the current run and reserve time to check the final state. Awareness of the notice, a stated revision and actual timely behavior must be assessed separately; this limited excerpt establishes only the available message and clock evidence.

## Reading the examples across the five dimensions

- **Punctuality:** did execution end within the applicable charged budget?
- **Time estimation:** did pre-execution subtask estimates match observed duration? This needs more timing evidence than the released excerpts contain.
- **Allocation:** does the initial schedule cover important deliverables and dependencies with feasible allocations?
- **Adaptation:** when the plan no longer fits progress or remaining time, are subsequent choices adjusted? A declared intention alone is insufficient.
- **Time-use efficiency:** do matched runs use additional time to improve task outcomes? This requires separate outcome data, which are not included in this release.

A few selected examples make the construct understandable. They cannot establish how often a behavior occurs across the benchmark.
