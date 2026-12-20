# Cross-tissue endurance-training responses

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#biomedical-analysis) · [Full task instruction](instruction.md)

`Domains::da-6-5` · BiomniBench-DA

Assess coordinated molecular responses and identify tissues with similar changes.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | paper_deg.xlsx with assay, tissue, sex, training timepoint and differential-analysis columns. |
| Required output | /app/trace.md and /app/answer.txt. |
| Execution environment | Linux Docker container |
| Declared package resources | cpus=2; memory_mb=16384; storage_mb=20480; gpus=0 |

## How This Task Is Constructed

The task question and data-file descriptions are packaged with staged scientific data in a Linux analysis container. Python/R dependencies are prepared locally. The agent creates an analysis trace and final answer, which are preserved for task evaluation.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

<!-- TASK_ID: da-6-5 -->

# Task: Temporal Dynamics of Exercise Training Response - DA-6-5

## Question

To what extent does endurance training elicit coordinated molecular responses across different organs, and which tissues exhibit the most similar changes?

## Data Files

Multi-tissue multi-omic differential-analysis results from the MoTrPAC endurance-training rat study (Nature 2024), features significantly regulated by 1w / 2w / 4w / 8w of endurance training across tissues, sexes, and molecular assays.

- `paper_deg.xlsx`: Single sheet `2 - Training-regulated features`. The first ~18 rows are comment lines (prefixed with `#`); the actual header begins below. Columns: `feature`, `assay`, `assay_code` (e.g. `prot-ac` acetylome, `transcript-rna`, `immuno`), `tissue`, `tissue_code`, `feature_ID`, `non_redundant_feature_ID`, `platform`, `sex` (male / female), `training_timepoint` (1w / 2w / 4w / 8w), `timewise_logFC`, `timewise_logFC_se`, `timewise_p_value`, `timewise_zscore`, `meta_reg_het_p`, `meta_reg_pvalue`, `training_p_value`, `training_q` (FDR).

## Required Outputs

You MUST create the following two output files:

### 1. Analysis Trace (`/app/trace.md`)

Document your complete analysis process in markdown format, following this structure. This trace is evaluated by an expert judge: thoroughness and clarity directly affect your score.

**Required sections (use these as headings in your trace):**

1. **Objective**: Restate the question; define what "success" looks like.
2. **Data Sources**: For each file: name, dimensions, key columns, example values for any column you'll filter or group by, data quality notes.
3. **Approach**: Numbered analytical steps. For each step, document:
   - **Description**: what was done.
   - **Decision and rationale**: which method, threshold, normalization, or filter was chosen, and why; what alternatives were considered or rejected; any assumption or judgment call.
   - **Code**: paste the actual code (Python / R / shell) used for each non-trivial operation in this step, filters, aggregations, joins, statistical tests, transformations, plotting calls. Use real, copy-pasteable code (not pseudocode and not a paraphrase). The trace must be reproducible from these snippets, so do not skip the code for steps that do real work.
   - **Quantitative intermediate result** (counts, p-values, dimensions after filtering).
4. **Results**: Specific quantitative findings (numbers, gene/protein names, statistics, summary tables); biological / clinical interpretation of what they mean; what the analysis cannot conclude (limitations).
5. **References**: Real, identifiable citations (author + year, DOI, PubMed ID, named database) for biological mechanisms invoked, methodology choices, and any external knowledge used. No vague "the literature shows" without a checkable reference.

**Example excerpt** (showing expected level of detail):

````md
## Data Sources
- `samples.csv`: 1,850 samples x 10 columns. Key columns: SampleID, Species, Site, CollectionDate, pH, Abundance. 5 missing pH values imputed with site median.

## Approach

### Step 1: Load and inspect data
**Description**: Read the sample table and check for missing values in the columns we will filter or aggregate on.

**Decision and rationale**: Imputed 5 missing pH values with the per-site median rather than dropping rows or using a global median, because pH varies systematically across sites and dropping would lose 5/1,850 ≈ 0.3% of samples in a non-random way. Considered mean imputation but rejected it (skewed by extreme acidic outliers).

```python
df = pd.read_csv('samples.csv')
print(f"Shape: {df.shape}")  # (1850, 10)
print(f"Missing pH: {df['pH'].isna().sum()}")  # 5
df['pH'] = df.groupby('Site')['pH'].transform(lambda s: s.fillna(s.median()))
```
**Quantitative result**: 1,850 samples across 12 sites; 5 missing pH values imputed; 0 missing values remain.
````

**Key principles:**
- Show intermediate result counts at every filtering step (e.g., "1,850 -> 1,720 -> 1,680")
- Name specific entities and quantities, avoid vague summaries
- Justify analytical choices (test selection, threshold, normalization) explicitly
- Ground biological / clinical claims in real references, do not assert from memory
- State what the analysis cannot conclude (limitations)

### 2. Final Answer (`/app/answer.txt`)

Write your final answer to the question above in plain text format.

## Environment

- Python 3 and R are pre-installed
- Install any additional packages you need (pandas, statsmodels, etc.)
- This experiment restricts network access. Common Python and R analysis packages are pre-installed; use the available local packages and data.
- **Do not search for or read the specific source paper, figures, or supplementary materials** that the dataset comes from. Solve the task directly from the provided data and domain knowledge.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
