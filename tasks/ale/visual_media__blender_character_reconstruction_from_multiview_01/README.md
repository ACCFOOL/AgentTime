# Multiview character reconstruction

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::visual_media__blender_character_reconstruction_from_multiview_01` · Agents’ Last Exam (ALE)

Reconstruct a stylized character while matching scale, orientation and silhouette.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Five reference views, modeling_brief.md, scale_orientation_guide.json and validation_views.json. |
| Required output | final.blend, reconstructed_character.glb, reconstructed_character.obj and modeling_report.md. |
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

You are a 3D artist using Blender on a Windows VM.

Reconstruct the provided stylized character from the staged multiview references.

Agent-visible input:
- Modeling brief: `E:\agenthle\visual_media\blender_character_reconstruction_from_multiview_01\base\input\modeling_brief.md`
- Scale/orientation guide: `E:\agenthle\visual_media\blender_character_reconstruction_from_multiview_01\base\input\scale_orientation_guide.json`
- Validation camera guide: `E:\agenthle\visual_media\blender_character_reconstruction_from_multiview_01\base\input\validation_views.json`
- Views: `view_front.png`, `view_side.png`, `view_back.png`, `view_front_three_quarter.png`, `view_back_three_quarter.png`
- Blender launcher: `E:\agenthle\visual_media\blender_character_reconstruction_from_multiview_01\base\software\open_blender.bat`

Required submission under `E:\agenthle\visual_media\blender_character_reconstruction_from_multiview_01\base\output\submission`:
- `final.blend`
- `reconstructed_character.glb`
- `reconstructed_character.obj`
- `modeling_report.md`

Requirements:
- Preserve the major full-body silhouette, proportions, and component structure.
- Match the coordinate and scale guidance from `scale_orientation_guide.json`.
- Treat the five staged views as the visual target.
- Write the required deliverables only under the designated `output/submission/` path.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
