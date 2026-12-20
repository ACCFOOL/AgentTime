# Cell-type-specific drug responses

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#biomedical-analysis) · [Full task instruction](instruction.md)

`Domains::da-20-4` · BiomniBench-DA

Compare dabrafenib transcriptional responses across four primary cell types.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | GDPx2-GeneCounts.h5, Metadata.csv and utils.R, covering treatment concentrations and controls. |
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

<!-- TASK_ID: da-20-4 -->

# Task: BiomniBench-DA Task DA-20-4

## Question

To inform tissue-specific safety and efficacy assessments, does dabrafenib show consistent or divergent transcriptional responses across the four primary cell types?

## Data Files

Drug-seq cohort from the "Mapping the Transcriptional Landscape of Drug Responses in Primary Human Cells" paper (Cancer Cell; GDPx2 platform). Four primary human cell types, **human aortic smooth muscle cells (AoSMCs)**, **skeletal muscle myoblasts (SkMMs)**, **dermal fibroblasts**, **melanocytes**: treated with a library of ~450 compounds across 6 concentrations (typical log-dilution series 9.5 → 3000 nM) vs DMSO controls, profiled by bulk 3'-end RNA-seq.

- `GDPx2-GeneCounts.h5`: HDF5 file containing a raw gene × sample UMI count matrix with gene symbols on rows and `sample_id`s on columns (matching `Metadata.csv`).
- `Metadata.csv`: Per-sample metadata. Key columns: `sample_id` (matches h5 column names), `compound`, `compound_concentration`, `compound_concentration_unit` (nM), `cell_line` (one of the four primary cell types), `timepoint` (hours), `condition` (e.g., `{cell_line}-{compound}-{conc}-{tp}`), `percent_volume_dmso`, `sample_type`, `is_neg_control` / `is_pos_control`, and sequencing QC fields (`total_sequenced_reads`, `total_umi_count`, `sequencing_saturation`, `percent_mapped`, `percent_mitochondrial`, `percent_rrna_removed`, etc.).
- `utils.R`: R helper functions (no analysis logic, just I/O utilities): `read_meta`, `read_counts` (loads the h5 and aligns to metadata), `filter_genes`, `find_outliers`, `filter_samples`, `read_and_process_data`.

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

## Data Sources

- `GDPx2-GeneCounts.h5`: Located at `/app/data/GDPx2-GeneCounts.h5`
- `Metadata.csv`: Located at `/app/data/Metadata.csv`
- `utils.R`: Located at `/app/data/utils.R`


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
