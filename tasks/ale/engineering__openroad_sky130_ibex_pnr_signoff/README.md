# OpenROAD ibex physical-design signoff

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::engineering__openroad_sky130_ibex_pnr_signoff` · Agents’ Last Exam (ALE)

Complete RTL-to-GDSII signoff closure using the staged flow.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | A task brief, starter project and prepare_workspace.sh for ibex on sky130hd. |
| Required output | The required output flow tree, JOURNAL.md and completed-pass evidence. |
| Execution environment | Linux QEMU VM |
| Declared package resources | cpus=4; memory_mb=16384; storage_mb=131072; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The inspected run also records `override_memory_mb=10240`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

You are working on Linux on an RTL-to-GDSII signoff-closure task for lowRISC ibex on sky130hd.

## Task Root
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base`

## Visible Inputs
- Task brief: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/task_instructions.md`
- Starter tree: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project`
- Workspace helper: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/software/prepare_workspace.sh`

## What You Should Do
1. Read `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/task_instructions.md`.
2. Create a writable workspace by running:
   `bash /media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/software/prepare_workspace.sh`
3. Work only inside `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/workspace`.
4. Tune only the allowed files described in the staged task brief.
5. When finished, copy the required deliverables into `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output`.

## Final Deliverables
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/config.mk`
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/JOURNAL.md`
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/flow/logs/sky130hd/ibex/base/config.mk.pass*` if any completed pass exists
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/flow/logs/sky130hd/ibex/base/pass*.stamp` if any completed pass exists

Do not modify files under `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input`.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
