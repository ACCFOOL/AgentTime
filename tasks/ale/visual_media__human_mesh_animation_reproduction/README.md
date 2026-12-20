# Human-mesh animation reproduction

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::visual_media__human_mesh_animation_reproduction` · Agents’ Last Exam (ALE)

Rig and animate the provided mesh to match the reference motion.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | character.obj, character.mtl and reference.mp4. |
| Required output | final.blend and exactly 60 OBJ frames, frame_0001.obj through frame_0060.obj, at 30 fps. |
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

You are a 3D artist using Blender 4.3 on a Windows VM.

Rig and animate the provided human mesh so it matches the motion shown in the reference video.

Agent-visible inputs:
- Mesh: `E:\agenthle\visual_media\human_mesh_animation_reproduction\base\input\character.obj`
- Material sidecar: `E:\agenthle\visual_media\human_mesh_animation_reproduction\base\input\character.mtl`
- Reference motion video: `E:\agenthle\visual_media\human_mesh_animation_reproduction\base\input\reference.mp4`

Required submission:
- Save the Blender scene to `E:\agenthle\visual_media\human_mesh_animation_reproduction\base\output\submission\final.blend`
- Export exactly 60 OBJ frames to `E:\agenthle\visual_media\human_mesh_animation_reproduction\base\output\submission\mesh_seq`
- Use frame names `frame_0001.obj` through `frame_0060.obj`

Requirements:
- Animate at 30 fps.
- Export frames 1..60 inclusive.
- Preserve the character identity, proportions, topology, and overall geometry while reproducing the motion.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
