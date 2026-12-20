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
