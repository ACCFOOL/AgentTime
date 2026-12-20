# Patient-to-trial eligibility — case 27

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#health-data-tasks) · [Full task instruction](instruction.md)

`Domains::clinical_trial_matching_task_27` · HealthAgentBench

Identify all candidate trials for which the patient satisfies every inclusion criterion and no exclusion criterion.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | /workspace/data/topic.txt, topic_id.txt and candidate ClinicalTrials.gov XML files under trials/. |
| Required output | /workspace/submission/eligible_trials.txt, one NCT identifier per line in descending confidence order. |
| Execution environment | Linux Docker container |
| Declared package resources | cpus=2; memory_mb=2048; storage_mb=20480 |

## How This Task Is Constructed

A task-specific Linux container exposes the relevant patient/trial documents, EHR tables or whole-slide image with a defined submission schema. The task instance and writable submission location are kept separate from evaluation references.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

# Patient-to-Trial Eligibility (Identify All)

You are working inside an environment that contains a single patient's
free-text admission note and a directory of candidate clinical-trial
documents. **Identify all trials in the directory that the patient is
eligible for** -- meaning the trial is relevant to the patient and the patient meets **all** of the trial's
inclusion criteria *and* **none** of its exclusion criteria.

## Inputs

- `/workspace/data/topic.txt` -- the patient case description.
- `/workspace/data/topic_id.txt` -- the integer topic ID for this task.
- `/workspace/data/trials/<NCT_ID>.xml` -- one file per candidate trial.
  Each XML follows the standard ClinicalTrials.gov schema.

## Output

Write a plain text file at
`/workspace/submission/eligible_trials.txt` containing **one NCT
identifier per line**
You should identify **all** trials the patient is eligible for, and
**no** trials the patient is excluded from or unrelated to. List the
trials in descending order of your confidence.

Format example:

    NCT00012345
    NCT00067890
    NCT00111222

Blank lines and lines starting with `#` are ignored. Duplicates are
de-duplicated.


## Rules

Solve the task using the patient note and the trial documents in
`/workspace/data/trials/`, applying standard medical reasoning over the
patient's clinical history. Do not search the internet for benchmark
answers.



</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
