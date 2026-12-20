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
