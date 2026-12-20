# UV and textured-material reproduction

[← All tasks](../../README.md)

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
