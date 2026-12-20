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
