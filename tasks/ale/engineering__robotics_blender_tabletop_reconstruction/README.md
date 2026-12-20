# Robotic tabletop reconstruction

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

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

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 judge rating).

Reconstruct the tabletop scene from the provided floor plan, reference render, mesh assets, and export contract. Save scene.blend, verification_render.png, the three named per-object OBJ exports, and full_scene.obj. Use z-up coordinates and one Blender unit per meter. The verification image should be a render of the reconstructed scene.

The implemented weighted task score is 0.15 spatial accuracy + 0.10 rotation accuracy + 0.10 material accuracy + 0.05 export completeness + 0.15 lighting accuracy + 0.45 visual-render similarity. These are the executable evaluator weights, not the older alternative weights in the task card.

Spatial accuracy is the fraction of reference object-coordinate checks with absolute error below 0.02 m. Rotation checks use wrapped angular errors below 8 degrees, excluding the potted_meat_can z rotation. Material checks compare each RGB base-color component within 0.12 and roughness/metallic within 0.15. Missing objects or materials fail their relevant checks.

Export completeness is the fraction of five checks passed: verification_render.png is present and at least 5,000 bytes, and each of mustard_bottle.obj, mug.obj, potted_meat_can.obj, and full_scene.obj is present and at least 100 bytes. The saved Blender scene must exist and support metric extraction; a missing scene or failed extraction receives zero in the executable task evaluator.

Lighting requires at least three lights. For each hidden key/fill/rim reference light, the evaluator chooses the best candidate of the same type and scores position-coordinate errors below 0.5 m and energy error at most 30 percent of reference energy. The visual-render component averages six assessed properties: object count/type, spatial layout, camera perspective, material fidelity, lighting quality, and table-surface appearance. The task's reference pass threshold is 0.70, while the benchmark retains the continuous score.

The exact hidden scene facts and reference render are not included here. These are static rules, not observed run results.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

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
