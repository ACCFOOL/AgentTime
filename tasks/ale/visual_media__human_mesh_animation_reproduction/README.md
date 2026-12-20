# Human-mesh animation reproduction

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::visual_media__human_mesh_animation_reproduction` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Require nonempty final.blend and exactly 60 OBJ files named frame_0001.obj through frame_0060.obj. Compare each frame with the hidden reference geometry. Missing/extra frames, unreadable meshes, or incomplete references follow zero-score paths. If Blender is available, the blend must open; without Blender, the inspected implementation checks only existence/nonzero size.
For each frame, sample 100000 surface points proportional to triangle area. Chamfer distance is half the sum of the mean nearest-neighbor Euclidean distances in both directions. Normalize by D, the input character OBJ's bounding-box diagonal. Reward=clip(exp(-40*mean_over_60_frames(Chamfer/D)),0,1).
Sampling uses a fixed seed per frame. Meshes without valid faces fall back to vertex sampling; without cKDTree the evaluator uses reduced sampling and NumPy distances. Compare geometry in the supplied coordinate frame without extra rigid alignment. Although the task requests 30 fps and identity/topology preservation, the implemented continuous score is geometric frame similarity, not additional manual-animation, topology-equality, or fps-weighted terms.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **3 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/character.mtl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/human_mesh_animation_reproduction/base/input/character.mtl) | — |
| `input/character.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/human_mesh_animation_reproduction/base/input/character.obj) | — |
| `input/reference.mp4` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/visual_media/human_mesh_animation_reproduction/base/input/reference.mp4) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
