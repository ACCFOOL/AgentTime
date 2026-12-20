# Execution Environments

[← README](../README.md) · [Task specifications](../tasks/README.md) · [Task construction](task-construction.md) · [Execution guide](running.md)

AgentTime separates the **host controller**, **agent harness and model**, and **task environment**. Models are accessed through APIs; the task's programs, data and application state live in an isolated container, VM or document world. Harbor coordinates execution, time accounting, artifact preservation and verification.

## Execution Architecture

```mermaid
flowchart TD
    H[Linux host: Harbor and budget controller] --> A[Agent harness]
    A <--> M[Model API through configured provider route]
    A <--> C[Linux task container]
    A <--> V[QEMU guest: Windows or Linux]
    A <--> W[Document world or research service]
    H --> T[Charged clock and deadline enforcement]
    T --> A
    C --> O[Preserved task outputs]
    V --> O
    W --> O
    O --> E[Task-specific verification]
```

The branches are alternative task integrations, not environments that every run launches together. The harness handles model messages, tool dispatch and execution records. The model chooses actions. The controller enforces the time budget independently of whether the model follows the instruction.

The public runner requires **Python 3.12 or later on the host**. Task-side software versions differ: for example, the Great Expectations task recipe uses Python 3.11, while the QM9 task instruction specifies Python 3.12. Host and guest versions must not be treated as interchangeable.

## Environments by Task Source

| Task source | Execution arrangement | How the agent accesses the task |
| :--- | :--- | :--- |
| LHTB — 40 tasks | Task-specific Linux Docker containers | Shell, local code/data, scientific programs and interactive CLIs |
| ALE — 12 tasks | 10 QEMU guests and 2 Linux Docker adaptations in the inspected archived batch | Guest terminal/application tools, staged assets and task-local launchers |
| BiomniBench-DA — 6 tasks | Linux analysis containers with Python and R | Local scientific datasets and analysis packages |
| HealthAgentBench — 6 tasks | Task-specific Linux data/image containers | Patient/trial files, EHR tables or whole-slide images and a defined submission file |
| APEX-Agents (law) — 12 tasks | Agent container plus an isolated document/application world | MCP document, filesystem and application tools |
| DeepResearchBench — 6 tasks | Agent container plus designated research services | Search/page-reading tools and a local report workspace |

Every [task page](../tasks/README.md) links to `environment.json`, which records its configuration source, declared resources and any inspected run overrides. These fields document configuration, not measured host performance or resource equality across all historical runs.

<a id="lhtb-containers"></a>
## LHTB Containers

Each task has its own Docker recipe and working project. Most projects use `/app`; the full instruction gives the authoritative paths. Dependencies include Python libraries, task-specific CLIs and, where required, installed scientific solvers. Agents repair or extend the supplied implementation, execute a tool-driven task, or produce the requested files.

All **40 Dockerfile recipes** are linked from the task pages. The corresponding instruction files match the archived experiment instructions. Declared resources range from 1–4 CPUs and 1–8 GiB RAM; the most common declaration is 2 CPUs and 4 GiB RAM (32 tasks). These are task-package defaults, not a claim that the scheduler assigned identical effective resources to every run.

For example, [Great Expectations audit](../tasks/lhtb/great-expectations-audit/README.md) uses `python:3.11-slim`, installs Great Expectations 0.18.21 and pandas 2.2.3, copies its project into `/app`, and requires eight audit outputs. [SPICE regression](../tasks/lhtb/spice-ephemeris-regression/README.md) instead relies on pinned NAIF kernels and SPICE calculations. The software is chosen for each task, rather than installing one generic environment for all tasks.

The recipes document the build; the original LHTB environment files, including project/data build contexts, are published under each task's `inputs/environment/` directory. Image tags in `environment.json` are recorded configuration values, not guarantees that an image is publicly downloadable.

<a id="ale-environments"></a>
## ALE Containers and Virtual Machines

The archived Codex 30-minute configurations were inspected on the ALE server. They distinguish the following arrangements:

| Task | Recorded environment | Task software/input arrangement |
| :--- | :--- | :--- |
| [Navigation-switch repair](../tasks/ale/engineering__kicad_navswitch_library_integration_release_002/README.md) | Windows QEMU VM | KiCad project, local symbol/footprint libraries and datasheets |
| [Ibex signoff](../tasks/ale/engineering__openroad_sky130_ibex_pnr_signoff/README.md) | Linux QEMU VM | OpenROAD flow and a staged starter workspace |
| [PCB layout](../tasks/ale/engineering__pcb_layout_kicad_1/README.md) | Windows QEMU VM | KiCad schematic and board-design workflow |
| [Tabletop reconstruction](../tasks/ale/engineering__robotics_blender_tabletop_reconstruction/README.md) | Windows QEMU VM | Blender launcher, floor plan, reference render and meshes |
| [ECG classification](../tasks/ale/health_medicine__ecg_rhythm_conduction_ptbxl/README.md) | Windows QEMU VM | WFDB waveforms, row IDs, label glossary and output template |
| [SimGlucose controller](../tasks/ale/health_medicine__simglucose_safe_basal_control_instance_1/README.md) | Linux Docker adaptation | Pinned base with staged controller API, public evaluator and dependencies |
| [Silicon GW calculation](../tasks/ale/physical_sciences__computational_materials_science/README.md) | Linux Docker adaptation | Pinned base with Quantum ESPRESSO/BerkeleyGW preparation |
| [SAR table extraction](../tasks/ale/physical_sciences__lenacapavir_sar_table2_extraction/README.md) | Windows QEMU VM | PDF, editor and Python launchers |
| [QM9 survey](../tasks/ale/physical_sciences__qm9_mmff94_forcefield_survey_1/README.md) | Windows QEMU VM | Python 3.12, RDKit and the QM9 archive |
| [Character reconstruction](../tasks/ale/visual_media__blender_character_reconstruction_from_multiview_01/README.md) | Windows QEMU VM | Blender and five reference views |
| [Human-mesh animation](../tasks/ale/visual_media__human_mesh_animation_reproduction/README.md) | Windows QEMU VM | Blender 4.3, character mesh and reference video |
| [UV reproduction](../tasks/ale/visual_media__uv_reproduction/README.md) | Windows QEMU VM | Blender, source geometry and reference renders |

The QEMU adapter keeps orchestration on the host and task effects in the guest. Windows task paths typically begin with `E:\agenthle\`; Linux ALE paths use `/media/user/data/agenthle/`. The adapter forwards commands and image/application interactions to the appropriate guest rather than executing task operations against the host filesystem.

For SimGlucose and computational materials science, the original task instructions refer to Linux VMs. The archived run configurations use Docker, and their metadata explicitly describes an official pinned base with task dependency preparation, rather than exact native-environment parity. The task pages preserve the original wording and document the adaptation separately.

Task metadata declares 4–8 CPUs and 16–32 GiB RAM. The inspected run configurations also contain memory overrides of 6 or 10 GiB. Both are preserved in `environment.json`; determining actual guest allocation requires the provider's launch evidence, so neither value is silently substituted for the other.

In the serial-verification integration, the runner exports the configured submission surface, releases the agent guest, and then acquires a separate verifier environment. This preserves the output for checking while avoiding simultaneous agent/verifier guests. See [`SerialVerifierTrial`](../adapters/ale/migration/serial_verifier_trial.py) and [`AleQemuEnvironment`](../adapters/ale/migration/vm_environment.py).

<a id="biomedical-analysis"></a>
## Biomedical Analysis

BiomniBench-DA tasks run in Linux containers with scientific datasets staged locally. The [prepared base recipe](environment-recipes/biomni-base.Dockerfile) uses Ubuntu 24.04, Python and R, with numerical/statistical libraries and common single-cell/bioinformatics packages. Individual task images can add dependencies; the stored image tags identify those variants. The archived task configurations declare 2 CPUs and 16 GiB RAM.

The instruction describes the actual data schema, not just the scientific question. For example, [DA-6-5](../tasks/domains/da-6-5/README.md) specifies the workbook sheet, comment rows and assay/tissue/timepoint columns. [DA-20-4](../tasks/domains/da-20-4/README.md) identifies the HDF5 gene-count matrix, metadata and R I/O helpers. The agent writes `/app/trace.md` and `/app/answer.txt` using the supplied data.

<a id="health-data-tasks"></a>
## Health Data Tasks

HealthAgentBench uses separate task-specific Linux images. Trial matching stages a patient note and candidate trial XML files; the EHR task stages gzipped tables with row identifiers; pathology tasks expose a whole-slide image and a grid-coordinate submission contract. The inspected task configurations declare 2 CPUs, with 2 GiB RAM for trial matching, 4 GiB for EHR quality, and 8 GiB for pathology.

The [base preparation recipe](environment-recipes/health-base.Dockerfile) includes Python, tabular-data libraries and image/slide readers such as OpenSlide. The particular task instruction determines the input and output schema. These are benchmark data environments, not access to a live clinical system.

<a id="document-worlds"></a>
## Document Worlds

APEX-Agents law tasks separate the local agent container from the document/application world. World MCP tools access project files relative to `/`; the world `code_exec` tool uses `/filesystem/`. Local `/workspace` is not a substitute for the project filesystem and hosts the budget helper. Task instructions specify whether the deliverable is a chat reply, an edit to an existing agreement, or a new document.

The archived agent-container configurations declare 2 CPUs and 2 GiB RAM and a `world` MCP endpoint. Those are agent-container resources, not a measurement of the separate world service's resources. Documents and applications must be prepared for the selected task instance before execution.

<a id="research-tasks"></a>
## Research Tasks

DeepResearchBench gives the agent a research question and designated web-search/page-reading tools, including the research world service. The agent container has a report workspace; its archived configuration declares 2 CPUs and 2 GiB RAM. The report must be saved as UTF-8 Markdown at `/workspace/report.md` with source URLs. Partial work may be saved there during execution.

Direct shell internet access is unavailable in this configuration. Research proceeds through the permitted tools, which also apply restrictions on benchmark-answer and reference-material access. A task's date range, when specified, remains part of its instruction.

## Network and Model Access

Task-network access and model API access are separate. Provider authentication is configured outside task data. Qwen and DeepSeek deployments use a host-managed model route or gateway; the task environment receives the route needed for the agent rather than a published copy of provider credentials.

The LHTB runtime includes model-only egress support. Domain task configurations disallow general internet access while enabling the required world/research service. ALE task metadata can contain `allow_internet=true`; that declaration does not override instruction-level restrictions, such as the QM9 prohibition on internet access. Package flags, deployment-level routing and task rules must be considered together. The generic CLI alone does not recreate every historical network policy.

<a id="what-agenttime-adds"></a>
## What AgentTime Adds

| Implementation | Function |
| :--- | :--- |
| [Budget contract and time helper](../runtime/harbor/src/harbor/trial/time_budget.py) | Append budget instructions, maintain charged-time state and expose the agent-visible clock |
| [Harbor trial lifecycle](../runtime/harbor/src/harbor/trial/trial.py) | Coordinate agent execution, termination, verification and records |
| [Codex integration](../runtime/harbor/src/harbor/agents/installed/codex.py) | Run Codex and retain its native execution evidence |
| [Qwen hooks](../adapters/qwen_flash/qca/trial_hooks.py) and [DeepSeek hooks](../adapters/deepseek/dsh/trial_hooks.py) | Integrate the agent-specific runtime and time-budget instruction |
| [Qwen budget changes](../adapters/qwen_flash/qca/dynamic.py) and [DeepSeek budget changes](../adapters/deepseek/dsh/dynamic.py) | Coordinate the revised budget and model-facing T3 notification |
| [ALE VM adapter](../adapters/ale/migration/vm_environment.py) | Stage the task and connect host orchestration to the guest |
| [ALE serial verification](../adapters/ale/migration/serial_verifier_trial.py) | Preserve outputs and sequence agent/verifier environments |
| [Domain adapters](../adapters/domains/) | Connect task-specific document, research and health-data environments |

Planning, model inference, ordinary tools, retries and agent-run tests consume charged execution time. Environment setup and controller-authorized verification are excluded. T3 requires the clock, timeout and delivered notification to reflect the same change. Native messages, tool returns, clock readings, artifacts and controller records support subsequent analysis.

## Running and Reproduction

Use the [execution guide](running.md) after preparing the required task assets and environment. The public fixed-budget entry point defaults to Codex in Docker; it does not provision all VM images, task datasets or world services. The [task-construction guide](task-construction.md) describes package composition and the distinction between source task defaults and experiment budgets.

The resource figures above are grounded in stored task configurations and the identified archived ALE batch. They are not host-throughput measurements, GPU-inference specifications or a complete historical hardware manifest. The released source and task specifications support inspection of the setup; a clean-machine reconstruction of every environment still requires the external assets and deployment dependencies.
