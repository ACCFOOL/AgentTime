# Robotic tabletop reconstruction

[← All tasks](../../README.md)

`ALE::engineering__robotics_blender_tabletop_reconstruction` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **13 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/export_spec.json` | [Open file](inputs/input/export_spec.json) | 249 |
| `input/floor_plan.png` | [Open file](inputs/input/floor_plan.png) | 134707 |
| `input/meshes/006_mustard_bottle/texture_map.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/006_mustard_bottle/texture_map.png) | — |
| `input/meshes/006_mustard_bottle/textured.mtl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/006_mustard_bottle/textured.mtl) | — |
| `input/meshes/006_mustard_bottle/textured.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/006_mustard_bottle/textured.obj) | — |
| `input/meshes/010_potted_meat_can/texture_map.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/010_potted_meat_can/texture_map.png) | — |
| `input/meshes/010_potted_meat_can/textured.mtl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/010_potted_meat_can/textured.mtl) | — |
| `input/meshes/010_potted_meat_can/textured.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/010_potted_meat_can/textured.obj) | — |
| `input/meshes/025_mug/texture_map.png` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/025_mug/texture_map.png) | — |
| `input/meshes/025_mug/textured.mtl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/025_mug/textured.mtl) | — |
| `input/meshes/025_mug/textured.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/025_mug/textured.obj) | — |
| `input/meshes/table.obj` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/robotics_blender_tabletop_reconstruction/base/input/meshes/table.obj) | — |
| `input/reference_render.png` | [Open file](inputs/input/reference_render.png) | 2291674 |

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `input/export_spec.json`

```json
{
  "coordinate_system": "z_up",
  "scale": "1_blender_unit_equals_1_meter",
  "export_format": "obj",
  "individual_export_naming": "{object_name}.obj",
  "full_scene_export_naming": "full_scene.obj",
  "render_output": "verification_render.png"
}
```

#### `input/floor_plan.png`

![Original task input: floor_plan.png](inputs/input/floor_plan.png)

#### `input/reference_render.png`

![Original task input: reference_render.png](inputs/input/reference_render.png)

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
