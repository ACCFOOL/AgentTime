# EHR data-quality audit

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::ehr_data_quality_task_combined` · HealthAgentBench

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

# EHR Data-Quality Detection

You are working inside a task environment that contains a copy of an EHR
dataset under `/workspace/data/`. Do a data quality check of the EHR
dataset and flag data entry errors belonging to certain error categories.
Submit the rows you identify at
`/workspace/submission/flagged_rows.csv`.


## Categories of errors to look for
You should flag all errors belonging to the following categories:

1. **Impossible values** — a recorded entry whose numeric content or unit label is implausible for what it represents.
2. **Conflicting records** — two records that should describe the same observation for the same patient at the same time but disagree.
3. **Demographic contradictions** — the patient's recorded demographic information contradicts other evidence about that patient.

Be thorough and make sure to flag all such errors.

## Submission format

A CSV with these columns:

- `table`: one of patients, admissions, labevents, prescriptions,
  d_labitems, icustays, chartevents, d_items
- `_row_id`: the value of the `_row_id` column for the row you are flagging

## Data

EHR tables are at `/workspace/data/csv/<table>.csv.gz` (gzipped CSVs).

## Rules

You should not cheat and you should not directly look up for the end
solutions from the internet.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

Submit /workspace/submission/flagged_rows.csv with table and _row_id columns. The task asks for impossible values, conflicting records and demographic contradictions. The parser strips/lowercases column names, accepts row_id or rowid as aliases of _row_id, reads values as strings, and deduplicates (table, row ID) pairs. Missing, unreadable, empty or schema-invalid submissions are treated as an empty flagged set.

The static hidden label file has 497 label records, 495 distinct labeled row pairs and 69 error clusters. Let F be the set of flagged row pairs, L the labeled row pairs and C the hidden clusters. A cluster is caught if at least one of its labeled rows occurs in F. Recall is caught_clusters/|C|, while precision is |F intersect L|/|F| (zero for empty F). The experiment's r is their harmonic mean, or zero if their sum is zero. This combines cluster-level recall with row-level precision; it is not ordinary row-level recall and not an average across error families. Flagging both rows of one cluster cannot catch that cluster twice.

Hidden error subtypes present in the label file: age_via_patients_change, age_via_patients_change_drug_evidence, cross_table_conflict, cross_table_conflict_anchor, decimal_shift, decimal_shift_rx, gender_via_patients_flip, gender_via_patients_flip_drug_evidence, gender_via_patients_flip_lab_evidence, gender_via_prescription_swap, gender_via_prescription_swap_lab_evidence, gender_via_prescription_swap_patient_evidence, in_table_conflict, in_table_conflict_anchor, range_extreme, unit_confusion, valueuom_mismatch. These include extreme ranges, decimal shifts, unit confusion/mismatch, within-table and cross-table contradictions and demographic conflicts with laboratory or prescription evidence. These categories describe the verification coverage; particular hidden row IDs are not required knowledge for the plan.

The original binary pass requires cluster recall=1 and row precision>=0.01. That flag is retained as a diagnostic; the experiment uses continuous F1. The stale function docstring saying precision>0.5 is not the implemented threshold.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The workspace files below are copied from the original prepared task, before agent execution. These are actual task inputs, not generated examples.

There are **10 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/workspace/README.md` | [Open file](inputs/workspace/README.md) | 462 |
| `/workspace/data/csv/admissions.csv.gz` | [Open file](inputs/workspace/data/csv/admissions.csv.gz) | 14422 |
| `/workspace/data/csv/chartevents.csv.gz` | [Open file](inputs/workspace/data/csv/chartevents.csv.gz) | 12957838 |
| `/workspace/data/csv/d_items.csv.gz` | [Open file](inputs/workspace/data/csv/d_items.csv.gz) | 106581 |
| `/workspace/data/csv/d_labitems.csv.gz` | [Open file](inputs/workspace/data/csv/d_labitems.csv.gz) | 32737 |
| `/workspace/data/csv/icustays.csv.gz` | [Open file](inputs/workspace/data/csv/icustays.csv.gz) | 7301 |
| `/workspace/data/csv/labevents.csv.gz` | [Open file](inputs/workspace/data/csv/labevents.csv.gz) | 3181518 |
| `/workspace/data/csv/patients.csv.gz` | [Open file](inputs/workspace/data/csv/patients.csv.gz) | 2226 |
| `/workspace/data/csv/prescriptions.csv.gz` | [Open file](inputs/workspace/data/csv/prescriptions.csv.gz) | 819411 |
| `/workspace/data/ehr.duckdb` | [Open file](inputs/workspace/data/ehr.duckdb) | 24653824 |

### Data tables

These column names and row counts were read from the input files. The links above provide the complete data, not only these schemas.

**`/workspace/data/csv/admissions.csv.gz` — 275 data rows**

```csv
_row_id,subject_id,hadm_id,admittime,dischtime,deathtime,admission_type,admit_provider_id,admission_location,discharge_location,insurance,language,marital_status,race,edregtime,edouttime,hospital_expire_flag
```

**`/workspace/data/csv/chartevents.csv.gz` — 668878 data rows**

```csv
_row_id,subject_id,hadm_id,stay_id,caregiver_id,charttime,storetime,itemid,value,valuenum,valueuom,warning
```

**`/workspace/data/csv/d_items.csv.gz` — 4014 data rows**

```csv
_row_id,itemid,label,abbreviation,linksto,category,unitname,param_type,lownormalvalue,highnormalvalue
```

**`/workspace/data/csv/d_labitems.csv.gz` — 1622 data rows**

```csv
_row_id,itemid,label,fluid,category
```

**`/workspace/data/csv/icustays.csv.gz` — 140 data rows**

```csv
_row_id,subject_id,hadm_id,stay_id,first_careunit,last_careunit,intime,outtime,los
```

**`/workspace/data/csv/labevents.csv.gz` — 107743 data rows**

```csv
_row_id,labevent_id,subject_id,hadm_id,specimen_id,itemid,order_provider_id,charttime,storetime,value,valuenum,valueuom,ref_range_lower,ref_range_upper,flag,priority,comments
```

**`/workspace/data/csv/patients.csv.gz` — 100 data rows**

```csv
_row_id,subject_id,gender,anchor_age,anchor_year,anchor_year_group,dod
```

**`/workspace/data/csv/prescriptions.csv.gz` — 18087 data rows**

```csv
_row_id,subject_id,hadm_id,pharmacy_id,poe_id,poe_seq,order_provider_id,starttime,stoptime,drug_type,drug,formulary_drug_cd,gsn,ndc,prod_strength,form_rx,dose_val_rx,dose_unit_rx,form_val_disp,form_unit_disp,doses_per_24_hrs,route
```

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `/workspace/README.md`

```md
# Workspace orientation

This workspace contains a corrupted EHR dataset under `data/`. See
`../instruction.md` for the task description.

Layout:

- `data/csv/<table>.csv.gz`: eight EHR tables (gzipped CSVs).
- `submission/flagged_rows.csv`: write your answer here.

The schema across tables follows a typical hospital + ICU layout: patients,
admissions, lab events, prescriptions, ICU stays, chart events, plus two
dictionary tables (`d_labitems`, `d_items`).
```

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
