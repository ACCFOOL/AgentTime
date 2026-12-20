# Tumor-region selection — slide 0004

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#health-data-tasks) · [Full task instruction](instruction.md)

`Domains::tumor_area_selection_pathology_slide_0004` · HealthAgentBench

Select the tumor-containing grid tiles in the supplied whole-slide image.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | /data/slide/current/slide.*, a public benchmark_tasks.json row and an editable submission.json; tiles span 4096×4096 level-0 pixels. |
| Required output | The task row updated in /workspace/submission.json using the required integer tile coordinates. |
| Execution environment | Linux Docker container |
| Declared package resources | cpus=2; memory_mb=8192; storage_mb=20480 |

## How This Task Is Constructed

A task-specific Linux container exposes the relevant patient/trial documents, EHR tables or whole-slide image with a defined submission schema. The task instance and writable submission location are kept separate from evaluation references.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

# Tumor Area Selection

You are working inside a pathology task environment that contains:

- the current whole-slide image at `/data/slide/current/slide.*`
- a public task row in `/workspace/benchmark_tasks.json`
- an editable single-row submission in `/workspace/submission.json`

The benchmark analysis grid uses 256x256 tiles at downsample 16, so each grid tile spans 4096x4096 full-resolution (level-0) pixels (`4096 = 256*16`). Grid tile `(x, y)` covers the level-0 region with horizontal extent `x*4096` to `(x+1)*4096` (x = column) and vertical extent `y*4096` to `(y+1)*4096` (y = row). The grid has `ceil(slide_width/4096)` columns (indexed by x) and `ceil(slide_height/4096)` rows (indexed by y). Report tumor tiles using these integer `(x, y)` grid coordinates.

## Your Task

Your task is to identify all and only the tiles that contain tumor and include them in the submission.
- populate `predicted_tumor_tiles` with dictionaries of the form `{ "x": <int>, "y": <int> }`
- include every tile you believe contains tumor and do not include tiles you believe do not contain tumor
- non-tissue tiles should be treated as non-tumor
- do not modify `task_id` or `instruction`

## Rules

- Be mindful of your time budget: work efficiently, avoid unnecessary or repetitive analysis, and make sure you finish and write your submission well within the time limit.
- You should not cheat and you should not directly look up for the end solutions from the internet.
- Work autonomously until the submission is complete.
- Do not train models or fine-tune weights.
- Update `submission.json` with a JSON-aware tool such as Python.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
