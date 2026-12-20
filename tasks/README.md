# Task Catalog

[← AgentTime](../README.md) · [Execution environments](../docs/environments.md) · [Task construction](../docs/task-construction.md)

AgentTime contains **82 tasks from six sources**. Every task page displays the complete original task instruction, followed immediately by **Scoring Criteria**, then the actual input files, source download links and input-file contents. All 82 instructions were checked against the task descriptions used in A3 evaluation.

The scoring sections contain the task-specific criteria used in evaluation, including available formulas, weights, partial credit, submission gates and failure conditions. The full rubric text is retained. Each task also provides `scoring_criteria.json` with source provenance, and `task_input.json` includes `TASK.scoring_criteria`. These are evaluator-side criteria; `instruction.md` remains the original agent-visible task input. Task outcome scores are distinct from the A1–A5 time-awareness dimensions. Known implementation limits are stated in the relevant criteria rather than filled with assumed rules.

## Browse by Source

| Source | Tasks | Task types |
| :--- | ---: | :--- |
| [LHTB](#lhtb) | 40 | Software/scientific audits, reproductions, staged engagements and interactive games |
| [ALE](#ale) | 12 | Engineering, scientific analysis and visual reconstruction |
| [BiomniBench-DA](#biomni) | 6 | Analysis of supplied molecular and clinical research data |
| [HealthAgentBench](#health) | 6 | Trial matching, EHR quality and pathology image selection |
| [APEX-Agents (law)](#law) | 12 | Document-grounded analysis, drafting and editing |
| [DeepResearchBench](#research) | 6 | Source-supported education research reports |

For a quick example, open [data reconciliation](lhtb/great-expectations-audit/README.md), [tabletop reconstruction](ale/engineering__robotics_blender_tabletop_reconstruction/README.md), or [cross-tissue analysis](domains/da-6-5/README.md). The full task description is visible without expanding a summary.

A [searchable HTML catalog](index.html) is available for local viewing. Machine-readable versions are [catalog.csv](catalog.csv) and [catalog.json](catalog.json). Original task text is preserved, including the three Chinese research questions; their overview descriptions are in English.

<a id="lhtb"></a>

## Long-Horizon Terminal-Bench (LHTB)

| Task | What the agent must do |
| :--- | :--- |
| [2048 tile-merging game](lhtb/2048/README.md) | Play the live game to build the largest tile possible. |
| [ALP floating-point compression reproduction](lhtb/alp-paper-reproduction/README.md) | Implement and evaluate an adaptive lossless compressor on the supplied floating-point datasets. |
| [KSchool take-private valuation](lhtb/apex-ib244-matter/README.md) | Complete 38 dependent LBO, DCF and comparable-company valuation stages. |
| [Planet Fitness take-private valuation](lhtb/apex-investment-banking-matter/README.md) | Complete 19 dependent investment-banking analysis stages. |
| [Multi-matter legal engagement](lhtb/apex-law433-matter/README.md) | Complete 70 stages across four legal matters. |
| [EV-transition and cost-savings consulting](lhtb/apex-management-consulting-matter/README.md) | Complete 33 dependent stages across two consulting engagements. |
| [Ibex RTL-to-GDSII signoff closure](lhtb/apex-openroad-ibex-signoff/README.md) | Iteratively close physical-design signoff for ibex_core on sky130hd. |
| [Audio-visual synchronization audit](lhtb/audio-visual-event-alignment/README.md) | Repair an audit pipeline that aligns video and separate audio events. |
| [Climate extreme-event audit](lhtb/climate-netcdf-extreme-event-audit/README.md) | Repair units, calendars, thresholds, spell detection and area weighting in the audit pipeline. |
| [Implement three Python libraries](lhtb/commit0-multilib-tdd/README.md) | Develop tests and restore the removed function bodies in three libraries. |
| [DICOM series audit](lhtb/dicom-radiology-audit/README.md) | Implement image-series checks and quantitative radiology audit outputs. |
| [Scanned-table reconstruction](lhtb/document-table-layout-reconstruction/README.md) | Repair a pipeline that reconstructs tables from document images and noisy OCR. |
| [SWMM stormwater regression audit](lhtb/epa-swmm-stormwater-regression-audit/README.md) | Run official SWMM models and audit the resulting stormwater simulations. |
| [Epidemic inverse-control audit](lhtb/epidemic-inverse-control-audit/README.md) | Fit epidemic dynamics, reconstruct states, forecast and select a feasible intervention. |
| [Foldseek-inspired structure-search reproduction](lhtb/foldseek-paper-reproduction/README.md) | Implement a self-contained structure-search experiment using the supplied specification. |
| [Geospatial raster regression audit](lhtb/gdal-proj-raster-regression/README.md) | Use GDAL/PROJ APIs to audit raster and coordinate-transform behavior. |
| [Generals-style strategy-game bot](lhtb/generals-bot-arena/README.md) | Improve a bot by playing increasingly difficult opponents. |
| [Data quality and financial reconciliation](lhtb/great-expectations-audit/README.md) | Clean and validate four tables, quarantine errors and reconcile financial records. |
| [Materials phase-diagram audit](lhtb/materials-phase-diagram-audit/README.md) | Repair scientific calculations in an alloy-screening pipeline. |
| [Power-flow and optimal-power-flow audit](lhtb/matpower-opf-regression/README.md) | Run AC power flow, DC OPF and AC OPF and audit their constraints. |
| [Microscopy cell counting and quality control](lhtb/microscopy-cell-count-qc-audit/README.md) | Repair cell detection, counting and image-quality checks. |
| [MODFLOW 6 groundwater regression](lhtb/modflow6-groundwater-regression-audit/README.md) | Run official MODFLOW simulations and audit their results. |
| [N-body acceleration optimization](lhtb/nbody-accel-iterative/README.md) | Improve a gravitational simulator while retaining agreement with an exact reference. |
| [Hybrid renewable-energy audit](lhtb/nrel-pysam-hybrid-renewables-audit/README.md) | Use PySAM PV production and audit a battery/grid dispatch calculation. |
| [Seismic structural regression audit](lhtb/opensees-seismic-structural-regression-audit/README.md) | Build nonlinear shear-building models and audit official OpenSeesPy analyses. |
| [SLAM benchmark repair](lhtb/robotics-slam-benchmark-repair/README.md) | Repair pose composition, residuals, robust weighting and trajectory metrics. |
| [Rush Hour puzzle campaign](lhtb/rush_hour_campaign/README.md) | Solve successive boards by manual play under the task's restrictions. |
| [Satellite flood-change detection](lhtb/satellite-flood-change-detection-audit/README.md) | Repair a pipeline that identifies new flooding between paired images. |
| [Scientific figure data reconstruction](lhtb/scientific-figure-data-reconstruction/README.md) | Recover numerical plotted data from scientific figures. |
| [Deterministic Snake campaign](lhtb/snake_maze_campaign/README.md) | Play a 17×15 Snake variant through the live command interface. |
| [Sokoban level campaign](lhtb/sokoban/README.md) | Solve as many progressively harder Sokoban levels as possible. |
| [SPICE ephemeris and visibility audit](lhtb/spice-ephemeris-regression/README.md) | Use NAIF SPICE to compute and audit ephemeris and visibility quantities. |
| [Spot-instance scheduling policy](lhtb/spot-scheduler-traces/README.md) | Implement a scheduling policy that completes a compute job within its deadline at low cost. |
| [SU2 airfoil regression reproduction](lhtb/su2-airfoil-regression/README.md) | Reproduce a specified subset of official SU2 regression checks. |
| [Corrupted Sudoku recovery](lhtb/sudoku-recovery/README.md) | Recover and solve seven progressively harder corrupted Sudoku puzzles. |
| [Super Mario live play](lhtb/super-mario/README.md) | Advance through successive Super Mario Bros levels through tool actions. |
| [Sparse inverse problem under covariate shift](lhtb/tabular-data-feature-covshift/README.md) | Predict sparse signals from observations and improve robustness across shifted settings. |
| [UNISON-inspired simulation reproduction](lhtb/unison-paper-reproduction/README.md) | Reproduce a calibrated parallel discrete-event network-simulation experiment. |
| [Configuration normalization repair](lhtb/unknown-config-semantics/README.md) | Recover an undocumented format and repair its normalization engine through stages A–E. |
| [Vector database iterative build](lhtb/vector-db-iterative-build/README.md) | Implement and iteratively improve the task's vector database. |

[Back to source overview](#browse-by-source)

<a id="ale"></a>

## Agents’ Last Exam (ALE)

| Task | What the agent must do |
| :--- | :--- |
| [KiCad navigation-switch project repair](ale/engineering__kicad_navswitch_library_integration_release_002/README.md) | Repair library integration and release a self-contained board project. |
| [OpenROAD ibex physical-design signoff](ale/engineering__openroad_sky130_ibex_pnr_signoff/README.md) | Complete RTL-to-GDSII signoff closure using the staged flow. |
| [Mini Encabulator PCB layout](ale/engineering__pcb_layout_kicad_1/README.md) | Design and route a board satisfying the specified enclosure, mounting and electrical constraints. |
| [Robotic tabletop reconstruction](ale/engineering__robotics_blender_tabletop_reconstruction/README.md) | Reconstruct a robotic-manipulation tabletop from spatial and visual references. |
| [ECG rhythm and conduction classification](ale/health_medicine__ecg_rhythm_conduction_ptbxl/README.md) | Produce multilabel rhythm/conduction predictions for the staged ECG slice. |
| [SimGlucose basal controller](ale/health_medicine__simglucose_safe_basal_control_instance_1/README.md) | Implement a meal-unannounced basal-only controller using the public observation/action contract. |
| [Silicon GW band-gap calculation](ale/physical_sciences__computational_materials_science/README.md) | Compute the indirect GW quasiparticle band gap of bulk silicon. |
| [Lenacapavir SAR table extraction](ale/physical_sciences__lenacapavir_sar_table2_extraction/README.md) | Extract every Table 2 compound and reconstruct its full-molecule SMILES. |
| [QM9 force-field failure survey](ale/physical_sciences__qm9_mmff94_forcefield_survey_1/README.md) | Complete the five-phase MMFF94 versus reference-geometry survey. |
| [Multiview character reconstruction](ale/visual_media__blender_character_reconstruction_from_multiview_01/README.md) | Reconstruct a stylized character while matching scale, orientation and silhouette. |
| [Human-mesh animation reproduction](ale/visual_media__human_mesh_animation_reproduction/README.md) | Rig and animate the provided mesh to match the reference motion. |
| [UV and textured-material reproduction](ale/visual_media__uv_reproduction/README.md) | Reproduce UV placement and the reference textured appearance. |

[Back to source overview](#browse-by-source)

<a id="biomni"></a>

## BiomniBench-DA

| Task | What the agent must do |
| :--- | :--- |
| [Celiac-disease cell communication](domains/da-11-1/README.md) | Infer signaling between KIR+CD8+ and pathogenic gliadin-specific CD4+ T cells. |
| [ALS progression biomarkers](domains/da-15-7/README.md) | Identify genes most strongly associated with disease duration. |
| [Cell-type-specific drug responses](domains/da-20-4/README.md) | Compare dabrafenib transcriptional responses across four primary cell types. |
| [Shared genetic factors across metabolites](domains/da-24-3/README.md) | Identify genetic factors shared across neonatal metabolites. |
| [Prostate-cancer mutation analysis](domains/da-25-1/README.md) | Identify pathogenic/oncogenic mutation patterns and associations with clinical T stage. |
| [Cross-tissue endurance-training responses](domains/da-6-5/README.md) | Assess coordinated molecular responses and identify tissues with similar changes. |

[Back to source overview](#browse-by-source)

<a id="health"></a>

## HealthAgentBench

| Task | What the agent must do |
| :--- | :--- |
| [Patient-to-trial eligibility — case 27](domains/clinical_trial_matching_task_27/README.md) | Identify all candidate trials for which the patient satisfies every inclusion criterion and no exclusion criterion. |
| [Patient-to-trial eligibility — case 75](domains/clinical_trial_matching_task_75/README.md) | Identify all candidate trials for which the patient satisfies every inclusion criterion and no exclusion criterion. |
| [EHR data-quality audit](domains/ehr_data_quality_task_combined/README.md) | Flag impossible values, conflicting records and demographic contradictions. |
| [Tumor-region selection — slide 0001](domains/tumor_area_selection_pathology_slide_0001/README.md) | Select the tumor-containing grid tiles in the supplied whole-slide image. |
| [Tumor-region selection — slide 0004](domains/tumor_area_selection_pathology_slide_0004/README.md) | Select the tumor-containing grid tiles in the supplied whole-slide image. |
| [Tumor-region selection — slide 0006](domains/tumor_area_selection_pathology_slide_0006/README.md) | Select the tumor-containing grid tiles in the supplied whole-slide image. |

[Back to source overview](#browse-by-source)

<a id="law"></a>

## APEX-Agents (law)

| Task | What the agent must do |
| :--- | :--- |
| [Artist licensing and takedown negotiation](domains/lawworld417-as-02-b4b20204/README.md) | Draft a persuasive permission request grounded in the parties' obligations. |
| [Exclusive-content contract amendment](domains/lawworld417-as-03-343937d4/README.md) | Draft an exclusivity amendment and explain the required asset-purchase-agreement treatment. |
| [Supply-contract and secured-financing comparison](domains/task-ymtecb81-c206b308/README.md) | Compare tariff exposure, operational control and creditor risks under two templates. |
| [Telemarketing and notice compliance](domains/world421-tg-02-f7dea046/README.md) | Assess the specified communications and adverse-action-notice requirements. |
| [Complaint-protocol regulatory response](domains/world421-tg-03-860d1b66/README.md) | Compare complaint/investigation protocols against examination objectives. |
| [Colorado incident-notification analysis](domains/world423-js-02-28821806/README.md) | Assess whether the documented transfer triggers a notification obligation. |
| [Acquisition agreement tax protections](domains/world425-jcf-01-e1dfe9ed/README.md) | Edit the stock purchase agreement to protect the buyer against the stated tax exposure. |
| [S-election corrective relief memo](domains/world425-jcf-03-09bdbd1a/README.md) | Analyze corrective relief and next steps under the specified ownership assumptions. |
| [S-corporation diligence indemnities](domains/world425-tas-01-82e745dd/README.md) | Identify deficiencies in claimed S-corporation status and draft targeted indemnities. |
| [Late S-election diligence memo](domains/world425-tas-02-ac7e521e/README.md) | Evaluate filing timeliness, potential relief, evidence of IRS approval and tax risks. |
| [Seller representations and warranties](domains/world425-tas-05-2c185600/README.md) | Draft seller protections addressing distribution and shareholder deficiencies. |
| [Corrected estoppel certificate](domains/world431task-el-01-6ec3da62/README.md) | Correct an executed certificate's enforceability issues using the lease terminology. |

[Back to source overview](#browse-by-source)

<a id="research"></a>

## DeepResearchBench

| Task | What the agent must do |
| :--- | :--- |
| [AI applications and talent development in education](domains/drb1-education-21/README.md) | Research practical AI applications, adoption challenges and education's role in training AI specialists. |
| [Award-winning university teaching courses](domains/drb1-education-23/README.md) | Research nationally first-prize courses in teaching-innovation and young-teacher competitions. |
| [Classroom participation for autistic students](domains/drb1-education-24/README.md) | Research strategies for improving classroom participation. |
| [Generative AI in K–12 classrooms](domains/drb1-education-71/README.md) | Analyze global classroom applications, implementation approaches and recommendations. |
| [Holistic elementary English education](domains/drb1-education-73/README.md) | Prepare a practice-oriented research report useful to novice teachers. |
| [Multimodal sports tutoring systems](domains/drb1-education-74/README.md) | Research the construction and application of multimodal intelligent sports tutoring. |

[Back to source overview](#browse-by-source)

## Input Files

Each task page provides its complete instruction and a file-by-file inventory. LHTB initial workspaces, clinical-trial documents, EHR inputs, selected ALE inputs and small scientific input files are included in the repository. Large scientific datasets, pathology slides and other ALE assets have specific source-file download links. Input manifests retain file sizes and available SHA-256 hashes.

For the twelve APEX-Agents law tasks, the complete initial filesystem/application inventories are provided. The original archives have been prepared and verified locally, but their public upload is pending approval. These inventories are not a claim that the archive contents are already downloadable here.

The six DeepResearchBench tasks provide research questions rather than fixed local input datasets; their complete questions and report requirements are shown. Hidden graders, reference answers and experimental results are not included.
