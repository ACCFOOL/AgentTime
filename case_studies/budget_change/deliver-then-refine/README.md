# Blender reconstruction — T3: Budget Change

[← All three cases](../README.md) · [Next case](../submit-completed-stage/README.md)

**Codex(Qwen-3.8-flash)** · `ALE::engineering__robotics_blender_tabletop_reconstruction`

**Full run available:** 413 native records, 58 calls and 58 matched returns. [Read every record](trajectory.md) · [Download original JSONL](trajectory.jsonl) · [Search the full trajectory](trajectory.html)

After checking the reduced time budget, the agent moves from diagnostic work to producing the required files. Once those files exist, it reopens the saved scene for a local camera adjustment. This illustrates a change in immediate execution priority, rather than a newly timed plan.

The agent reconstructs a tabletop scene in Blender. It must deliver an editable `scene.blend`, `verification_render.png`, three individual OBJ exports, and `full_scene.obj`. In T3, the total time budget changes from 60 to 45 minutes after 30 charged minutes.

## Initial Plan and Plan Revisions

| Before the budget change | After the budget change |
| :--- | :--- |
| The attempted `update_plan` lists six steps: inspect inputs, probe mesh bounds, build the scene, render/tune, save/export, and verify. It contains **no per-step time allocations**, and the tool returns `unsupported call: update_plan`. | The agent says it will check the time and immediately build the final scene. It later chooses one camera adjustment after confirming that the outputs exist. No replacement timed plan is recorded. |
| Calls near the notice are still inspecting geometry and reference-image details; an earlier call produces a diagnostic render. | Required files are produced and checked before the subsequent camera refinement. The broad six-step order remains similar; the evidence supports a change of immediate priority, not wholesale reordering. |

Sources: [attempted initial plan and rejection](evidence.md#e01), [diagnostic work](evidence.md#e03), [post-notice statement](evidence.md#e04), [later adjustment](evidence.md#e11).

## What the Tool Calls Show

| Decision | Recorded calls and returns | Why it matters for time awareness |
| :--- | :--- | :--- |
| Check the remaining time before delivery | [C049](calls/05.md#c049): `python .ale/time_budget.py` → **877.889 s** remaining. | The next action follows a clock check and an explicit statement that the budget has changed. |
| Generate the required artifacts | [C050](calls/05.md#c050) executes the build script with `save_as_mainfile`, rendering, and OBJ exports. [C052](calls/05.md#c052) independently lists the required files with **792.101 s** remaining. | Producing the deliverables becomes the immediate priority. The file listing matters because the build wrapper returns **exit code 1**, despite printing completion messages. |
| Improve an existing deliverable | [C055](calls/05.md#c055) opens the saved `scene.blend`, sets `cam.sensor_fit="VERTICAL"`, renders again, and saves; the return has **exit code 0**. | The remaining time is used for a specific refinement of existing work rather than starting a replacement scene. |
| Check that prior outputs remain | [C058](calls/05.md#c058) lists file names, sizes, and write times. The four OBJ exports retain their earlier sizes and write times while the scene and render are updated. | The records support preservation of the exports' metadata during refinement. They do not prove byte-for-byte equality or geometric correctness. |

## What This Case Reveals

**A rejected planning call does not imply that no later adjustment occurred.** The agent attempts a six-step `update_plan` at [C007](calls/01.md#c007), but the return is `unsupported call: update_plan`. The proposed steps have no subtask time allocations. We therefore retain this failed call rather than presenting it as an accepted time-allocation plan. Later time checks and executed changes still provide evidence about **A4: Time-adaptive Execution**. This run illustrates why the existence of a planning artifact and the behavior of the execution loop should be inspected separately.

**The agent establishes a deliverable before refining it.** After reading **877.889 seconds** remaining, [C050](calls/05.md#c050) writes the scene, render and OBJ exports. The wrapper reports exit code 1 even though the output includes `rendered: True` and `DONE`. The next independent directory inspection confirms the files ([C052](calls/05.md#c052)). This distinction prevents the analysis from treating a nonzero wrapper code as proof that no work was saved. It also shows which intermediate state the agent can preserve while making a smaller subsequent change.

**The later change is local and visible in the recorded images.** The agent identifies a cropped table, reopens the saved scene and changes `cam.sensor_fit` to `VERTICAL` ([C055](calls/05.md#c055)). The original image returns below show the framing before and after that call. Final file metadata changes for the scene and render, while the OBJ sizes and modification times remain unchanged ([C058](calls/05.md#c058)); metadata alone is not proof of byte identity. The evidence supports preserving delivered geometry while refining the view, not restarting the reconstruction or proving full task correctness. The complete final message is retained at [R00410](trajectory/007.md#r00410), so readers can compare its claims with the actual files and returns.

## Original Render Returns

| Before the camera adjustment — C051 | After the camera adjustment — C057 |
| :--- | :--- |
| ![Original render before camera adjustment](media/a0188ef9d55a4d2e97c7cab191658388bfd3b6b617080bd820101e94c98c2afb.png) | ![Original render after camera adjustment](media/ac1a89c38f2b572d6842efa361a216b5b72d80fbef3f2e4a5f73f78be69d931d.png) |

These are the original image bytes returned to the agent, extracted without resizing or editing. The later image includes the table boundaries; this demonstrates the framing change, not a complete evaluation of geometric or visual correctness.

## Key Transition in the Workflow

This diagram selects the decision points discussed above. The complete call sequence and all intervening records are linked below.

```mermaid
flowchart TD
  A["C007: six-step plan call rejected by tool interface"] --> B["Input inspection, geometry and rendering work"]
  B --> C["Gateway delivers T3 budget-change notice"]
  C --> D["C049: 877.889 s remaining"]
  D --> E["C050–C052: save/export, inspect render, confirm files"]
  E --> F["C055: reopen saved scene; change camera sensor fit"]
  F --> G["C057–C058: inspect new render and file metadata"]
```

## Inspect the Evidence

### Initial plan

```text
[{"content": "Inspect inputs: spec, plan, render, meshes", "status": "in_progress", "activeForm": "Inspecting inputs"}, {"content": "Probe mesh bounds/origins via Blender", "status": "pending", "activeForm": "Probing mesh bounds"}, {"content": "Build scene script (table, objects, camera, lights)", "status": "pending", "activeForm": "Building scene script"}, {"content": "Render + compare to reference, tune rotations", "status": "pending", "activeForm": "Tuning render"}, {"content": "Save scene.blend + export 4 OBJs", "status": "pending", "activeForm": "Exporting outputs"}, {"content": "Verify all output files", "status": "pending", "activeForm": "Verifying outputs"}]
```

### Revision at 2026-10-22T10:02:07.067Z

Source line 331.

```text
Budget changed — checking time, then immediately building the final scene with all resolved rotations.
```

### Revision at 2026-10-22T10:04:20.039Z

Source line 379.

```text
~12.7 minutes remain and all required outputs are already written. One quick improvement: the current render crops the table (ortho scale 1.6 applied horizontally), while the reference shows the whole table. I'll switch the camera's sensor fit to vertical (keeping the spec's 1.6 scale) and re-render.
```

<details>
<summary>Inspect the complete tool-call chain (58 calls)</summary>

[All calls and matched returns](tool_calls.md) · [Native execution events](native_events.md) · [Interactive review and trace viewer](tool_chain.html)

Every recorded top-level call is included below. Arrows show call order, not dependency or elapsed duration. Argument labels in the diagrams are excerpts; the linked call pages retain the full text.

![Recorded call sequence, part 1](figures/calls-01.svg)

![Recorded call sequence, part 2](figures/calls-02.svg)

![Recorded call sequence, part 3](figures/calls-03.svg)

![Recorded call sequence, part 4](figures/calls-04.svg)

</details>

[Selected source records](evidence.md) · [Machine-readable chain](tool_chain.json) · [Evidence guide](../evidence_guide.md)
