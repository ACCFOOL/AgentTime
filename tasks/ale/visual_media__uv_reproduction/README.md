# UV and textured-material reproduction

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::visual_media__uv_reproduction` · Agents’ Last Exam (ALE)

Reproduce UV placement and the reference textured appearance.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | singing_raw.obj and reference renders; no input material sidecar. |
| Required output | singing.obj, material.mtl and all referenced textures under submission/textures. |
| Execution environment | Windows QEMU VM |
| Declared package resources | cpus=8; memory_mb=32768; storage_mb=131072; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The inspected run also records `override_memory_mb=6144`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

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


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
