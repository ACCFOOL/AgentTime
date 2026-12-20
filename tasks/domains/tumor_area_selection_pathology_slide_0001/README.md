# Tumor-region selection — slide 0001

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::tumor_area_selection_pathology_slide_0001` · HealthAgentBench

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

Submit /workspace/submission.json as a JSON list, or an object with a results list, containing the single task row with task_id="slide_0001" and predicted_tumor_tiles=[{"x": integer, "y": integer}, ...]. Keep the task identity unchanged. The experiment reads tile_f1 from the first evaluated row, so extra rows are not averaged into the task score.

The analysis grid uses tile_size=256 and analysis_downsample=16; one tile spans 4096 by 4096 level-0 pixels. x is column and y is row. The static key contains 163 expected tumor tiles. Its gold-generation rule uses mask label 2 for tumor and includes a tile when the tumor fraction is at least 0.2. This run's key already contains the gold tile list; no gold regeneration is needed to define the criterion.

The scorer forms sets of integer (x,y) pairs, deduplicates tiles and ignores malformed tile entries. Let P be predicted tiles and G the hidden gold set. TP=|P intersect G|, FP=|P-G|, FN=|G-P|; precision=TP/(TP+FP), recall=TP/(TP+FN), and r=tile_F1=2*precision*recall/(precision+recall), with zero for empty denominators. Out-of-gold coordinates remain false positives; selecting every tile is not a full-credit strategy. The contains_tumor flag is not a term in this tile-F1 formula.

The original binary pass is tile_F1>=0.90, but this experiment keeps continuous tile_F1. Pixel-level tumor coverage is a separate diagnostic, not the score. An empty results list yields zero in the adapter; a malformed JSON payload that raises ValueError, TypeError or KeyError is explicitly assigned zero. A wrong task_id can leave the expected tile_f1 field absent and cause an adapter error; it must not be described as a verified ordinary zero path. Hidden mask or infrastructure failures remain evaluation failures. The task prohibits training or fine-tuning models; that instruction is not itself an automated term in the tile-F1 calculation.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The workspace files below are copied from the original prepared task, before agent execution. These are actual task inputs, not generated examples.

The pathology slide is linked to its original CAMELYON16 object; its size and SHA-256 were checked against the staged slide on the experiment server.

There are **5 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/workspace/README.md` | [Open file](inputs/workspace/README.md) | 263 |
| `/workspace/benchmark_tasks.json` | [Open file](inputs/workspace/benchmark_tasks.json) | 552 |
| `/workspace/submission.json` | [Open file](inputs/workspace/submission.json) | 483 |
| `/data/slide/current/slide.tif` | [Download source file](https://camelyon-dataset.s3.amazonaws.com/CAMELYON16/images/tumor_076.tif) | 2407473430 |
| `/data/slide/current/manifest.json` | [Open file](inputs/slide/manifest.json) | 128 |

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `/workspace/README.md`

```md
# tumor_area_selection_pathology

Task type: `tumor area selection`

Files:
- `benchmark_tasks.json`: public task metadata
- `submission.json`: single-row structured output to fill in

Always update `submission.json` with a JSON-aware tool, not raw text editing.
```

#### `/workspace/benchmark_tasks.json`

```json
[
  {
    "task_id": "slide_0001",
    "task_type": "tumor area selection",
    "instruction": "Complete the tumor area selection task for the current whole-slide image. Determine whether tumor is present. If tumor is present, identify every tile on the benchmark analysis grid that you believe contains tumor and write those tile coordinates into `predicted_tumor_tiles`. Use the pathology helper scripts to navigate the slide and inspect local regions.",
    "analysis_tile_size": 256,
    "analysis_downsample": 16,
    "tumor_threshold": 0.2
  }
]
```

#### `/workspace/submission.json`

```json
[
  {
    "task_id": "slide_0001",
    "instruction": "Complete the tumor area selection task for the current whole-slide image. Determine whether tumor is present. If tumor is present, identify every tile on the benchmark analysis grid that you believe contains tumor and write those tile coordinates into `predicted_tumor_tiles`. Use the pathology helper scripts to navigate the slide and inspect local regions.",
    "contains_tumor": false,
    "predicted_tumor_tiles": []
  }
]
```

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
