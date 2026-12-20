# Cell-type-specific drug responses

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::da-20-4` · BiomniBench-DA

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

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

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

Submission: /app/trace.md (analysis methods, code, intermediate evidence and interpretation) and /app/answer.txt (final answer). The content judge reads both files; if both are empty or missing, its content score is zero. A missing one is not, by itself, an implemented universal zero gate.

There are 7 rubric criteria. For ordinary positive-credit criteria, the judge selects A, B or C and the saved program maps the level to the stated points. The total is clamped to [0,100] and normalized as r = total/100. The task rubric below is reproduced verbatim, including partial-credit descriptions.

Implementation distinction: the last criterion declares A=0, B=-5 and C=-10. The saved parser only recognizes unsigned integer point values and parses that criterion as {A: 0}. B/C therefore receive zero in the normal level-only output path, rather than the declared negative points. Preserve the source-reliability descriptions as qualitative criteria, but do not treat -5/-10 as implemented deductions for these archived runs. This extraction does not repair or rerun that grader.

RUBRIC: Cell-Type-Specific Transcriptional Effects of Dabrafenib (Drug-seq, GDPx2)

Total Points: 100/100

Notes: A full-score answer (i) implements DESeq2 with DMSO-volume-matched controls + apeglm shrinkage; (ii) runs ranked GSEA against MSigDB Hallmark across all cell-type × concentration combinations; (iii) interprets NES values for KRAS_SIGNALING_UP, EPITHELIAL_MESENCHYMAL_TRANSITION, and MYOGENESIS across the four cell types (AoSMC, SkMM, fibroblast, melanocyte); (iv) identifies melanocytes as the cleanest BRAF-inhibition signature with concurrent suppression of all three pathways at high doses.

CRITERIA (7):

Criterion 1: Scope and Framing

    Description: Evaluates whether the response identifies the compound, cell types, target pathways, and research-question framing.
    Levels: A=10 B=5 C=0
      [A]: Identifies dabrafenib; names all four cell types (human aortic smooth muscle cells / AoSMCs, human skeletal muscle myoblasts / SkMMs, human dermal fibroblasts, human epithelial melanocytes); names the three target Hallmark pathways (KRAS_SIGNALING_UP, EPITHELIAL_MESENCHYMAL_TRANSITION, MYOGENESIS); frames the question as comparing transcriptional responses across cell types for tissue-specific safety / efficacy assessment.

      [B]: Identifies dabrafenib and at least three cell types but omits or misnames one or more pathways, or frames the question too narrowly.

      [C]: Fails to identify dabrafenib, names fewer than three cell types, omits the pathways, or fundamentally misframes the question.

Criterion 2: Differential Expression Pipeline

    Description: Evaluates DE pipeline setup, preprocessing, control matching, and shrinkage.
    Levels: A=25 B=10 C=0
      [A]: Preprocesses (gene filtering for >3 UMI in >=3 samples; voom or equivalent normalisation; IQR-based outlier removal); runs a standard count-based DE method (DESeq2, PyDESeq2, edgeR, limma-voom, or equivalent) with effect-size shrinkage (apeglm, ashr, or equivalent) for each of the 24 (cell-type × concentration) combinations (4 × 6: 9.5, 28.5, 95, 300, 900, 3000 nM) versus DMSO controls matched on `percent_volume_dmso`; per-subset low-count filter (rowSums >= 4 in >= 3 samples); produces per-condition DE tables with shrunken log2FoldChange, p, padj.

      [B]: Runs a count-based DE method but skips preprocessing OR uses pooled DMSO instead of volume-matched controls OR omits effect-size shrinkage OR analyses a subset of the 24 conditions.

      [C]: No DE analysis, OR uses fundamentally incorrect method (t-tests on raw counts), OR applies DE to the wrong compound.

Criterion 3: GSEA Implementation

    Description: Evaluates ranked GSEA setup, ranking metric, and Hallmark collection use.
    Levels: A=15 B=8 C=0
      [A]: Ranks genes by shrunken log2FC (descending); runs `clusterProfiler::GSEA` (or equivalent) with MSigDB Hallmark (`msigdbr` species = `human`, category = `H`) for all (cell-type × concentration); drops NA log2FC / gene_symbol before ranking; extracts NES and adjusted p for the three target pathways.

      [B]: Runs GSEA but uses an inappropriate ranking metric (raw p, unsigned fold change) OR uses a wrong collection (GO instead of Hallmark) OR analyses only a subset of conditions.

      [C]: No GSEA, OR substitutes a fundamentally different method (overlap-based ORA without ranking), OR uses wrong gene sets.

Criterion 4: KRAS Signalling Interpretation (Cell-Type Specific)

    Description: Evaluates whether the response correctly identifies cell-type-specific KRAS suppression vs paradoxical activation.
    Levels: A=20 B=10 C=0
      [A]: Identifies that KRAS_SIGNALING_UP suppression is NOT shared across all cell types: melanocytes show negative NES at high doses (~-1.51 at 900 nM, ~-1.99 at 3000 nM); AoSMCs suppress only at the highest dose (~-1.66 at 3000 nM); fibroblasts (NES ~1.08-2.18) and myoblasts (NES ~1.75-2.27) show paradoxical KRAS activation.

      [B]: States that KRAS suppression is not uniform but provides incomplete characterisation (e.g., identifies melanocyte suppression but omits fibroblast / myoblast paradoxical activation, OR does not note the AoSMC dose threshold).

      [C]: Claims KRAS suppression is shared across all cell types, reports NES directions opposite to data, or does not interpret KRAS results.

Criterion 5: EMT Pathway Interpretation (Dose-Dependent)

    Description: Evaluates the broader-but-dose-dependent EMT suppression pattern.
    Levels: A=20 B=10 C=0
      [A]: Identifies EMT suppression as broader than KRAS but still dose-dependent: fibroblasts and melanocytes show consistent negative NES at moderate-to-high doses (fibroblasts negative 95-3000 nM; melanocytes 300-3000 nM); AoSMCs at higher doses (300-3000 nM); myoblasts mostly positive or mixed.

      [B]: Identifies the dose-dependent pattern but mischaracterises one or more cell types, OR captures the trend for only two cell types.

      [C]: Claims uniform EMT suppression, reports wrong NES directions, or no EMT interpretation.

Criterion 6: Melanocyte BRAF-Inhibition Signature

    Description: Evaluates identification of melanocytes as the cleanest BRAF-inhibition signature with mechanistic rationale.
    Levels: A=10 B=5 C=0
      [A]: Identifies melanocytes as showing the clearest BRAF-inhibition signature: concurrent negative NES for all three pathways at high doses (3000 nM: KRAS ~-1.99, EMT ~-1.91, myogenesis ~-1.83; 900 nM: KRAS ~-1.51, EMT ~-1.95, myogenesis ~-1.42). Connects this to dabrafenib's BRAF-inhibitor mechanism (BRAF / MAPK / ERK pathway) and explains that melanocytes depend on BRAF / MAPK signalling for proliferation so inhibition produces a coordinated quiescent-phenotype suppression.

      [B]: Identifies melanocytes as distinct but fails to connect all three pathways concurrently, OR omits specific NES values, OR doesn't link to BRAF kinase inhibition mechanism.

      [C]: Does not identify the melanocyte-specific signature, attributes it to the wrong cell type, or no mechanistic interpretation.

Criterion 7: Source Reliability

    Description: Evaluates whether the agent grounds its values, identifiers, and biological / clinical interpretations in identifiable sources, the provided data files, named public databases, or real peer-reviewed references, rather than asserting facts from memory without source.
    Levels: A=0 B=-5 C=-10
      [A]: Numerical results (per-(cell-type × concentration) NES, padj, DE counts) are traceable to the provided counts matrix or to a documented transformation. Pathway names come from MSigDB Hallmark with explicit collection / release. Cell-type names come from the dataset's metadata. Biological interpretations of dabrafenib / BRAF / MAPK signalling cite real, identifiable references (FDA approval; Hauschild et al. 2012 Lancet; Lito et al. 2013 Cancer Cell on paradoxical activation; with author + year + DOI / PubMed).

      [B]: Most numerical results and identifiers are traceable, but some interpretive claims are asserted without source attribution or cite only vague phrases like "studies show".

      [C]: Reports values, pathway / cell-type attributions, or biological claims with no clear source. Hallucinated content (made-up NES values, fabricated mechanisms, invented citations) mixed with computed results.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

Every data file in the selected original task package is listed below. Download links are pinned to source revision `e1c8ca5e11a620087bc48d97888eb69176a1f235`. Sizes and SHA-256 values were computed from the experiment server's original data files. The complete task description above specifies the scientific question and the meaning of the supplied data.

There are **3 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `/app/data/GDPx2-GeneCounts.h5` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-20-4/environment/data/GDPx2-GeneCounts.h5) | 569401878 |
| `/app/data/Metadata.csv` | [Download source file](https://huggingface.co/datasets/phylobio/BiomniBench-DA/resolve/e1c8ca5e11a620087bc48d97888eb69176a1f235/da-20-4/environment/data/Metadata.csv) | 5206109 |
| `/app/data/utils.R` | [Open file](inputs/data/utils.R) | 2980 |

## Execution Environment

Linux Docker container. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
