# UV and textured-material reproduction

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::visual_media__uv_reproduction` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are a 3D artist using Blender.

Your task is to reproduce the UV unwrap and textured material appearance of the provided model.

Official input:
- White model OBJ: `E:\agenthle\visual_media\uv_reproduction\uv_reproduction_anime_singing_girl\input\singing_raw.obj`
- Optional input material sidecar: `None`
- Reference renders: `E:\agenthle\visual_media\uv_reproduction\uv_reproduction_anime_singing_girl\input\reference_images`

Required submission:
- `E:\agenthle\visual_media\uv_reproduction\uv_reproduction_anime_singing_girl\output\submission\singing.obj`
- `E:\agenthle\visual_media\uv_reproduction\uv_reproduction_anime_singing_girl\output\submission\material.mtl`
- textures referenced by your material under `E:\agenthle\visual_media\uv_reproduction\uv_reproduction_anime_singing_girl\output\submission\textures`

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 judge rating).

Reproduce the single-part singing-girl model's UV layout and textured material appearance. The required package is a UV-bearing singing.obj, material.mtl, and all referenced textures under the requested submission directory. Validate asset paths and loadability.

This benchmark uses the visual soft score as the task reward: r = soft_score. The visual score is the yes-ratio for three criteria: whether texture placement and orientation are correct; whether material appearance and the reference color palette are preserved; and whether obvious UV seams, stretching, or texture artifacts are sufficiently absent. Tiny lighting or seam differences may be acceptable; large misalignment, wrong orientation, or loss of color is not.

No programmatic-render weighted component or color-match hard gate is included in this scoring policy. Required deliverables remain those specified in TASK. These are scoring rules, not the hidden reference images, run-specific outputs, observed component scores, or final reward.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **5 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/manifest.json` | [Upstream copy (different version)](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/uv_reproduction/uv_reproduction_anime_singing_girl/input/manifest.json) | — |
| `input/reference_images/target_checker_preview.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/uv_reproduction/uv_reproduction_anime_singing_girl/input/reference_images/target_checker_preview.png) | — |
| `input/reference_images/target_material_preview.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/uv_reproduction/uv_reproduction_anime_singing_girl/input/reference_images/target_material_preview.png) | — |
| `input/reference_images/target_uv_layout.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/uv_reproduction/uv_reproduction_anime_singing_girl/input/reference_images/target_uv_layout.png) | — |
| `input/singing_raw.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/uv_reproduction/uv_reproduction_anime_singing_girl/input/singing_raw.obj) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
