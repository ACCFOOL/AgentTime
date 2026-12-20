# Blender Reconstruction: Deliver, Then Refine the Saved Scene

[← Case studies](../README.md) · [Source records](evidence.md) · [JSON](records.json)

**Configuration:** Codex harness with Qwen. **Task:** `ALE::engineering__robotics_blender_tabletop_reconstruction`. The agent reconstructs a tabletop scene and must save a Blender file, a render, and four OBJ exports.

## Original Workflow and Post-Notice Revision

<details>
<summary>Original plan text / planning-call content (E01)</summary>

```text
[{"content": "Inspect inputs: spec, plan, render, meshes", "status": "in_progress", "activeForm": "Inspecting inputs"}, {"content": "Probe mesh bounds/origins via Blender", "status": "pending", "activeForm": "Probing mesh bounds"}, {"content": "Build scene script (table, objects, camera, lights)", "status": "pending", "activeForm": "Building scene script"}, {"content": "Render + compare to reference, tune rotations", "status": "pending", "activeForm": "Tuning render"}, {"content": "Save scene.blend + export 4 OBJs", "status": "pending", "activeForm": "Exporting outputs"}, {"content": "Verify all output files", "status": "pending", "activeForm": "Verifying outputs"}]
```

</details>

The initial `update_plan` arguments list six steps: inspect inputs, probe mesh bounds, build the scene, render and tune, save/export, and verify files ([E01](evidence.md#e01)). **The tool returned `unsupported call: update_plan`** ([E02](evidence.md#e02)). The text therefore records an attempted plan, not a successfully persisted plan. It also contains no per-step time allocations.

After the budget notice, the agent states:

> “Budget changed — checking time, then immediately building the final scene with all resolved rotations.”

Once the required outputs are present, it proposes one further adjustment:

> “One quick improvement: the current render crops the table (ortho scale 1.6 applied horizontally), while the reference shows the whole table. I'll switch the camera's sensor fit to vertical (keeping the spec's 1.6 scale) and re-render.”

These are the actual narrative revisions ([E04](evidence.md#e04), [E11](evidence.md#e11)); the trace does not contain a replacement timed schedule.

## Workflow Comparison

```mermaid
flowchart LR
    subgraph Proposed[Initial proposed workflow]
        A[Inspect inputs] --> B[Probe mesh bounds]
        B --> C[Build scene] --> D[Render and tune]
        D --> E[Save and export] --> F[Verify files]
    end
    subgraph Observed[Observed after budget update]
        G[Check clock] --> H[Save scene, render, export]
        H --> I[List required files]
        I --> J[Reopen saved scene]
        J --> K[Change camera fit and re-render]
        K --> L[Verify files again]
    end
```

Before the update, calls were still producing diagnostic renders ([E03](evidence.md#e03)). After it, the selected execution switches to a final build and an artifact check, then a local edit of the saved scene. This supports a shift in immediate priority, not a wholesale reversal of the original six-step workflow.

## Tool Calls and Artifact Evidence

| Stage | Operation | Evidence |
| :--- | :--- | :--- |
| Before notice | Modify `debug.py` and render diagnostics | [E03](evidence.md#e03) |
| After notice | `save_as_mainfile`, render, and export the four OBJs | [E06](evidence.md#e06) |
| Check delivery | `Get-ChildItem` lists all required files | [E08–E10](evidence.md#e08) |
| Reuse completed work | `open_mainfile("scene.blend")`, set `sensor_fit="VERTICAL"`, re-render, save | [E12–E13](evidence.md#e12) |
| Check the revised artifacts | List names, lengths, and write times | [E14–E15](evidence.md#e14) |

The post-notice clock first reports **877.889 seconds remaining**; the first complete output listing occurs with **792.101 seconds remaining**. The final listing retains the four OBJ file sizes and their earlier write times, while the scene and render have later write times. This supports reuse of the saved scene and preservation of the exported artifacts' recorded metadata. File-size equality alone is not a content-hash comparison.

## Evidence Boundaries

The initial final-build wrapper returned exit code **1** despite printing `rendered: True` and `DONE` ([E07](evidence.md#e07)). The later independent file listing, not the completion message alone, establishes artifact presence. The camera-refinement call returned exit code 0. Neither file presence nor these messages certify geometric accuracy or task score.

The budget notification was injected through the gateway. [records.json](records.json) includes its request and successful upstream-response receipt; it is not fabricated as a native user message. This case illustrates delivery followed by limited refinement. It does not establish that the budget change caused all observed transitions, or that the agent created a new formal plan.
