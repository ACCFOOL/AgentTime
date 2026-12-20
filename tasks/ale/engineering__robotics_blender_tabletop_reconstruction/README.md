# Robotic tabletop reconstruction

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::engineering__robotics_blender_tabletop_reconstruction` · Agents’ Last Exam (ALE)

Reconstruct a robotic-manipulation tabletop from spatial and visual references.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | export_spec.json, floor_plan.png, reference_render.png and mesh assets. |
| Required output | scene.blend, verification_render.png, three individual OBJ exports and full_scene.obj. |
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

You are a robotics-focused 3D scene artist using Blender.

Your task is to reconstruct a tabletop robotic-manipulation workspace from staged assets.

Agent-visible inputs:
- Export contract: `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\input\export_spec.json`
- Floor plan: `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\input\floor_plan.png`
- Reference render: `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\input\reference_render.png`
- Mesh assets: `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\input\meshes`

Software:
- Launch Blender through the staged task-local wrapper: `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\software\run_blender_portable.ps1`

Required outputs under `E:\agenthle\engineering\robotics_blender_tabletop_reconstruction\base\output`:
- `scene.blend`
- `verification_render.png`
- `mustard_bottle.obj`
- `mug.obj`
- `potted_meat_can.obj`
- `full_scene.obj`

Requirements:
- Use the floor plan for explicit spatial values and camera setup
- Infer rotations, materials, and lighting from the reference render
- Keep the coordinate system z-up and 1 Blender unit = 1 meter
- Save the rendered image as `verification_render.png`


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
