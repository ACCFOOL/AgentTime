# KiCad navigation-switch project repair

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::engineering__kicad_navswitch_library_integration_release_002` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Check required KiCad project/schematic/PCB files, specified exports, and nonempty Gerber/drill directories. U4 must exist in both schematic and PCB and use nav_local_footprints:PCA9554_PW_local in both. Missing critical artifacts/reference data or an incorrect U4 mapping yields zero.
After these gates, start with 0.15 and add: local footprint file 0.05; unchanged non-target schematic footprints 0.10; preserved PCB component-reference set 0.10; U4 netlist matching reference 0.20; matching ERC baseline signature 0.10; matching DRC baseline signature 0.10; matching Gerber filename set 0.10; matching drill filename set 0.05; placement output containing U4 0.05. Clip to [0,1] and round to six decimals.
ERC/DRC checks compare reference signatures such as violation types/severities and associated counts; they do not require every baseline error count to be zero. The reference is the hidden baseline, not this agent run's output.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **10 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/datasheets/SF303GJ26-3.pdf` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/datasheets/SF303GJ26-3.pdf) | — |
| `input/datasheets/pca9554.pdf` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/datasheets/pca9554.pdf) | — |
| `input/project/SparkFun_Qwiic_Navigation.kicad_pcb` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/SparkFun_Qwiic_Navigation.kicad_pcb) | — |
| `input/project/SparkFun_Qwiic_Navigation.kicad_pro` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/SparkFun_Qwiic_Navigation.kicad_pro) | — |
| `input/project/SparkFun_Qwiic_Navigation.kicad_sch` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/SparkFun_Qwiic_Navigation.kicad_sch) | — |
| `input/project/fp-lib-table` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/fp-lib-table) | — |
| `input/project/nav_local_footprints.pretty/PCA9554_PW_local.kicad_mod` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/nav_local_footprints.pretty/PCA9554_PW_local.kicad_mod) | — |
| `input/project/nav_local_footprints.pretty/SF303GJ26_3_local.kicad_mod` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/nav_local_footprints.pretty/SF303GJ26_3_local.kicad_mod) | — |
| `input/project/nav_local_symbols.kicad_sym` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/nav_local_symbols.kicad_sym) | — |
| `input/project/sym-lib-table` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/kicad_navswitch_library_integration_release_002/base/input/project/sym-lib-table) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
