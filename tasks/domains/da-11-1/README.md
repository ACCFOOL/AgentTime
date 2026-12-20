# Celiac-disease cell communication

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::da-11-1` · BiomniBench-DA

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

<!-- TASK_ID: da-11-1 -->

# Task: KIR+CD8+ T Cells in Autoimmune Diseases - DA-11-1

## Question

Analyze the single-cell RNA-seq data from the inflamed tissues of celiac disease (CeD) patients to infer cell-cell communication networks, specifically focusing on ligand-receptor interactions between KIR+CD8+ T cells and pathogenic gliadin-specific CD4+ T cells. Identify the top signaling pathways, beyond the established MHC-I interaction, that are predicted to mediate the suppressive function and cytotoxic targeting observed in the in vitro assays.

## Data Files

Single-cell RNA-seq cohort from the "KIR+CD8+ T cells suppress pathogenic T cells" study (Science; GSE193442), intestinal mucosal biopsies from 6 active-celiac-disease patients and 4 healthy controls.

- `GSE193442_RAW/`: Per-sample gene × cell count matrices. Contains 10 gzipped tab-separated text files, one per sample:
  - 6 celiac-disease samples: `GSM5820724_MS01092019_counts.txt.gz` through `GSM5820729_MS9020_counts.txt.gz` (MS-prefixed mucosa-sample IDs).
  - 4 healthy controls: `GSM5820730_HC11_counts.txt.gz` through `GSM5820733_HC14_counts.txt.gz`.
  - Format per file: header row lists cell barcodes (e.g., `AAACCTGAGACCTAGG.1`); subsequent rows are one gene per row with integer UMI counts. Orientation: genes × cells.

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

RUBRIC: DA-11-1

# Rubric for Q1: Cell-Cell Communication Analysis

Total Points: 100/100

Notes: This rubric evaluates implementation of a complete cell-cell communication analysis pipeline using single-cell RNA-seq data. Excellence is shown by correct data preprocessing, accurate cell type identification with proper marker genes, rigorous ligand-receptor interaction analysis, and biologically sound pathway interpretation.

CRITERIA (8):

Criterion 1: Data Loading and Quality Control

    Description: Assesses correct loading of scRNA-seq count matrices and implementation of quality control filtering.
    Levels: A=12 B=6 C=0
      [A]: Correctly loads count matrices from GEO data files (handles gzip or text format), calculates quality control metrics including mitochondrial gene percentage, total counts per cell, and genes detected per cell, implements filtering thresholds (e.g., minimum genes per cell ≥200, minimum cells per gene ≥3, optionally filters high mitochondrial percentage cells), reports pre-filtering and post-filtering cell and gene counts, and correctly handles multiple samples or batches if present.

      [B]: Loads data correctly but implements incomplete QC (missing mitochondrial filtering or uses only one QC metric), applies filtering but with arbitrary or missing thresholds, does not report filtering statistics, or has issues handling multiple samples.

      [C]: Fails to load data correctly, provides no QC filtering, or filtering is so aggressive/lenient that it invalidates downstream analysis.

Criterion 2: Normalization, Dimensionality Reduction, and Clustering

    Description: Evaluates proper normalization, identification of highly variable genes, dimensionality reduction, and unsupervised clustering.
    Levels: A=13 B=7 C=0
      [A]: Normalizes counts to consistent depth (e.g., TPM-like normalization to 10,000 counts per cell or equivalent), applies log transformation, identifies highly variable genes with appropriate parameters, scales data before PCA, performs PCA with sufficient components (e.g., 30-50 PCs), computes neighborhood graph using appropriate number of neighbors and PCs, generates UMAP or t-SNE embedding for visualization, and performs clustering (Leiden, Louvain, or equivalent) with reasonable resolution parameter.

      [B]: Implements most steps but with methodological gaps (e.g., no data scaling before PCA, insufficient PCA components, skips highly variable gene selection, inappropriate neighborhood parameters, or no clustering performed).

      [C]: Missing critical normalization step, no dimensionality reduction, or workflow is incorrect making downstream analysis invalid.

Criterion 3: Marker Gene Selection and Expression Scoring

    Description: Assesses definition of comprehensive marker gene sets and calculation of cell type scores.
    Levels: A=15 B=8 C=0
      [A]: Defines comprehensive marker gene sets including CD8+ T cell markers (CD8A, CD8B, CD3D, CD3E, CD3G or similar), CD4+ T cell markers (CD4, CD3 genes), KIR family genes (at least 5-6 KIR genes from KIR2DL, KIR2DS, KIR3DL, KIR3DS families), cytotoxic markers (GZMB, PRF1, GNLY, NKG7 or similar granzymes/perforin), and gliadin-specific or activated CD4+ markers (multiple genes such as TNFRSF9, CD40LG, IFNG, IL2, IL21, CD69, CD25, HLA-DR family), calculates marker scores using appropriate method (Scanpy's score_genes, mean expression, or UCell-like scoring), and validates that marker genes are expressed in the dataset.

      [B]: Provides marker genes but with incomplete sets (e.g., only 2-3 KIR genes, missing cytotoxic markers for CD8+ validation, or uses only 1-2 CD4+ activation markers), calculates scores but method is suboptimal or not clearly described, or does not verify marker gene expression in dataset.

      [C]: Uses incorrect or highly incomplete marker sets (e.g., only CD8A for CD8+ cells, no KIR genes), fails to calculate marker scores, or marker genes are mostly absent from dataset.

Criterion 4: Cell Type Identification and Annotation

    Description: Evaluates accurate identification of KIR+CD8+ T cells and gliadin-specific CD4+ T cells using thresholding and criteria combination.
    Levels: A=15 B=8 C=0
      [A]: Uses data-driven thresholds to define positive cells (percentile-based cutoffs e.g., 70th-80th percentile, or statistical methods), correctly combines multiple criteria for KIR+CD8+ identification (requires CD8+ AND KIR expression, optionally with cytotoxic marker support), correctly combines criteria for gliadin-specific CD4+ identification (requires CD4+ AND activation/gliadin-response markers), reports final cell counts for both populations (ideally with percentages of total cells), and validates that identified populations are biologically reasonable (sufficient cells identified, not all or none).

      [B]: Uses thresholds but they are arbitrary/fixed rather than data-driven, incompletely combines criteria (e.g., only requires CD8+ without KIR for "KIR+CD8+" designation), reports cell counts but without validation of reasonableness, or identifies only one of the two required populations.

      [C]: Uses biologically implausible identification criteria, fails to identify both required cell populations, or cell counts suggest identification failure (zero cells or suspiciously all cells).

Criterion 5: Ligand-Receptor Interaction Analysis

    Description: Assesses implementation of ligand-receptor interaction analysis including database, scoring method, directionality, and statistical validation.
    Levels: A=25 B=13 C=0
      [A]: Constructs or uses a comprehensive ligand-receptor database covering relevant pathways (cytokine signaling, death receptor signaling, coinhibitory pathways, TGF-beta signaling, costimulatory interactions, interferon signaling, TNF superfamily - at least 4-5 major pathway categories), explicitly excludes MHC-I interactions (HLA-A/B/C with KIR receptors), implements directional interaction scoring calculating separate scores for KIR+CD8+ → Gliadin-CD4+ and Gliadin-CD4+ → KIR+CD8+ directions, uses appropriate scoring method (mean product of ligand expression in sender × receptor expression in receiver, or percent-expressed-weighted approach, or equivalent), includes statistical validation (permutation test, comparison to background, or significance testing), filters interactions by expression threshold or statistical significance, and generates structured output with LR pair names, pathway annotations, directional scores, and significance indicators.

      [B]: Uses ligand-receptor database but limited pathway coverage (only 2-3 pathway categories), does not explicitly filter MHC-I interactions, implements scoring but without clear directionality (only total/bidirectional scores), uses overly simple scoring without statistical validation, does not filter for expression/significance leading to many low-confidence results, or output lacks clear structure.

      [C]: Does not implement proper LR interaction analysis, uses wrong approach (generic correlation without LR knowledge), fails to analyze KIR+CD8+ to Gliadin-CD4+ communication, or results lack pathway annotations.

Criterion 6: Pathway-Level Analysis and Ranking

    Description: Evaluates aggregation of LR interactions into pathways and identification of top pathways mediating suppression and cytotoxicity.
    Levels: A=15 B=8 C=0
      [A]: Groups ligand-receptor pairs by pathway annotations (e.g., groups all TGF-beta LR pairs, all death receptor pairs, etc.), calculates pathway-level summary statistics (total pathway score summing LR scores, mean pathway score, and/or count of significant interactions per pathway), ranks pathways by scores or significance, explicitly categorizes or highlights pathways relevant to suppressive function (TGF-beta signaling, IL-10 signaling, coinhibitory pathways like PD-1/PD-L1, CTLA-4, LAG-3, TIGIT) versus cytotoxic function (death receptor signaling FAS/FASL or TRAIL/DR5, cytotoxic granule-related interactions, TNF-mediated cytotoxicity), and presents ranked list or table of top pathways beyond MHC-I.

      [B]: Groups interactions by pathway but categorization is incomplete, calculates pathway scores using only one metric without comprehensive summary, does not clearly distinguish suppressive vs cytotoxic pathway categories, or rankings lack biological relevance to the question.

      [C]: Does not perform pathway-level aggregation (only individual LR pairs without grouping), fails to rank pathways, or pathway analysis is absent.

Criterion 7: Biological Interpretation and Constraint Adherence

    Description: Assesses biological interpretation quality, adherence to analysis constraints (sender-receiver directionality, exclusion of MHC-I), and mechanistic explanation.
    Levels: A=5 B=3 C=0
      [A]: Explicitly focuses on KIR+CD8+ → Gliadin-CD4+ communication as primary direction of interest, demonstrates exclusion of MHC-I interactions from top results, provides mechanistic interpretation of how identified pathways mediate suppressive function (e.g., TGF-beta or coinhibitory ligands suppress CD4+ activation/proliferation) and cytotoxic targeting (e.g., death receptors or granzyme pathways enable killing of CD4+ cells), and connects findings to experimental context (CeD, gliadin-specific responses).

      [B]: Partially addresses sender-receiver constraint but analysis is unfocused (includes bidirectional without emphasis on KIR+CD8+ → CD4+), mentions MHC-I exclusion but not clearly demonstrated, identifies pathways but without mechanistic explanation, or interpretation is generic not specific to CeD context.

      [C]: Ignores sender-receiver constraint, prominently includes MHC-I interactions despite instructions, fails to interpret pathways biologically, or interpretation contradicts T cell biology.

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

There are **10 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/app/data/GSE193442_RAW/GSM5820724_MS01092019_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820724_MS01092019_counts.txt.gz) | 10657215 |
| `/app/data/GSE193442_RAW/GSM5820725_MS08162018_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820725_MS08162018_counts.txt.gz) | 9872472 |
| `/app/data/GSE193442_RAW/GSM5820726_MS09102018_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820726_MS09102018_counts.txt.gz) | 12332649 |
| `/app/data/GSE193442_RAW/GSM5820727_MS11132018_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820727_MS11132018_counts.txt.gz) | 12118557 |
| `/app/data/GSE193442_RAW/GSM5820728_MS658_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820728_MS658_counts.txt.gz) | 10633692 |
| `/app/data/GSE193442_RAW/GSM5820729_MS9020_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820729_MS9020_counts.txt.gz) | 9757930 |
| `/app/data/GSE193442_RAW/GSM5820730_HC11_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820730_HC11_counts.txt.gz) | 8997435 |
| `/app/data/GSE193442_RAW/GSM5820731_HC12_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820731_HC12_counts.txt.gz) | 10269329 |
| `/app/data/GSE193442_RAW/GSM5820732_HC13_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820732_HC13_counts.txt.gz) | 10808431 |
| `/app/data/GSE193442_RAW/GSM5820733_HC14_counts.txt.gz` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-11-1/environment/data/GSE193442_RAW/GSM5820733_HC14_counts.txt.gz) | 10808967 |

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
