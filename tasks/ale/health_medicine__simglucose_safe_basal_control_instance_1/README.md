# SimGlucose basal controller

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::health_medicine__simglucose_safe_basal_control_instance_1` · Agents’ Last Exam (ALE)

Implement a meal-unannounced basal-only controller using the public observation/action contract.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | A task brief, task_api.py, submission_format.md, evaluate_public.py and staged dependency files. |
| Required output | submission/controller.py, metadata.json and the required training-code files. |
| Execution environment | Linux Docker adaptation |
| Declared package resources | cpus=4; memory_mb=16384; storage_mb=131073; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The archived task instruction refers to a Linux VM. The inspected experiment configuration uses a Docker adaptation; its metadata describes an official pinned base with task dependency preparation, rather than exact native-environment parity. The original task wording is retained below.

The inspected run also records `override_memory_mb=10240`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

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


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
