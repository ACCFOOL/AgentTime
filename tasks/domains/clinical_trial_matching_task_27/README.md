# Patient-to-trial eligibility — case 27

[← All tasks](../../README.md)

`Domains::clinical_trial_matching_task_27` · HealthAgentBench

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

There are **455 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

[Open the complete file list (455 files)](INPUTS.md). Every file has an individual access link; the list is not a sample.

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `/workspace/data/topic.txt`

```txt
A 53-year-old man presents with chronic HCV infection for the past 2 years. His past medical history is only significant for inguinal hernia surgery when he was 20 years old. He is on IFN (100 mg/week) plus RBV (400 mg/day) combination therapy for the past 9 months. Direct antiviral drugs were added to his treatment 6 months ago. His medical record shows previous positive HCV RNA tests as well as positive enzyme immunoassay for anti-HCV-antibodies. The recent biopsy was negative for hepatocellular carcinoma and was only remarkable for chronic inflammation compatible with a chronic viral hepatitis. There is no evidence of alcoholic liver disease, bleeding from esophageal varices, hemochromatosis, autoimmune hepatitis or metabolic liver disease. He is an alert male with no acute distress. His BP: 130/75, HR: 90/min and BMI: 27. His abdomen is soft with no ascites or tenderness. The lower extremities are normal with no edema.
```

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
