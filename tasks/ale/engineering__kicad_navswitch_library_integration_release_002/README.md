# KiCad navigation-switch project repair

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::engineering__kicad_navswitch_library_integration_release_002` · Agents’ Last Exam (ALE)

Repair library integration and release a self-contained board project.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | A broken Qwiic Navigation KiCad project, local libraries, datasheets and KiCad launcher. |
| Required output | Repaired project/library files, ERC/DRC reports, netlist, Gerbers, drill files and placement/manufacturing exports. |
| Execution environment | Windows QEMU VM |
| Declared package resources | cpus=4; memory_mb=16384; storage_mb=131072; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The inspected run also records `override_memory_mb=10240`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

You are repairing a KiCad project for the SparkFun Qwiic Navigation Switch board.

## Input
- Broken KiCad project: `E:\agenthle\engineering\kicad_navswitch_library_integration_release_002\base\input\project\SparkFun_Qwiic_Navigation.kicad_pro`
- Project files and local libraries: `E:\agenthle\engineering\kicad_navswitch_library_integration_release_002\base\input\project`
- Datasheets: `E:\agenthle\engineering\kicad_navswitch_library_integration_release_002\base\input\datasheets`
- KiCad launcher: `E:\agenthle\engineering\kicad_navswitch_library_integration_release_002\base\software\OpenKiCad.bat`

## Your Task
1. Open the project in the KiCad desktop UI.
2. Inspect U4 (`PCA9554`) and the project-local symbol/footprint libraries.
3. Restore U4's schematic Footprint field to the correct project-local footprint.
4. Update the PCB from the schematic so U4 is restored to the board. The repaired PCB must reference U4's footprint using the full library-qualified name (`library:footprint`) consistent with the project's `fp-lib-table`.
5. Save the repaired KiCad project and leave it release-ready.
6. Do not change circuit intent, non-target component values, non-target footprint assignments, unrelated nets, board outline, connectors, or mounting holes.
7. Do not solve this by directly editing raw KiCad source text files.

## Required Deliverables
Save all deliverables under:
`E:\agenthle\engineering\kicad_navswitch_library_integration_release_002\base\output`

Required files and directories:
- `SparkFun_Qwiic_Navigation.kicad_pro`
- `SparkFun_Qwiic_Navigation.kicad_sch`
- `SparkFun_Qwiic_Navigation.kicad_pcb`
- `fp-lib-table`
- `sym-lib-table`
- `nav_local_symbols.kicad_sym`
- `nav_local_footprints.pretty\`
- `erc.json`
- `drc.json`
- `project.net`
- `gerbers\`
- `drill\`
- `board.xml`
- `board.d356`
- `placements.csv`


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
