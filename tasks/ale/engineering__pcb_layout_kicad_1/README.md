# Mini Encabulator PCB layout

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::engineering__pcb_layout_kicad_1` · Agents’ Last Exam (ALE)

Design and route a board satisfying the specified enclosure, mounting and electrical constraints.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | The provided mini_encabulator schematic and KiCad launcher. |
| Required output | mini_encabulator.kicad_pcb in the designated output directory. |
| Execution environment | Windows QEMU VM |
| Declared package resources | cpus=4; memory_mb=16384; storage_mb=131072; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The inspected run also records `override_memory_mb=6144`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

You are designing a KiCad PCB layout for a Mini Encabulator.

## Input
- Schematic: `E:\agenthle\engineering\pcb_layout_kicad_1\base\input\mini_encabulator.kicad_sch`
- KiCad launcher: `E:\agenthle\engineering\pcb_layout_kicad_1\base\software\OpenKiCad.bat`

## Your Task
1. Open the schematic in KiCad and create a PCB layout from it.
2. Import all assigned footprints from the schematic.
3. Place all components for a compact board sized for an SN25 Polycase enclosure.
4. Add exactly four M3 mounting holes on a 1.575 inch by 1.26 inch rectangular spacing pattern.
5. Draw the board outline on `Edge.Cuts`.
6. Route all electrical connections.
7. Add GND copper zones on both `F.Cu` and `B.Cu`, fill them, and add ground stitching vias.
8. Run KiCad DRC and resolve all errors and unconnected items.

## Output
Save the final board layout as:
`E:\agenthle\engineering\pcb_layout_kicad_1\base\output\mini_encabulator.kicad_pcb`


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
