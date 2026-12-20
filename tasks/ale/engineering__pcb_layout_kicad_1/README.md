# Mini Encabulator PCB layout

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::engineering__pcb_layout_kicad_1` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Read the submitted PCB and run KiCad CLI DRC with all severities and exclusions. Seven structural checks cover Edge.Cuts, filled GND polygons on F.Cu and B.Cu, exactly four mounting holes, board span 1.575 by 1.26 inches within 0.005 inches, at least 20 segments, and at least two vias.
If DRC reports both zero violations and zero unconnected items, reward is 1 when all seven structural checks pass and 0.5 otherwise. Failing DRC gives zero. In real evaluation, unavailable DRC also gives zero. An administrative fixture-only structural fallback is not the formal agent scoring rule.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **1 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/mini_encabulator.kicad_sch` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/pcb_layout_kicad_1/base/input/mini_encabulator.kicad_sch) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
