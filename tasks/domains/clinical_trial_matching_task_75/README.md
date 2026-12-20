# Patient-to-trial eligibility — case 75

[← All tasks](../../README.md)

`Domains::clinical_trial_matching_task_75` · HealthAgentBench

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

## Provided Inputs

The workspace files below are copied from the original prepared task, before agent execution. These are actual task inputs, not generated examples.

There are **426 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

[Open the complete file list (426 files)](INPUTS.md). Every file has an individual access link; the list is not a sample.

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `/workspace/data/topic.txt`

```txt
The patient is a 55-year-old man who was recently diagnosed with Parkinson's disease. He is complaining of slowness of movement and tremors. His disease is ranked as mild, Hoehn-Yahr Stage I. His past medical history is significant for hypertension and hypercholesterolemia. He lives with his wife. They have three children. He used to be active with gardening before his diagnosis. He complains of shaking and slow movement. He had difficulty entering through a door, as he was frozen and needed guidance to step in. His handwriting is getting smaller. He is offered Levodopa and Trihexyphenidyl. He is an alert and cooperative man who does not have any signs of dementia. He does not smoke or use any illicit drugs.
```

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
