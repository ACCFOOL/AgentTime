# ECG rhythm and conduction classification

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::health_medicine__ecg_rhythm_conduction_ptbxl` · Agents’ Last Exam (ALE)

Produce multilabel rhythm/conduction predictions for the staged ECG slice.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | 2,263 anonymized WFDB records, record_ids.csv, label_codebook.csv and template_output.csv. |
| Required output | A prediction CSV using the required IDs, columns and binary label values. |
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


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
