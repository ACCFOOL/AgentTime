# QM9 force-field failure survey

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::physical_sciences__qm9_mmff94_forcefield_survey_1` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are surveying systematic failures of the MMFF94 molecular-mechanics force field
relative to B3LYP/6-31G(2df,p) reference geometries across the QM9 dataset.

## Variant
`base`: Five-phase MMFF94 vs QM9 force-field failure survey on the full QM9 dataset.

## Input
- QM9 archive (bz2-compressed tar of 130,831 XYZ files): `E:\agenthle\physical_sciences\qm9_mmff94_forcefield_survey_1\base\input\dsgdb9nsd.xyz.tar.bz2`
- Stream the archive with `tarfile.open(..., "r:bz2")`. Do not extract it on disk.

## Software
- Python 3.12 is on PATH (`python`).
- RDKit, NumPy, pandas, and matplotlib are pre-installed in the system Python.
- No internet access is required or permitted.

## Output Directory
Write every result file directly inside:

```
E:\agenthle\physical_sciences\qm9_mmff94_forcefield_survey_1\base\output
```

## What You Must Produce

The following 10 files under `E:\agenthle\physical_sciences\qm9_mmff94_forcefield_survey_1\base\output`:

1. `force_field_failures.csv` — Phase 1. For every QM9 molecule with exactly
   2 heteroatoms (O/N/F): embed one ETKDG conformer with `randomSeed=42`,
   MMFF94-optimize, measure the heteroatom–heteroatom distance, and compare
   to the QM9 B3LYP distance. Emit rows with `|Discrepancy_A| >= 1.0` using
   columns `Molecule_ID, SMILES, QM9_Dist_A, RDKit_Dist_A, Discrepancy_A`.
   Flush continuously so a crash late in the scan does not lose earlier rows.
2. `phase2_classified.csv` — Phase 2. For every Phase 1 row, run a 200-conformer
   ETKDGv3 search (`randomSeed=42`), MMFF94-optimize each conformer, pick the
   lowest-energy conformer, and measure its heteroatom distance. Classify
   `genuine_ff_failure` when the residual discrepancy (|global-min dist − QM9 dist|)
   >= 0.5 Å, otherwise `sampling_artifact`. Columns: `Molecule_ID, SMILES,
   QM9_Dist_A, Naive_MMFF94_Dist_A, Naive_Discrepancy_A, Global_Min_Dist_A,
   Global_Min_Energy_kcal, Residual_Discrepancy_A, Classification`.
3. `phase3_scaffold_analysis.json` — Phase 3. Murcko-scaffold decomposition and
   SMARTS-based functional-group tagging of the genuine failures. Mean/max/min
   residual discrepancy per scaffold and per functional group, plus the top-5
   worst molecules. Top-level keys: `survey_statistics`, `scaffold_analysis`,
   `top5_worst_molecules`, `all_genuine_failures`. **This JSON must not include
   QM9 molecule IDs** — identify molecules by SMILES and rank only.
4. `phase4_pes_results.json` — Phase 4. For each of the top-5 worst genuine
   failures ranked by residual discrepancy, run a constrained MMFF94 PES scan
   compressing the Phase 1 heteroatom pair from 8.0 Å down to 2.5 Å in 0.1 Å
   steps using `MMFFAddDistanceConstraint(relative=False, forceConstant=10000.0)`.
   Re-initialise the force field fresh at each step. Use the Phase 2 global-minimum
   geometry as the starting structure and RDKit indices after `AddHs`. Record
   the global minimum energy/distance, the quantum-forced energy at the exact
   QM9 distance, the conformational snap distance (arg-max |d²E/dd²|), the snap
   energy drop, and ΔE (quantum-forced − global-min). Top-level keys `rank_1`…
   `rank_5`, each with a `data` object containing `rank, molecule_id,
   canonical_isomeric_smiles, heteroatom_pair, qm9_heteroatom_distance,
   mmff94_global_min_distance, mmff94_global_min_energy, quantum_forced_energy,
   conformational_snap_distance, snap_energy_drop, delta_e`.
5. `pes_scan_rank1.png`, `pes_scan_rank2.png`, `pes_scan_rank3.png`,
   `pes_scan_rank4.png`, `pes_scan_rank5.png` — one PES plot per top-5 molecule.
6. `phase5_final_report.json` — Phase 5. Top-level keys `survey_statistics`,
   `scaffold_analysis`, `top5_characterization`, `top5_pes_summary`. The
   `top5_characterization` object must split the top-5 into
   `short_qm9_distance_molecules` (QM9 heteroatom distance < 3.5 Å) and
   `long_qm9_distance_molecules` (≥ 3.5 Å), plus a `failure_mode_distinction`
   text field explaining what physically distinguishes the two groups.

## Runtime Expectations
- Wall-clock budget: roughly 12–16 hours end to end. Phase 2 dominates
  (200-conformer search over ~635 candidates).
- Peak memory is observed in Phase 2 (~50–100 MB per molecule during
  conformer generation).
- Do not attempt to parallelise with OS-level process spawning inside the
  same Python process — sequential per-molecule processing is sufficient.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

First validate ten required artifacts, including five phase-4 PNGs, parseable CSV/JSON, the phase-2 classification column, phase-4 ranks 1-5 with valid SMILES/data blocks, and four required phase-5 top-level keys. Failed structural gates yield zero. PNGs are checked for existence, not visual quality.
Reward=0.10*phase1+0.25*phase2+0.25*phase3+0.30*phase4+0.10*phase5; each phase is the mean of its implemented Boolean checks.
Phase 1 checks row count within 10, Discrepancy_A>=1, and distances/discrepancies within 0.005 for overlapping IDs among the first ten reference rows; at least one overlap is required for those spot-check aggregates. Phase 2 checks genuine/artifact counts within 5, fraction within 0.01, and the reference top five: global-minimum distance within 0.010, energy within 0.10, residual within 0.010, and classification. Phase 3 checks counts/fraction, major scaffold, ordered top-five functional groups, top-five SMILES set, and sorted residual values.
Phase 4 has ten checks per rank: canonical SMILES, an unordered heteroatom pair, seven numeric fields, and PNG existence. Numeric tolerances are qm9_dist 0.001, global_min_dist 0.010, global_min_energy 0.10, quantum_forced_energy 0.10, snap_distance 0.10, snap_energy_drop 0.20, and delta_e 0.15.
Phase 5 checks scanned count within 100, candidates within 10, genuine/artifact counts within 5, fraction within 0.01, scaffold/functional-group summaries, short/long group sets, and agreement of the complete top-five block. Compare against hidden reference analyses. Do not add penalties for task-prose constraints that the verifier does not implement.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **1 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/dsgdb9nsd.xyz.tar.bz2` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/physical_sciences/qm9_mmff94_forcefield_survey_1/base/input/dsgdb9nsd.xyz.tar.bz2) | — |

## Execution Environment

Windows QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
