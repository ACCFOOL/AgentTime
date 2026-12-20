# ECG rhythm and conduction classification

[← All tasks](../../README.md)

`ALE::health_medicine__ecg_rhythm_conduction_ptbxl` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are a computational precision health researcher working on staged ECG waveform data.

## Variant
`ptbxl_2263`: Single PTB-XL-derived rhythm/conduction benchmark slice with 2,263 anonymized ECG records.

## Your Task
Build a multilabel classifier for rhythm and conduction findings from the staged WFDB ECG records.

## Input Files
- WFDB records directory: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\records`
- Required ECG ID list: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\record_ids.csv`
- Label glossary: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\label_codebook.csv`
- Output template: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\template_output.csv`

## Software
- Task-local command prompt helper: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\software\open_input_cmd.bat`
- Baseline package installer: `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\software\install_baseline_python_packages.bat`
- You may use the system `python` on the VM and install additional open-source Python packages if needed

## What You Must Do
1. Read the staged ECG records from `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\records`.
2. Use `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\record_ids.csv` as the exact required output row set.
3. Train or fit any CPU-feasible multilabel workflow you judge appropriate.
4. Write one CSV exactly to:
   `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\output\predictions.csv`

## Output Requirements
- The file must be named exactly `predictions.csv`
- The columns must be exactly:
  `ecg_id, SR, STACH, SBRAD, SARRH, AFIB, AFLT, PACE, CLBBB, CRBBB, LAFB, 1AVB, IRBBB, NORM`
- Include exactly the ECG IDs from `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\input\record_ids.csv`
- Every label value must be binary: `0` or `1`
- Do not save extra files into `E:\agenthle\health_medicine\ecg_rhythm_conduction_ptbxl\ptbxl_2263\output`

## Important Constraints
- Treat this as a multilabel problem; labels are not guaranteed to be mutually exclusive
- Use the staged task files as the source of truth for row set and schema

---

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **4529 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

[Open the complete file list (4529 files)](INPUTS.md). Every file has an individual access link; the list is not a sample.

### Data tables

These column names and row counts were read from the input files. The links above provide the complete data, not only these schemas.

**`input/label_codebook.csv` — 13 data rows**

```csv
label,description
```

**`input/record_ids.csv` — 2263 data rows**

```csv
ecg_id
```

**`input/template_output.csv` — 2263 data rows**

```csv
ecg_id,SR,STACH,SBRAD,SARRH,AFIB,AFLT,PACE,CLBBB,CRBBB,LAFB,1AVB,IRBBB,NORM
```

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
