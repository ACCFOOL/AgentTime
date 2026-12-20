# Lenacapavir SAR table extraction

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::physical_sciences__lenacapavir_sar_table2_extraction` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are a medicinal chemistry researcher extracting one SAR table from a staged paper PDF.

## Your Task
Use the provided manuscript PDF to extract every compound in **Table 2** and reconstruct a full-molecule SMILES string for each row.

## Input Files
- Manuscript PDF: `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\input\source_paper.pdf`

## Software
- PDF/browser shortcut: `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\software\Microsoft Edge.lnk`
- Editor shortcut: `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\software\Visual Studio Code.lnk`
- Python helper: `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\software\python.bat`

## What You Must Do
1. Open `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\input\source_paper.pdf`
2. Go to Table 2, titled `SAR for R1 Analogs`
3. Use the scaffold shown above the table together with each row's R1 drawing
4. Reconstruct the full molecule for every compound row in Table 2
5. Save one CSV exactly to:
   `E:\agenthle\physical_sciences\lenacapavir_sar_table2_extraction\table2\output\submission.csv`

## Output Requirements
- The file must be CSV
- The columns must be exactly:
  `Ligand_ID,SMILES,EC50_MT4`
- Include one row for every compound listed in Table 2
- `SMILES` must describe the full molecule, not only the R1 fragment
- `EC50_MT4` should be the nM value reported in the table
- Do not save extra files

## Important Constraints
- Use the staged paper PDF as your source of truth
- Do not rely on web search or external answer sources

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Parse the extracted CSV with whitespace-normalized headers Ligand_ID, SMILES, EC50_MT4. IDs must be nonempty, unique, and exactly match the hidden reference ID set. These gate failures yield zero rather than ordinary row-level partial credit.
For each ligand, compare RDKit-normalized structures using InChIKey when available, falling back to canonical isomeric SMILES. EC50_MT4 must match as a whitespace-normalized string; do not introduce numerical tolerance. A row is correct only when both structure and EC50 match.
Reward=correct_rows/reference_rows. Partial credit is available when some rows are correct after the ID/schema gates pass. The Boolean pass condition requires all rows correct.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **1 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/source_paper.pdf` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/physical_sciences/lenacapavir_sar_table2_extraction/table2/input/source_paper.pdf) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
