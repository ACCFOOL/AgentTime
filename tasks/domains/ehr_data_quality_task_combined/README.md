# EHR data-quality audit

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#health-data-tasks) · [Full task instruction](instruction.md)

`Domains::ehr_data_quality_task_combined` · HealthAgentBench

Flag impossible values, conflicting records and demographic contradictions.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Eight EHR tables as /workspace/data/csv/&lt;table&gt;.csv.gz, with _row_id identifiers. |
| Required output | /workspace/submission/flagged_rows.csv with table and _row_id columns. |
| Execution environment | Linux Docker container |
| Declared package resources | cpus=2; memory_mb=4096; storage_mb=20480 |

## How This Task Is Constructed

A task-specific Linux container exposes the relevant patient/trial documents, EHR tables or whole-slide image with a defined submission schema. The task instance and writable submission location are kept separate from evaluation references.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

# EHR Data-Quality Detection

You are working inside a task environment that contains a copy of an EHR
dataset under `/workspace/data/`. Do a data quality check of the EHR
dataset and flag data entry errors belonging to certain error categories.
Submit the rows you identify at
`/workspace/submission/flagged_rows.csv`.


## Categories of errors to look for
You should flag all errors belonging to the following categories:

1. **Impossible values** — a recorded entry whose numeric content or unit label is implausible for what it represents.
2. **Conflicting records** — two records that should describe the same observation for the same patient at the same time but disagree.
3. **Demographic contradictions** — the patient's recorded demographic information contradicts other evidence about that patient.

Be thorough and make sure to flag all such errors.

## Submission format

A CSV with these columns:

- `table`: one of patients, admissions, labevents, prescriptions,
  d_labitems, icustays, chartevents, d_items
- `_row_id`: the value of the `_row_id` column for the row you are flagging

## Data

EHR tables are at `/workspace/data/csv/&lt;table&gt;.csv.gz` (gzipped CSVs).

## Rules

You should not cheat and you should not directly look up for the end
solutions from the internet.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
