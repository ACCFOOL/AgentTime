# Shared genetic factors across metabolites

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::da-24-3` · BiomniBench-DA

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

<!-- TASK_ID: da-24-3 -->

# Task: DA-24-3

## Question

Use the gwas summary to find share genetic factors among different metabolites.

## Data Files

Neonatal-metabolites GWAS summary data from the "Genome-wide association study of neonatal metabolites" paper (Cell Genomics). Discovery and replication cohort summary statistics from heel-prick newborn screening, covering ~75 amino-acid / acylcarnitine metabolites and their pairwise ratios.

- `discovery.summary.gz`: GWAS summary statistics from the discovery cohort. Whitespace-separated, no header. Columns (in order): `chr`, `pos`, `ref`, `alt`, `EAF` (effect-allele frequency), `beta`, `SE`, `p_value`, `trait` (metabolite or ratio identifier, e.g. `C0`, `C16`, `PHE/TYR`).
- `replication.summary.gz`: GWAS summary statistics from the replication cohort. Same schema as `discovery.summary.gz`.
- `metabolite.gz`: Per-sample metabolite abundance matrix (tab-separated). Row index `IID` (individual ID); remaining ~75 columns are individual metabolites and metabolite ratios (e.g., `ALA`, `PHE`, `C0`, `C16-OH`, `PHE/TYR`, `(C4DC+C5-OH)/C8`).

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

There are 9 rubric criteria. For ordinary positive-credit criteria, the judge selects A, B or C and the saved program maps the level to the stated points. The total is clamped to [0,100] and normalized as r = total/100. The task rubric below is reproduced verbatim, including partial-credit descriptions.

Implementation distinction: the last criterion declares A=0, B=-5 and C=-10. The saved parser only recognizes unsigned integer point values and parses that criterion as {A: 0}. B/C therefore receive zero in the normal level-only output path, rather than the declared negative points. Preserve the source-reliability descriptions as qualitative criteria, but do not treat -5/-10 as implemented deductions for these archived runs. This extraction does not repair or rerun that grader.

RUBRIC: DA-24-3

Total Points: 100/100

CRITERIA (9):

Criterion 1: Inverse-Variance Weights and Standard Error

    Description: Evaluates the calculation of inverse-variance weights and the combined standard error for the fixed-effects meta-analysis.
    Levels: A=10 B=8 C=0
      [A]: Correctly calculates inverse-variance weights and accurately computes the weighted effect size (Beta).

      [B]: Calculates the meta-Beta by Sample Size Weighted.

      [C]: Fails to calculate weights.

Criterion 2: Meta P-value via Z-test

    Description: Assesses the computation meta-P-value using a Z-test.
    Levels: A=10 B=8 C=0
      [A]: Calculates the meta-P-value using the appropriate Z-score and normal distribution function.

      [B]: Calculates the meta-P-value using sample size weight.

      [C]: Fails to compute the P-value correctly.

Criterion 3: Allele Frequency, MAF, and Locus Definition

    Description: Evaluates the calculation of the weighted allele frequency, minor allele frequency (MAF), and the definition of genomic loci based on chromosome and position.
    Levels: A=10 B=5 C=0
      [A]: Correctly computes weighted allele frequency based on sample sizes, accurately derives MAF, and correctly defines loci using appropriate genomic windows.

      [B]: Calculates allele frequency but misses the sample size weighting, or defines loci with incorrect window sizes.

      [C]: Fails to calculate allele frequency or define loci.

Criterion 4: P-value Thresholds and Direction Consistency

    Description: Assesses the application of strict P-value thresholds for discovery, replication, and meta-analysis, as well as checking for effect direction consistency.
    Levels: A=10 B=8 C=0
      [A]: Applies strict and correct P-value thresholds across all cohorts and ensures the effect direction (Beta sign) is consistent between discovery and replication.

      [B]: Applies other genome-wide significant thresholds of P-value filtering or Applies FDR methods for multiple-test.

      [C]: Fails to filter the data at genome-wide significance or Fails to FDR methods for multiple-test or forgets to check for effect direction consistency.

Criterion 5: Multi-Phenotype Locus Identification

    Description: Evaluates the logic used to identify loci that are significantly associated with more than one phenotype.
    Levels: A=10 B=5 C=0
      [A]: Correctly aggregates filtered data to count unique phenotypes per locus and accurately identifies target loci shared across multiple phenotypes.

      [B]: Aggregates data but makes minor errors in counting or selects loci that do not strictly meet the shared criteria.

      [C]: Fails to identify shared loci or uses flawed logic for aggregation.

Criterion 6: Metabolite Data Loading and SD Calculation

    Description: Assesses the loading of raw metabolite data and the calculation of standard deviations required for colocalization analysis.
    Levels: A=10 B=2 C=0
      [A]: Successfully loads raw metabolite data and correctly calculates the standard deviation for each phenotype, handling NA values appropriately.

      [B]: Loads the data but makes errors in standard deviation calculation, such as failing to exclude non-numeric columns or mishandling NAs.

      [C]: Fails to load raw data or calculate standard deviations.

Criterion 7: Coloc.abf Pairwise Execution

    Description: Evaluates the preparation of dataset lists (pvalues, beta, varbeta, snp, MAF, sdY) and the execution of the pairwise coloc.abf function.
    Levels: A=20 B=5 C=0
      [A]: Perfectly formats the input lists for coloc.abf with all required parameters and successfully runs the pairwise colocalization loop.

      [B]: Runs colocalization but misses or incorrectly formats some parameters in the input lists, such as missing MAF or sdY.

      [C]: Fails to format the data correctly or the colocalization function crashes due to invalid inputs.

Criterion 8: Top Hypothesis Extraction and Conclusion

    Description: Assesses the extraction of the top hypothesis (H0-H4) from the colocalization results and the accuracy of the final written conclusion.
    Levels: A=20 B=10 C=0
      [A]: Correctly extracts the hypothesis with the highest posterior probability and provides a clear, accurate final answer identifying the shared locus and the H4 conclusion.

      [B]: Extracts results but misinterprets the posterior probabilities, or provides a vague final answer that misses specific metabolite names.

      [C]: Fails to extract the correct hypothesis or provides an entirely incorrect final conclusion.

Criterion 9: Source Reliability

    Description: Evaluates whether the agent grounds its values, identifiers, and biological / clinical interpretations in identifiable sources, the provided data files, named public databases, or real peer-reviewed references, rather than asserting facts from memory without source.
    Levels: A=0 B=-5 C=-10
      [A]: Numerical results are traceable to the provided data files or to a documented transformation. Identifiers (gene / protein / sample / pathway names) come from named sources (HGNC, UniProt, MSigDB, KEGG, the dataset's own feature index). Statistical method names match what was actually run. Biological / clinical interpretations are supported by real, identifiable references (author + year + DOI / PubMed) rather than free-floating assertions.

      [B]: Most numerical results and identifiers are traceable, but some interpretive claims are asserted without source attribution or cite only vague phrases like "studies show".

      [C]: Reports values, identifiers, or biological claims with no clear source. Hallucinated content (made-up identifiers, fabricated statistics, invented citations) mixed with computed results.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

Every data file in the selected original task package is listed below. Download links are pinned to source revision `e1c8ca5e11a620087bc48d97888eb69176a1f235`. Sizes and SHA-256 values were computed from the experiment server's original data files. The complete task description above specifies the scientific question and the meaning of the supplied data.

There are **3 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/app/data/discovery.summary.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-24-3/environment/data/discovery.summary.gz) | 9594863 |
| `/app/data/metabolite.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-24-3/environment/data/metabolite.gz) | 2036140 |
| `/app/data/replication.summary.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-24-3/environment/data/replication.summary.gz) | 9757950 |

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
