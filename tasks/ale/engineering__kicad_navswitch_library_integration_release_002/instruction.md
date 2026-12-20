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
