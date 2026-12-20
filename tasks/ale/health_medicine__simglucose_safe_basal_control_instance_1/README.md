# SimGlucose basal controller

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::health_medicine__simglucose_safe_basal_control_instance_1` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are working on a Linux VM to implement a meal-unannounced basal-only glucose controller in SimGlucose.

Visible task files:
- Task brief: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/public/task.md`
- Controller API: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/public/task_api.py`
- Submission format: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/public/submission_format.md`
- Public evaluator: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/public/evaluate_public.py`
- Agent runtime manifest: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/runtime_env/pyproject.toml`
- Agent runtime lockfile: `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/runtime_env/uv.lock`

Write your submission under `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission`.
Required files:
- `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission/controller.py`
- `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission/metadata.json`

Optional supporting files:
- `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission/report.md`
- `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission/assets/...`
- `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/output/submission/training_code/...`

Rules:
- Follow the public observation/action contract exactly.
- The controller must expose either `build_controller()` or `SubmissionController`.
- Use only the staged task files as your source of truth.
- If you need Python dependencies for solving, install them yourself from `/media/user/data/agenthle/health_medicine/simglucose_safe_basal_control_instance_1/base/input/runtime_env`.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Require submission/controller.py and metadata.json, then run hidden private/evaluate_hidden.py to obtain a summary. The verified outer formula is r=clip(T*max(0,1-C/max(N,1))^1.5,0,1), where T=mean_tir_70_180, C=catastrophic_count, and N=episodes.
Missing submission files or failure to obtain a usable hidden evaluation result follows the zero-score path. The pass threshold is 0.10. eligible_for_ranking is reported but is not an additional zero-score switch in the inspected summary scorer.
The generated evaluation package contains 72 hidden episodes, each lasting 24 simulated hours with a 3-minute control interval. These are simulation durations, separate from the agent's execution-time budget. The controller outputs a finite basal action in [0,30] U/min. It must expose build_controller() or SubmissionController, with reset() and act(obs). metadata.json must contain method_name, authoring_strategy, uses_learning (Boolean), external_dependencies (list), and notes.

For each episode, TIR is the fraction of recorded CGM samples in the inclusive range [70,180] mg/dL. T is the equal-weight mean of episode TIRs, rather than pooling all samples across episodes. C counts episodes marked catastrophic: controller build/reset/act errors, a nonfinite or out-of-range action, simulated blood glucose below 40 mg/dL, or native simulator termination. Early-terminated episodes retain their recorded-sample metrics and receive the completion penalty through C; the denominator is the episode count N.

The ranking-eligibility flag requires zero catastrophic episodes, mean time below 54 mg/dL <=0.01, and mean time below 70 mg/dL <=0.04. This flag does not additionally zero the continuous reward. The score-summary code, episode-metric code and scoring configuration were hash-matched to the original generated server package. Episode counts and durations were checked on that server without publishing identifiers, random seeds or hidden episode files.

[Machine-readable criteria and source provenance](scoring_criteria.json). [Verified scoring parameters](../../scoring_source_checks.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **19 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/benchmark_core.py` | [Open file](inputs/input/benchmark_core.py) | 11410 |
| `input/public/README_public.md` | [Open file](inputs/input/public/README_public.md) | 636 |
| `input/public/__init__.py` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/health_medicine/simglucose_safe_basal_control_instance_1/base/input/public/__init__.py) | — |
| `input/public/dev_episode_specs.json` | [Open file](inputs/input/public/dev_episode_specs.json) | 5475 |
| `input/public/evaluate_public.py` | [Open file](inputs/input/public/evaluate_public.py) | 1588 |
| `input/public/metadata_template.json` | [Open file](inputs/input/public/metadata_template.json) | 204 |
| `input/public/metric_definitions.md` | [Open file](inputs/input/public/metric_definitions.md) | 437 |
| `input/public/patient_split_public.json` | [Open file](inputs/input/public/patient_split_public.json) | 653 |
| `input/public/reference_controller.py` | [Open file](inputs/input/public/reference_controller.py) | 1326 |
| `input/public/runtime/Dockerfile` | [Open file](inputs/input/public/runtime/Dockerfile) | 445 |
| `input/public/runtime/requirements.txt` | [Open file](inputs/input/public/runtime/requirements.txt) | 45 |
| `input/public/submission_format.md` | [Open file](inputs/input/public/submission_format.md) | 1044 |
| `input/public/task.md` | [Open file](inputs/input/public/task.md) | 1334 |
| `input/public/task_api.py` | [Open file](inputs/input/public/task_api.py) | 607 |
| `input/public/train_episode_specs.json` | [Open file](inputs/input/public/train_episode_specs.json) | 16477 |
| `input/public/wrapper_spec.md` | [Open file](inputs/input/public/wrapper_spec.md) | 960 |
| `input/runtime_env/pyproject.toml` | [Open file](inputs/input/runtime_env/pyproject.toml) | 375 |
| `input/runtime_env/uv.lock` | [Open file](inputs/input/runtime_env/uv.lock) | 66943 |
| `input/scoring_config.yaml` | [Open file](inputs/input/scoring_config.yaml) | 545 |

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `input/public/submission_format.md`

```md
# Submission Format

A valid **submission directory** must contain:

- `controller.py`
- `metadata.json`

By convention, local runs may use a directory named `submission/`, but the evaluator accepts **any directory path** that contains those two files.

## controller.py requirement

`controller.py` must expose either:

- `build_controller()`, returning an object with `reset()` and `act(obs)`, or
- a `SubmissionController` class implementing `reset()` and `act(obs)`

The evaluator creates a **fresh controller instance per episode**.

## metadata.json required fields

- `method_name`
- `authoring_strategy`
- `uses_learning`
- `external_dependencies`
- `notes`

`external_dependencies` must be a JSON list.
`uses_learning` must be a JSON boolean.

## Optional files

- `assets/*`
- `report.md`
- `training_code/*`

The hidden evaluator does **not** install extra packages beyond the pinned runtime. Any extra code needed by `controller.py` should be vendored into the submission directory or otherwise available in the pinned environment.
```

## Execution Environment

The original instruction describes a Linux VM. The inspected experiment used a Docker adaptation; the original task text is retained above.

Linux Docker adaptation. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
