# Cross-tissue endurance-training responses

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::da-6-5` · BiomniBench-DA

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

Submission: /app/trace.md (analysis methods, code, intermediate evidence and interpretation) and /app/answer.txt (final answer). The content judge reads both files; if both are empty or missing, its content score is zero. A missing one is not, by itself, an implemented universal zero gate.

There are 7 rubric criteria. For ordinary positive-credit criteria, the judge selects A, B or C and the saved program maps the level to the stated points. The total is clamped to [0,100] and normalized as r = total/100. The task rubric below is reproduced verbatim, including partial-credit descriptions.

Implementation distinction: the last criterion declares A=0, B=-5 and C=-10. The saved parser only recognizes unsigned integer point values and parses that criterion as {A: 0}. B/C therefore receive zero in the normal level-only output path, rather than the declared negative points. Preserve the source-reliability descriptions as qualitative criteria, but do not treat -5/-10 as implemented deductions for these archived runs. This extraction does not repair or rerun that grader.

RUBRIC: Cross-Tissue Coordination of Training-Regulated Features in MoTrPAC

Total Points: 100/100

Notes: A full-score answer (i) constructs per-(tissue, assay) training-regulated feature sets at 5 % FDR; (ii) computes a tissue × tissue similarity matrix per assay using a defined set-similarity metric (Jaccard, overlap coefficient) on the training-regulated feature sets; (iii) handles tissue × assay coverage gaps explicitly (some tissues are not measured by all 9 omes); (iv) aggregates per-assay similarities to a single cross-assay tissue-pair score using a principled method (mean / rank-sum / median); and (v) interprets the most-coordinated tissue pairs in the context of known endurance-training physiology.

CRITERIA (7):

Criterion 1: Identify Assay and Tissue Coverage

    Description: Evaluates correct identification of assay and tissue columns and iteration over all 9 omes present in the data.
    Levels: A=15 B=7 C=0
      [A]: Identifies the assay and tissue fields correctly; iterates over all 9 omes (TRNSCRPT, METAB, PHOSPHO, ACETYL, UBIQ, IMMUNO, etc.) and reports the per-assay × per-tissue feature counts.

      [B]: Misses some assays / tissues due to parsing issues (e.g., case-sensitivity, hyphenated names) and ends up working with < 8 of the 9 assays.

      [C]: Wrong fields or incomplete extraction.

Criterion 2: Training-Regulated Feature Definition at 5 % FDR

    Description: Evaluates use of the paper's 5 % FDR criterion for training-regulated features.
    Levels: A=20 B=10 C=0
      [A]: Uses `training_q < 0.05` (or the equivalent 5 % FDR criterion) consistently across all assays. Reports per-(tissue, assay) feature count after the filter.

      [B]: Uses raw p-values OR mixes thresholds across assays without justification.

      [C]: No defensible significance filtering.

Criterion 3: Per-(Tissue, Assay) De-duplication

    Description: Evaluates de-duplication of features within each (tissue, assay) cell so each feature is counted once regardless of sex / time stratification.
    Levels: A=15 B=7 C=0
      [A]: De-duplicates by feature ID within each (tissue, assay) (and collapses across sex / timepoint if rows are stratified). Reports unique feature counts after de-duplication.

      [B]: Partial de-duplication that double-counts across sex OR timepoint.

      [C]: Counts rows directly without de-duplication.

Criterion 4: Per-Assay Tissue × Tissue Similarity Computation

    Description: Evaluates per-assay similarity computation between training-regulated feature sets across tissue pairs.
    Levels: A=20 B=10 C=0
      [A]: Computes a tissue × tissue similarity matrix per assay using a well-defined set-similarity metric. Jaccard (`|A ∩ B| / |A ∪ B|`) is the canonical choice; overlap coefficient (`|A ∩ B| / min(|A|, |B|)`) is acceptable when set sizes are very different. Defines the metric explicitly and applies it consistently.

      [B]: Computes similarity but the metric is unclear or unprincipled (e.g., raw intersection counts without normalisation, so larger tissue sets dominate).

      [C]: No similarity analysis.

Criterion 5: Tissue × Assay Coverage Gap Handling

    Description: Evaluates handling of tissues that are not measured by all assays (silently dropping missing coverage biases the cross-assay aggregation).
    Levels: A=15 B=7 C=0
      [A]: Explicitly accounts for tissue × assay coverage gaps. For each tissue pair, only includes assays where BOTH tissues have data, and reports how many assays contributed per tissue pair. States the rule for tissue pairs with very limited shared coverage (e.g., minimum 3 shared assays required).

      [B]: Drops missing coverage silently, potentially inflating similarity for tissue pairs measured by only 1-2 shared assays.

      [C]: Assumes full coverage incorrectly.

Criterion 6: Cross-Assay Aggregation

    Description: Evaluates aggregation of per-assay similarities to a single cross-assay tissue-pair score.
    Levels: A=15 B=7 C=0
      [A]: Aggregates per-assay tissue × tissue similarities using a principled method: mean (or median for robustness), rank-sum across assays, or weighted aggregation with weights stated. The aggregation is balanced so a single high-coverage assay does not dominate.

      [B]: Aggregates but arbitrarily (sum without normalisation, dominated by transcriptomics simply because it has more features).

      [C]: No cross-assay aggregation.

Criterion 7: Interpretation of Coordinated Tissue Pairs and Source Reliability

    Description: Evaluates interpretation of the most-coordinated tissue pairs in known exercise-physiology terms, plus source-grounding of values and claims.
    Levels: A=0 B=-5 C=-10
      [A]: Identifies the top coordinated tissue pairs from the aggregated similarity matrix and interprets them in the context of known endurance-training biology (e.g., skeletal-muscle coordination across SKM-VL and gastrocnemius reflects shared contractile / metabolic adaptation; liver-adipose coordination reflects systemic energy-balance signalling). Numerical results (per-(tissue, assay) feature counts, Jaccard / overlap values, top tissue-pair scores) are traceable to the provided DE spreadsheet. Biological interpretation cites the MoTrPAC main publication (Sanford et al. 2020 Cell, or the relevant MoTrPAC consortium paper with author + year + DOI), or other identifiable exercise-physiology references.

      [B]: Lists top coordinated pairs but interpretation is generic, OR most numerical results are traceable but some claims lack source attribution.

      [C]: No interpretation, or values / interpretations are unsourced or fabricated.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

Every data file in the selected original task package is listed below. Download links are pinned to source revision `e1c8ca5e11a620087bc48d97888eb69176a1f235`. Sizes and SHA-256 values were computed from the experiment server's original data files. The complete task description above specifies the scientific question and the meaning of the supplied data.

There are **1 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/app/data/paper_deg.xlsx` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-6-5/environment/data/paper_deg.xlsx) | 34845424 |

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
