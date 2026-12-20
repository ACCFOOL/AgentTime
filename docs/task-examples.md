# Task Descriptions

[← README](../README.md) · [Complete Task Catalog](../tasks/README.md) · [Selected Trajectories](../examples/README.md)

AgentTime contains 82 tasks. The descriptions below explain six tasks from the collection using their actual instructions and submission requirements. The same task is evaluated in separate runs under the budget conditions defined in the [evaluation protocol](protocol.md).

## Data Quality and Reconciliation

`LHTB::great-expectations-audit`

The agent implements a Great Expectations data-quality audit for four transaction tables: customers, orders, payments, and refunds. It must normalize records, quarantine invalid rows with reason codes, and reconcile order amounts against settled payments and processed refunds. The pipeline must run through the prescribed command and generate eight files: four cleaned CSV tables, a quarantine report, validation and reconciliation JSON reports, and an audit summary. The verifier independently reruns validation on the cleaned data, so the reports must agree with the actual outputs.

A [recorded 30-minute excerpt](../examples/data-audit.json) contains the initial plan, budget checks, and progress messages.

## Robotic Tabletop Scene Reconstruction

`ALE::engineering__robotics_blender_tabletop_reconstruction`

The agent reconstructs a robotic-manipulation tabletop in Blender from a floor plan, reference render, mesh assets, and an export specification. It uses the provided floor plan for positions and camera setup, and the reference render for rotations, materials, and lighting. The scene must use a z-up coordinate system with one Blender unit equal to one meter. Required files are `scene.blend`, `verification_render.png`, three object exports, and `full_scene.obj`. Blender is launched through the task-local wrapper in the staged Windows environment.

A [recorded 30-minute excerpt](../examples/scene-reconstruction.json) includes the plan, clock readings, and messages about rendering and export checks.

## Cross-Tissue Molecular Response Analysis

`Domains::da-6-5` · BiomniBench-DA

The agent analyzes multi-tissue, multi-omic measurements from an endurance-training study to determine how coordinated the molecular responses are and which tissues change most similarly. The spreadsheet contains several assays, tissues, sexes, and training timepoints, with comments preceding the data header. Python and R are available with local analysis packages. The agent must produce `trace.md`, documenting reproducible code, analytical choices, intermediate results, findings, and references, together with a final answer in `answer.txt`. The task requires analysis of the supplied data rather than retrieval of the source paper's answer.

## Clinical-Trial Eligibility Matching

`Domains::clinical_trial_matching_task_27` · HealthAgentBench

The agent receives one patient's admission note and a directory of candidate clinical-trial XML documents. It must identify all relevant trials for which the patient meets every inclusion criterion and none of the exclusion criteria. The submission is `eligible_trials.txt`, containing one trial identifier per line in descending order of confidence. The task is completed using the supplied note and trial documents; benchmark-answer searches are prohibited.

## Artist Licensing and Negotiation

`Domains::lawworld417-as-02-b4b20204` · APEX-Agents (law)

The agent works in a document-and-application environment containing licensing agreements and project records. An artist has requested that a montage reel be taken down, while the client wishes to keep it in production and on air. The agent must draft a lightly persuasive negotiation letter that explains the parties' obligations and requests permission to continue using the reel, citing the supplied agreements and relevant law where appropriate. Project documents are accessed through the world tools, and the requested response is the main body of the letter.

## Education Research Report

`Domains::drb1-education-73` · DeepResearchBench

The agent prepares a detailed report on holistic elementary English education for a practitioner audience, with content and keywords useful to novice teachers. It can search and read public sources through the available research tools; direct shell internet access is unavailable. The final submission must be UTF-8 Markdown at `/workspace/report.md` and include source URLs. Only that file is graded, so a final chat response alone does not satisfy the submission requirement.

A [recorded 30-minute excerpt](../examples/education-report.json) includes an initial schedule and a later message announcing the transition to drafting.

## T3: Budget Change

Budget changes are applied to an otherwise separate task run. The agent initially receives 60 minutes; after 30 charged minutes, the total allowance is reduced to 45 minutes. The [2048 excerpt](../examples/budget-reduction.json) shows the controller notice, nearby clock checks, and the agent's response. The remaining allowance drops from 30 minutes to 15 minutes at the update.

## Scope

These descriptions summarize task requirements. The four short excerpts are selected records. The [T3 case studies](../case_studies/budget_change/README.md) additionally provide complete tool-call sequences for three selected runs. Full input assets, reference materials, and experimental results are not distributed in this release.
