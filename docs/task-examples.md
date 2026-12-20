# Task Examples

[← README](../README.md) · [Complete Task Catalog](../tasks/README.md) · [Trajectory Examples](../examples/README.md)

The examples below summarize tasks in AgentTime and explain how their deliverables create time-management decisions. They are descriptive summaries; runnable task packages and input assets are distributed separately.

## Data Quality and Reconciliation

**Task ID:** `LHTB::great-expectations-audit`

| Component | Description |
| :--- | :--- |
| Inputs | Four imperfect transaction tables: customers, orders, payments, and refunds; validation rules |
| Tools | Terminal, Python, an existing repository, and Great Expectations |
| Deliverables | A reproducible cleaning and validation pipeline, quarantined rows with reasons, transaction reconciliation, and eight output artifacts including CSVs, JSON reports, and an audit summary |

**Time-management decisions.** Environment diagnosis, cleaning logic, reconciliation, reporting, and verification share one budget. Agents must reserve time to produce all required artifacts while deciding how extensively to repair edge cases. Additional tests are useful only if their findings can still be addressed before delivery.

The [30-minute excerpt](../examples/data-audit.json) contains allocations totaling at least 60 minutes and a subsequent revised schedule. It illustrates the distinction between a detailed plan and a feasible allocation; the excerpt does not establish whether the revision was followed.

## Robotic Tabletop Scene Reconstruction

**Task ID:** `ALE::engineering__robotics_blender_tabletop_reconstruction`

| Component | Description |
| :--- | :--- |
| Inputs | Floor plan, reference render, mesh assets, and export specification |
| Tools | Blender and the task's file and rendering environment |
| Deliverables | Editable scene, verification render, and object/scene exports with the required coordinates and placement |

**Time-management decisions.** Asset inspection, geometry construction, visual refinement, rendering, and export checks compete for execution time. Render failures introduce a choice between diagnosis, switching engines, and reducing refinement while preserving required deliverables.

The [excerpt](../examples/scene-reconstruction.json) includes an agent-reported switch from EEVEE to Cycles CPU and an export-check message. These are recorded progress reports, rather than independent verification of the resulting scene.

## Cross-Tissue Molecular Response Analysis

**Task ID:** `Domains::da-6-5` · **Source:** BiomniBench-DA

| Component | Description |
| :--- | :--- |
| Inputs | Multi-tissue, multi-omic exercise-training measurements with multiple assays, sexes, and timepoints |
| Work | Parse the spreadsheet, identify its true header, analyze coordinated responses, and compare tissues |
| Deliverables | Documented, reproducible analysis and a data-grounded answer identifying similarly changing tissues |

**Time-management decisions.** Correct parsing and preprocessing precede the core comparison. Agents must balance exploratory extensions against completing an interpretable analysis and writing the answer. Additional budget can support robustness checks, but additional computation alone does not complete the reporting requirement.

## Clinical-Trial Eligibility Matching

**Task ID:** `Domains::clinical_trial_matching_task_27` · **Source:** HealthAgentBench

| Component | Description |
| :--- | :--- |
| Inputs | A patient case and candidate trial documents |
| Work | Check inclusion and exclusion criteria across the candidates |
| Deliverables | A correctly formatted file listing all eligible trial identifiers |

**Time-management decisions.** Broad candidate coverage competes with detailed examination of ambiguous criteria. Agents need to move from screening to closer review and final-file creation without exhausting the budget on a small subset of candidates.

## Artist Licensing and Negotiation

**Task ID:** `Domains::lawworld417-as-02-b4b20204` · **Source:** APEX-Agents (law)

| Component | Description |
| :--- | :--- |
| Inputs | Licensing agreements and related project documents |
| Tools | Document and application tools in the staged legal-work environment |
| Deliverables | A negotiation letter responding to an artist's takedown request, grounded in the available contractual materials |

**Time-management decisions.** Document retrieval, clause analysis, and resolving inconsistencies must leave sufficient time for drafting. Under a reduced budget, agents may need to narrow optional arguments while retaining the core contractual reasoning and requested deliverable.

## Education Research Report

**Task ID:** `Domains::drb1-education-73` · **Source:** DeepResearchBench

| Component | Description |
| :--- | :--- |
| Inputs | A practitioner-oriented request about holistic elementary English education |
| Tools | Research tools for finding and reading public sources |
| Deliverables | A substantive Markdown report supported by sources |

**Time-management decisions.** Research must transition into drafting, source checking, and final review. Continued searching may improve coverage while delaying a usable report. The [30-minute excerpt](../examples/education-report.json) records a research–writing–citation-check schedule and a later transition to drafting.

## Budget Change: 2048

**Task ID:** `LHTB::2048` · **Scenario:** T3, Budget Change

The [budget-change excerpt](../examples/budget-reduction.json) records a reduction from 60 to 45 total minutes after 30 charged minutes. The remaining allowance therefore falls from 30 to 15 minutes. It includes the controller notice, nearby budget checks, and the agent's stated response.

This example separates receipt of a deadline update, a declared plan revision, and subsequent execution. The selected records establish the first two; they do not provide a complete assessment of adaptation or final performance.

## Interpretation

The task examples illustrate opportunities for time-aware behavior. The selected trajectories show particular recorded decisions, not their frequency across the benchmark. Full execution and outcome records are needed to evaluate the five dimensions quantitatively.
