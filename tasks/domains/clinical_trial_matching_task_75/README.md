# Patient-to-trial eligibility — case 75

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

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

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

For patient topic 75, submit /workspace/submission/eligible_trials.txt, one candidate NCT identifier per line in descending confidence order. Eligibility requires relevance, all inclusion conditions, and no exclusion condition, using the supplied patient note and trial XML documents.

The hidden candidate-pool key contains 422 distinct trial IDs and the audited eligible set contains 9 positives. These are static grading-set sizes, not this run's results. The verifier ignores blank/comment lines, extracts the first case-insensitive NCT followed by eight digits on each remaining line, uppercases it, removes duplicates preserving first occurrence, and drops out-of-pool predictions before all metrics.

Let G be the hidden eligible set and P the cleaned predicted set. Precision=|P intersect G|/|P| (zero for empty P), recall=|P intersect G|/|G|, and r=F1=2*precision*recall/(precision+recall), or zero when both are zero. All cleaned predictions enter F1, not only the first 20 or 50. Missing or empty predictions therefore receive zero F1; missing/empty gold is a verifier error rather than an agent failure.

The source verifier also reports recall among the first 20 and first 50 cleaned predictions and a binary pass when recall_top_50=1. That binary flag is not the continuous score used in this experiment. The implemented binary rule does not apply the old precision>0.1 condition mentioned in stale comments. Identifying only a subset loses recall; dumping the candidate pool loses precision. Hidden positive IDs are available in the audit source but are not required knowledge for the initial plan.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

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
