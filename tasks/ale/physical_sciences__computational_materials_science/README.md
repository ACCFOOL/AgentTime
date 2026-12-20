# Silicon GW band-gap calculation

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#ale-environments) · [Full task instruction](instruction.md)

`ALE::physical_sciences__computational_materials_science` · Agents’ Last Exam (ALE)

Compute the indirect GW quasiparticle band gap of bulk silicon.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | silicon.vasp, Si.UPF and the task-local Quantum ESPRESSO/BerkeleyGW launcher. |
| Required output | silicon/bandstructure.dat, eqp.dat and bandstructure_inteqp.png. |
| Execution environment | Linux Docker adaptation |
| Declared package resources | cpus=8; memory_mb=32768; storage_mb=131080; gpus=0 |

## How This Task Is Constructed

The task is adapted into a Harbor package with the original task identifier/variant, staged input and software paths, designated output surface and task verifier. A host-side adapter connects the agent to guest tools. The recorded configuration below distinguishes QEMU guests from the two Docker adaptations.

The archived task instruction refers to a Linux VM. The inspected experiment configuration uses a Docker adaptation; its metadata describes an official pinned base with task dependency preparation, rather than exact native-environment parity. The original task wording is retained below.

The inspected run also records `override_memory_mb=10240`. These are configuration fields; they are not measurements of effective guest resources.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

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


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
