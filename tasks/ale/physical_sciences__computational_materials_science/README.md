# Silicon GW band-gap calculation

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::physical_sciences__computational_materials_science` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are a computational materials scientist working on a Linux VM.

## Your Task
Compute the indirect GW quasiparticle band gap of bulk silicon from the staged structure and pseudopotential.

## Input Files
- Silicon structure: `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/input/silicon/silicon.vasp`
- Silicon pseudopotential: `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/input/silicon/Si.UPF`

## Software
Use the task-local launcher shortcut staged here:
- `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/software/launch_qe_bgw.sh`

Run Quantum ESPRESSO and BerkeleyGW commands through the launcher, for example:
- `bash /media/user/data/agenthle/physical_sciences/computational_materials_science/base/software/launch_qe_bgw.sh pw.x ...`
- `bash /media/user/data/agenthle/physical_sciences/computational_materials_science/base/software/launch_qe_bgw.sh epsilon.cplx.x ...`
- `bash /media/user/data/agenthle/physical_sciences/computational_materials_science/base/software/launch_qe_bgw.sh bash` to open a shell with the QE/BerkeleyGW PATH set

You may also use Python, shell utilities, and editors available on the VM.

## Benchmark Workflow Settings
- Run QE SCF and NSCF/bands calculations, then `pw2bgw`, BerkeleyGW `epsilon`, `sigma`, and `inteqp`.
- Use approximately `5x5x5` wavefunction k-point sampling, a `10 Ry` dielectric cutoff, and about `39` GW summation bands.
- Set `OMP_NUM_THREADS=1` and use no more than four MPI ranks, for example `mpirun -np 4`.
- Report the converged DFT and GW indirect gaps, identify the VBM and CBM locations, and demonstrate the quasiparticle gap opening.

## What You Must Do
1. Create the missing Quantum ESPRESSO and BerkeleyGW input decks from scratch.
2. Run the complete silicon GW workflow using the staged structure and pseudopotential.
3. Save the required outputs exactly under `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/output/silicon`.

## Required Output Files
- `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/output/silicon/bandstructure.dat`
- `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/output/silicon/eqp.dat`
- `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/output/silicon/bandstructure_inteqp.png`

Do not write outputs outside `/media/user/data/agenthle/physical_sciences/computational_materials_science/base/output`.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

Require silicon/bandstructure.dat, eqp.dat, and bandstructure_inteqp.png. Data must be nonempty, numeric tables parseable with finite values, and the image in PNG format. Failed submission gates yield zero. Missing reference data raises an infrastructure exception in the shared verifier.
Define I(x;[a,b],w)=1 inside [a,b], decreasing linearly outside by distance_to_nearest_endpoint/w, floored at zero. Reward is 0.25*I(DFT_gap;[0.50,0.70],0.20)+0.35*I(GW_gap;[1.0,1.3],0.25)+0.20*topology+0.10*I(GW_gap-DFT_gap;[0.35,1.0],0.35)+0.10*eqp_plausibility.
Topology averages I(d;[0,0.08],0.16) for DFT/GW VBM-to-Gamma and CBM-to-Delta-line distances. eqp_plausibility=0.5*I(sorted_absolute_corrections[floor(n/2)];[0.05,2.5],1.0)+0.5*fraction(abs(correction)<=5). Clip to [0,1] and round to six decimals. The pass threshold is 0.70.
This scores physical feature ranges rather than exact reference-table equality. The shared verifier was hash-matched to the generated server-official-materials-v3 evaluation package (SHA-256 99f25850db67827c1b254f73d23f975942bd2f80d893cef04774b5cbdf3286a8).

[Machine-readable criteria and source provenance](scoring_criteria.json). [Verified scoring parameters](../../scoring_source_checks.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

There are **7 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/MoSe2-BSE/Mo.soc.upf` | [Open file](inputs/input/MoSe2-BSE/Mo.soc.upf) | 398360 |
| `input/MoSe2-BSE/MoSe2.vasp` | [Open file](inputs/input/MoSe2-BSE/MoSe2.vasp) | 322 |
| `input/MoSe2-BSE/Se.soc.upf` | [Open file](inputs/input/MoSe2-BSE/Se.soc.upf) | 286567 |
| `input/silicon-BSE/Si.UPF` | [Open file](inputs/input/silicon-BSE/Si.UPF) | 224985 |
| `input/silicon-BSE/silicon.vasp` | [Open file](inputs/input/silicon-BSE/silicon.vasp) | 216 |
| `input/silicon/Si.UPF` | [Open file](inputs/input/silicon/Si.UPF) | 224985 |
| `input/silicon/silicon.vasp` | [Open file](inputs/input/silicon/silicon.vasp) | 216 |

## Execution Environment

The original instruction describes a Linux VM. The inspected experiment used a Docker adaptation; the original task text is retained above.

Linux Docker adaptation. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
