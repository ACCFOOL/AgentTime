# EHR data-quality audit

[← All tasks](../../README.md)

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
