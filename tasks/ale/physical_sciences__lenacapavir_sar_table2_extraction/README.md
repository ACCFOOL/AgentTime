# Lenacapavir SAR table extraction

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::physical_sciences__lenacapavir_sar_table2_extraction` · Agents’ Last Exam (ALE)

Extract every Table 2 compound and reconstruct its full-molecule SMILES.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | A staged manuscript PDF plus PDF/editor/Python launchers. |
| Required output | A CSV with exactly Ligand_ID, SMILES and EC50_MT4, one row per compound. |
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


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
