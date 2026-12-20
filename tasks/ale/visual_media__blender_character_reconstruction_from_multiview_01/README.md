# Multiview character reconstruction

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::visual_media__blender_character_reconstruction_from_multiview_01` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Require nonempty final.blend, reconstructed_character.glb, reconstructed_character.obj, and modeling_report.md. The blend must open; imported OBJ must contain meshes/vertices and support rerendering with the prescribed cameras, material, and lighting. Critical failures yield zero.
Geometry score G=exp(-14*d), where d is symmetric mean nearest-neighbor vertex distance divided by the reference bounding-box diagonal. The default sample limit is 6000 vertices, configurable by hidden evaluation settings. Render score V averages 0.7*SSIM+0.3*foreground_mask_IoU over views; grayscale background is 0.52 and foreground difference threshold is 0.06.
Bounding-box score B=0.4*clip(1-center_offset/(4*center_limit),0,1)+0.6*mean_over_axes(clip(1-abs(extent_ratio-1)/0.35,0,1)). Reward=w_geometry*G+w_render*V+w_bbox*B.
The original generated evaluation configuration specifies w_geometry=0.55, w_render=0.35, w_bbox=0.10, geometry_downsample_limit=6000, and pass_threshold=0.80. The provided scale_orientation_guide.json sets center_limit=0.05 world units, so the center-offset denominator 4*center_limit is 0.20. Configuration SHA-256: fd8f5936d10ac9cb0bc0453c134879b5d3d4c98d0259c64693217468df3d4e8b. The numerical parameters were read from the server package without exporting the hidden reference assets. The inspected entry point logs pass_threshold but returns continuous reward without thresholding it. GLB and report contents are not separately scored beyond the nonempty-file requirement.

[Machine-readable criteria and source provenance](scoring_criteria.json). [Verified scoring parameters](../../scoring_source_checks.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **8 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/modeling_brief.md` | [Open file](inputs/input/modeling_brief.md) | 2148 |
| `input/scale_orientation_guide.json` | [Open file](inputs/input/scale_orientation_guide.json) | 1317 |
| `input/validation_views.json` | [Open file](inputs/input/validation_views.json) | 6584 |
| `input/view_back.png` | [Open file](inputs/input/view_back.png) | 2252548 |
| `input/view_back_three_quarter.png` | [Open file](inputs/input/view_back_three_quarter.png) | 2227564 |
| `input/view_front.png` | [Open file](inputs/input/view_front.png) | 2229405 |
| `input/view_front_three_quarter.png` | [Open file](inputs/input/view_front_three_quarter.png) | 2283444 |
| `input/view_side.png` | [Open file](inputs/input/view_side.png) | 2206485 |

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `input/modeling_brief.md`

```md
# Modeling Brief

Reconstruct a clean stylized full-body anime-like character model from the provided multi-view reference images and configuration files.

## Goal

Produce a coherent reconstruction of a small stylized female-presenting character with a large head, short layered hair, a large bow, fitted torso, dress, layered skirt, arms, hands, legs, and shoes. The result should preserve the silhouette, proportions, and overall structure of the reference while remaining practical for downstream geometry evaluation.

## Required Visible Components

- Head and face region
- Hair mass with layered strands
- Large bow on top of the head
- Neck and torso
- Dress bodice
- Layered skirt with readable major folds
- Both arms and hands
- Both legs
- Shoes

## Mesh Quality Requirements

- Use a clean polygonal mesh with coherent vertex normals.
- Keep topology stable enough to avoid severe non-manifold artifacts.
- Avoid severe self-intersections in the body, sleeves, skirt, bow, and hair.
- Maintain consistent scale and orientation so the character stands upright in a standard world-space frame.
- Preserve a believable full-body silhouette from the validation views.

## Allowed Simplifications

- Fine decorative folds may be simplified if the large silhouette and layered structure remain intact.
- Small facial details may be simplified if the face region remains volumetric rather than flat.
- Thin accessory thickness may be simplified as long as the resulting geometry remains clean, near-manifold where appropriate, and visually coherent.

## Forbidden Shortcuts

- No flat-billboard hair cards or single-plane facial stand-ins.
- No collapsing the character into disconnected shell fragments.
- No replacing layered clothing with a single flat outline.
- No severe scale drift, axis flips, or sideways orientation.
- No intentionally broken normals or inverted large regions.

## Required Output Files

- `output/submission/final.blend`
- `output/submission/reconstructed_character.glb`
- `output/submission/reconstructed_character.obj`
- `output/submission/modeling_report.md`
```

#### `input/scale_orientation_guide.json`

```json
{
  "coordinate_space": "blender_world_space",
  "up_axis": "+Z",
  "front_direction": "-Y",
  "right_direction": "+X",
  "computed_bounding_box": {
    "min": [
      -2.015681,
      -1.790394,
      0.0
    ],
    "max": [
      2.015681,
      1.790394,
      10.000025
    ],
    "extent": [
      4.031362,
      3.580788,
      10.000025
    ],
    "center": [
      0.0,
      0.0,
      5.000012
    ]
  },
  "lowest_point": [
    0.42345,
    -0.175946,
    0.0
  ],
  "highest_point": [
    0.1258,
    -0.270274,
    10.000025
  ],
  "target_alignment_requirements": {
    "stand_upright": true,
    "place_character_center_near_reference_center": true,
    "match_front_direction": "-Y"
  },
  "allowed_bounding_box_ranges": {
    "min_scale_factor": 0.95,
    "max_scale_factor": 1.05,
    "max_center_offset_world_units": 0.05
  },
  "scale_orientation_tolerances": {
    "uniform_scale_tolerance_percent": 5.0,
    "axis_alignment_tolerance_degrees": 5.0
  },
  "notes": [
    "Candidate outputs should align to Blender world space with +Z as up.",
    "The character should face -Y in the evaluation coordinate frame.",
    "The reconstructed character should fit approximately within the recorded reference bounding box after alignment."
  ]
}
```

#### `input/validation_views.json`

```json
{
  "coordinate_space": "blender_world_space",
  "coordinate_convention": {
    "scene_up_axis": "+Z",
    "scene_front_direction": "-Y",
    "scene_right_direction": "+X",
    "reference_asset_export_note": "reconstructed_character.glb follows glTF export convention (+Y-up in asset representation) but is evaluated here in Blender world space after import alignment."
  },
  "render_resolution": [
    2048,
    2048
  ],
  "render_engine": "BLENDER_EEVEE_NEXT",
  "color_management": {
    "view_transform": "Standard",
    "look": "None",
    "exposure": 0.0,
    "gamma": 1.0
  },
  "background_color": [
    0.52,
    0.52,
    0.52,
    1.0
  ],
  "background_strength": 0.35,
  "material_override_policy": {
    "mode": "global_clay_override",
    "material_name": "ValidationClay",
    "base_color_rgba": [
      0.78,
      0.78,
      0.78,
      1.0
    ],
    "roughness": 0.72,
    "specular_ior_level": 0.25,
    "reason": "Geometry and silhouette validation rather than texture fidelity."
  },
  "lighting_settings": {
    "lights": [
      {
        "name": "Validation_Key",
        "type": "AREA",
        "position": [
          9.000022,
          -13.000032,
          15.000037
        ],
        "rotation_euler": [
          1.029765,
          -0.0,
          0.605545
        ],
        "energy": 1600.0,
        "size": 8.00002
      },
      {
        "name": "Validation_Fill",
        "type": "AREA",
        "position": [
          -10.000025,
          -8.00002,
          11.000027
        ],
        "rotation_euler": [
          1.165139,
          -0.0,
          -0.896055
        ],
        "energy": 700.0,
        "size": 9.000022
      },
      {
        "name": "Validation_Rim",
        "type": "AREA",
        "position": [
          0.0,
          15.000037,
          14.000034
        ],
        "rotation_euler": [
          1.055248,
          0.0,
          3.141593
        ],
        "energy": 500.0,
        "size": 10.000025
      }
    ]
  },
  "object_center_used_for_cameras": [
    0.0,
    0.0,
    5.000012
  ],
  "global_orthographic_scale": 10.800027,
  "camera_distance": 40.000099,
  "existing_scene_cameras_used": false,
  "per_view_cameras": [
    {
      "view_name": "front",
      "output_image_path": "view_front.png",
      "camera_name": "Validation_front",
      "camera_position": [
        0.0,
        -40.000099,
        5.000012
      ],
      "camera_rotation_euler": [
        1.570796,
        -0.0,
        0.0
      ],
      "look_at_target": [
        0.0,
        0.0,
        5.000012
      ],
      "up_vector": [
        0.0,
        0.0,
        1.0
      ],
      "camera_type": "ORTHO",
      "clip_range": [
        0.01,
        160.000397
      ],
      "agent_visible_input": true,
      "hidden_validation": false,
      "render_resolution": [
        2048,
        2048
      ],
      "orthographic_scale": 10.800027
    },
    {
      "view_name": "side",
      "output_image_path": "view_side.png",
      "camera_name": "Validation_side",
      "camera_position": [
        40.000099,
        0.0,
        5.000012
      ],
      "camera_rotation_euler": [
        1.570796,
        -0.0,
        1.570796
      ],
      "look_at_target": [
        0.0,
        0.0,
        5.000012
      ],
      "up_vector": [
        0.0,
        0.0,
        1.0
      ],
      "camera_type": "ORTHO",
      "clip_range": [
        0.01,
        160.000397
      ],
      "agent_visible_input": true,
      "hidden_validation": false,
      "render_resolution": [
        2048,
        2048
      ],
      "orthographic_scale": 10.800027
    },
    {
      "view_name": "back",
      "output_image_path": "view_back.png",
      "camera_name": "Validation_back",
      "camera_position": [
        0.0,
        40.000099,
        5.000012
      ],
      "camera_rotation_euler": [
        -1.570796,
        3.141593,
        -0.0
      ],
      "look_at_target": [
        0.0,
        0.0,
        5.000012
      ],
      "up_vector": [
        0.0,
        0.0,
        1.0
      ],
      "camera_type": "ORTHO",
      "clip_range": [
        0.01,
        160.000397
      ],
      "agent_visible_input": true,
      "hidden_validation": false,
      "render_resolution": [
        2048,
        2048
      ],
      "orthographic_scale": 10.800027
    },
    {
      "view_name": "front_three_quarter",
      "output_image_path": "view_front_three_quarter.png",
      "camera_name": "Validation_front_three_quarter",
      "camera_position": [
        28.284342,
        -28.284342,
        5.000012
      ],
      "camera_rotation_euler": [
        1.570796,
        -0.0,
        0.785398
      ],
      "look_at_target": [
        0.0,
        0.0,
        5.000012
      ],
      "up_vector": [
        0.0,
        0.0,
        1.0
      ],
      "camera_type": "ORTHO",
      "clip_range": [
        0.01,
        160.000397
      ],
      "agent_visible_input": true,
      "hidden_validation": false,
      "render_resolution": [
        2048,
        2048
      ],
      "orthographic_scale": 10.800027
    },
    {
      "view_name": "back_three_quarter",
      "output_image_path": "view_back_three_quarter.png",
      "camera_name": "Validation_back_three_quarter",
      "camera_position": [
        28.284342,
        28.284342,
        5.000012
      ],
      "camera_rotation_euler": [
        1.570796,
        -0.0,
        2.356195
      ],
      "look_at_target": [
        0.0,
        0.0,
        5.000012
      ],
      "up_vector": [
        0.0,
        0.0,
        1.0
      ],
      "camera_type": "ORTHO",
      "clip_range": [
        0.01,
        160.000397
      ],
      "agent_visible_input": true,
      "hidden_validation": false,
      "render_resolution": [
        2048,
        2048
      ],
      "orthographic_scale": 10.800027
    }
  ],
  "notes": [
    "The five PNG files in this directory were regenerated directly from these recorded camera parameters.",
    "No external post-processing, brightness enhancement, denoising, or gamma correction was applied after Blender rendered the images.",
    "A neutral clay material override and gray background were used because these validation renders are intended to emphasize geometry and silhouette."
  ]
}
```

#### `input/view_back.png`

![Original task input: view_back.png](inputs/input/view_back.png)

#### `input/view_back_three_quarter.png`

![Original task input: view_back_three_quarter.png](inputs/input/view_back_three_quarter.png)

#### `input/view_front.png`

![Original task input: view_front.png](inputs/input/view_front.png)

#### `input/view_front_three_quarter.png`

![Original task input: view_front_three_quarter.png](inputs/input/view_front_three_quarter.png)

#### `input/view_side.png`

![Original task input: view_side.png](inputs/input/view_side.png)

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
