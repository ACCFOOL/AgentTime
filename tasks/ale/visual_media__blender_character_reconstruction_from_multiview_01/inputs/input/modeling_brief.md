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


