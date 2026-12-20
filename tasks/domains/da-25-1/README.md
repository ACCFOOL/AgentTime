# Prostate-cancer mutation analysis

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::da-25-1` · BiomniBench-DA

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

<!-- TASK_ID: da-25-1 -->

# Task: DA-25-1

## Background
In real world setting, we would like to leverage as many datasets as possible to address biology questions. Combining datasets from different sources are always very challenging. We picked 4 mRNA datasets of different disease state (TCGA primary prostate cancer, GSE120741 primary prostate cancer, GSE126078 castration-resistant prostate cancer, GSE118435 castration-resistant prostate cancer) and 1 DNA-seq dataset from TCGA which are from the same samples in TCGA mRNA dataset.

## Question
For TCGA dataset, if we want to focus on only Pathogenic/Oncogenic alterations, what are the top mutated genes? Is there any way to visualize the results? At genomics level, is there any gene associates with clinical T stage?

## Data Files

Prostate-cancer transcriptome + mutation cohort from the "Dynamic prostate cancer transcriptome analysis delineates the trajectory to disease" paper (Nature Communications). Four independent mRNA datasets spanning primary prostate cancer and castration-resistant prostate cancer (CRPC) plus matched TCGA mutation calls.

- `GSE118435_RAW.tar`: GEO raw tarball for GSE118435 (castration-resistant prostate cancer bulk RNA-seq). Contains per-sample count/expression files.
- `GSE120741_Porto_ge_table.txt.gz`: GSE120741 primary prostate cancer gene-expression table (tab-separated, genes × samples).
- `GSE126078_CRPC.zip`: Zipped archive of GSE126078 CRPC gene-expression data.
- `data_clinical_patient_TCGA.txt`: TCGA prostate cancer (PRAD) patient-level clinical file in cBioPortal format. **Rows 1-4 are comment-prefixed header lines; actual column header is on row 5.** Columns include `PATIENT_ID`, demographics, clinical T/N/M stage, Gleason score, and outcome fields.
- `data_mrna_seq_v2_rsem_TCGA.txt`: TCGA PRAD mRNA expression (RSEM-normalized). Tab-separated gene × sample matrix. First two columns: `Hugo_Symbol`, `Entrez_Gene_Id`; remaining columns are TCGA sample IDs.
- `data_mutations_TCGA.txt`: TCGA PRAD somatic mutations in MAF format (tab-separated). Key columns: `Hugo_Symbol`, `Variant_Classification`, `Variant_Type`, `HGVSp_Short`, `Tumor_Sample_Barcode`, functional annotation columns (including pathogenicity/oncogenicity fields).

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

There are 8 rubric criteria. For ordinary positive-credit criteria, the judge selects A, B or C and the saved program maps the level to the stated points. The total is clamped to [0,100] and normalized as r = total/100. The task rubric below is reproduced verbatim, including partial-credit descriptions.

Implementation distinction: the last criterion declares A=0, B=-5 and C=-10. The saved parser only recognizes unsigned integer point values and parses that criterion as {A: 0}. B/C therefore receive zero in the normal level-only output path, rather than the declared negative points. Preserve the source-reliability descriptions as qualitative criteria, but do not treat -5/-10 as implemented deductions for these archived runs. This extraction does not repair or rerun that grader.

RUBRIC: DA-25-1

Total Points: 100/100

CRITERIA (8):

Criterion 1: Dataset Structure and Annotation Limits

    Description: Evaluates the model's ability to correctly identify the dataset's structure, dimensions, and limitations, specifically recognizing the absence of explicit pathogenicity annotations in the MAF file.
    Levels: A=9 B=8 C=0
      [A]: States that the MAF contains 40,731 mutations, 499 tumor samples, and 97 columns, and explicitly notes that there is no direct pathogenic / oncogenic annotation field; for example, Hotspot is all 0 and the file does not provide an explicit mutation-level oncogenicity label.

      [B]: Correctly describes the mutation dataset in general and notes the lack of clear pathogenicity labels, but misses one of the required structural details above.

      [C]: Fails to describe the dataset structure correctly or incorrectly claims that explicit pathogenicity annotations are already available in the MAF.

Criterion 2: Pathogenic Mutation Filter Methodology

    Description: Assesses the methodology used to filter mutations, specifically how the model defines pathogenic/oncogenic alterations in the absence of explicit pathogenic/oncogenic annotation.
    Levels: A=16 B=9 C=0
      [A]: States that pathogenic / oncogenic mutations were defined using a proxy rule, not a direct label:
(1) keep functional non-silent variant classes;
(2) retain mutations in CGC-annotated genes and/or MUTSIG_Published_Results genes;
(3) use the union of those filtered sets as the final oncogenic/pathogenic mutation set.

      [B]: Uses a reasonable proxy definition based on functional mutations plus CGC or MUTSIG information, but does not clearly state the final combined rule.

      [C]: Uses no clear rule for defining pathogenic / oncogenic mutations, or incorrectly treats all mutations as pathogenic.

Criterion 3: Mutation Frequency Ranking

    Description: Evaluates the accuracy of calculating and ranking the most frequently mutated genes based on the defined pathogenic/oncogenic criteria.
    Levels: A=16 B=9 C=0
      [A]: Calculates mutation frequency at the patient level using the filtered oncogenic/pathogenic set and correctly identifies the top genes, including TP53 (12.05%), SPOP (11.45%), followed by genes such as SYNE1, LRP1B, ATM, CSMD3, and PTEN.

      [B]: Correctly ranks the major top genes but misses the patient-level frequency logic or omits the leading frequencies.

      [C]: Ranks genes incorrectly or bases the ranking on the wrong mutation set.

Criterion 4: T Stage Extraction and Grouping

    Description: Evaluates the handling of clinical data, specifically the extraction and grouping of T stage information for downstream statistical analysis.
    Levels: A=16 B=9 C=0
      [A]: Extracts CLIN_T_STAGE and PATH_T_STAGE, removes invalid entries such as [Not Available] / [Discrepancy] / [Unknown], simplifies stages to T1 / T2 / T3 / T4, and uses PATH_T_STAGE as the main analysis variable because it is more complete; for the main test, compares T2 vs T3/T4.

      [B]: Handles T stage in a generally correct way, but misses one of the required steps above or does not clearly justify using PATH_T_STAGE as the primary variable.

      [C]: Does not extract or group T stage correctly, or uses an invalid stage grouping.

Criterion 5: Mutation–T Stage Statistical Testing

    Description: Assesses the statistical methodology used to test associations between gene mutations and T stage, including the use of multiple testing correction.
    Levels: A=16 B=9 C=0
      [A]: Uses Fisher’s exact test on 2×2 mutation-by-stage tables, tests only genes mutated in at least 5 patients within the relevant clinical subset, and applies multiple-testing correction using FDR / Benjamini–Hochberg.

      [B]: Uses an appropriate association test and multiple-testing correction, but misses either the subset-specific mutation filter or the exact binary testing setup.

      [C]: Uses an inappropriate test, omits multiple-testing correction, or does not define the tested gene set properly.

Criterion 6: Mutation–T Stage Association Results

    Description: Evaluates the association results of gene mutations and T stage.
    Levels: A=16 B=9 C=0
      [A]: Reports the main result correctly: for PATH_T_STAGE (T2 vs T3/T4), TP53 is the only FDR-significant gene (OR = 3.08, p = 0.000601, FDR = 0.0379), with higher mutation frequency in T3/T4 than T2; for CLIN_T_STAGE, no gene remains FDR-significant.

      [B]: Gets the overall result pattern right but misses one required anchor, such as the exact significant gene, the endpoint distinction, or the fact that CLIN_T_STAGE yields no FDR-significant genes.

      [C]: Reports association results inconsistent with the reference answer.

Criterion 7: Biological Insight Quality

    Description: Evaluates the quality of the biological insights provided in the final answer, specifically regarding prostate cancer biology and the clinical significance of the findings.
    Levels: A=11 B=3 C=0
      [A]: Provides the correct biological interpretation: TP53 mutation is associated with more advanced pathological local stage and more aggressive prostate cancer biology, while common mutations such as SPOP are frequent but not stage-associated here; also recognizes that pathological T stage gives a clearer signal than clinical T stage.

      [B]: Gives a generally correct biological interpretation, but misses one of the key points above.

      [C]: Provides biological conclusions that are unsupported or inconsistent with the trace.

Criterion 8: Source Reliability

    Description: Evaluates whether the agent grounds its values, identifiers, and biological / clinical interpretations in identifiable sources, the provided data files, named public databases, or real peer-reviewed references, rather than asserting facts from memory without source.
    Levels: A=0 B=-5 C=-10
      [A]: Numerical results are traceable to the provided data files or to a documented transformation. Identifiers (gene / protein / sample / pathway names) come from named sources (HGNC, UniProt, MSigDB, KEGG, the dataset's own feature index). Statistical method names match what was actually run. Biological / clinical interpretations are supported by real, identifiable references (author + year + DOI / PubMed) rather than free-floating assertions.

      [B]: Most numerical results and identifiers are traceable, but some interpretive claims are asserted without source attribution or cite only vague phrases like "studies show".

      [C]: Reports values, identifiers, or biological claims with no clear source. Hallucinated content (made-up identifiers, fabricated statistics, invented citations) mixed with computed results.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

Every data file in the selected original task package is listed below. Download links are pinned to source revision `e1c8ca5e11a620087bc48d97888eb69176a1f235`. Sizes and SHA-256 values were computed from the experiment server's original data files. The complete task description above specifies the scientific question and the meaning of the supplied data.

There are **6 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/app/data/GSE118435_RAW.tar` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-25-1/environment/data/GSE118435_RAW.tar) | 28170240 |
| `/app/data/GSE120741_Porto_ge_table.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-25-1/environment/data/GSE120741_Porto_ge_table.txt.gz) | 7492027 |
| `/app/data/GSE126078_CRPC.zip` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-25-1/environment/data/GSE126078_CRPC.zip) | 69044102 |
| `/app/data/data_clinical_patient_TCGA.txt` | [Open file](inputs/data/data_clinical_patient_TCGA.txt) | 387144 |
| `/app/data/data_mrna_seq_v2_rsem_TCGA.txt` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-25-1/environment/data/data_mrna_seq_v2_rsem_TCGA.txt) | 87308566 |
| `/app/data/data_mutations_TCGA.txt` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-25-1/environment/data/data_mutations_TCGA.txt) | 40061566 |

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
