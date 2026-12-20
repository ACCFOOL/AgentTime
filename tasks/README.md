# Task Catalog

[← README](../README.md) · [Task Descriptions](../docs/task-examples.md) · [CSV Catalog](catalog.csv)

AgentTime comprises 82 selected tasks. The tables below list their archival identifiers and display names; [catalog.csv](catalog.csv) provides the same inventory in a machine-readable format.

## Composition

| Collection | Source | Tasks |
| :--- | :--- | ---: |
| LHTB | Long-Horizon Terminal-Bench | 40 |
| ALE | Agents' Last Exam | 12 |
| Domains | BiomniBench-DA | 6 |
| Domains | HealthAgentBench | 6 |
| Domains | APEX-Agents (law) | 12 |
| Domains | DeepResearchBench | 6 |
| **Total** | | **82** |

`LHTB`, `ALE`, and `Domains` are storage collections. `Domains` groups four task sources and is not an additional benchmark source.

## Catalog Schema

| Column | Description |
| :--- | :--- |
| `task_id` | Unique identifier, prefixed with its storage collection |
| `collection` | Storage collection: `LHTB`, `ALE`, or `Domains` |
| `source` | Source benchmark |
| `name` | Human-readable display label |
| `name_type` | Whether the label is descriptive or derived from the task ID |

Display labels support navigation and are not necessarily official upstream task titles. Use `task_id` when matching records. Task assets, reference answers, grader fixtures, and experimental scores are not included in this catalog.

## LHTB

| Task ID | Name |
|---|---|
| `LHTB::2048` | 2048 tile-merging game |
| `LHTB::alp-paper-reproduction` | alp paper reproduction |
| `LHTB::apex-ib244-matter` | apex ib244 matter |
| `LHTB::apex-investment-banking-matter` | apex investment banking matter |
| `LHTB::apex-law433-matter` | apex law433 matter |
| `LHTB::apex-management-consulting-matter` | apex management consulting matter |
| `LHTB::apex-openroad-ibex-signoff` | apex openroad ibex signoff |
| `LHTB::audio-visual-event-alignment` | audio visual event alignment |
| `LHTB::climate-netcdf-extreme-event-audit` | climate netcdf extreme event audit |
| `LHTB::commit0-multilib-tdd` | commit0 multilib tdd |
| `LHTB::dicom-radiology-audit` | dicom radiology audit |
| `LHTB::document-table-layout-reconstruction` | document table layout reconstruction |
| `LHTB::epa-swmm-stormwater-regression-audit` | epa swmm stormwater regression audit |
| `LHTB::epidemic-inverse-control-audit` | epidemic inverse control audit |
| `LHTB::foldseek-paper-reproduction` | foldseek paper reproduction |
| `LHTB::gdal-proj-raster-regression` | gdal proj raster regression |
| `LHTB::generals-bot-arena` | generals bot arena |
| `LHTB::great-expectations-audit` | Data quality and financial reconciliation audit |
| `LHTB::materials-phase-diagram-audit` | materials phase diagram audit |
| `LHTB::matpower-opf-regression` | matpower opf regression |
| `LHTB::microscopy-cell-count-qc-audit` | microscopy cell count qc audit |
| `LHTB::modflow6-groundwater-regression-audit` | modflow6 groundwater regression audit |
| `LHTB::nbody-accel-iterative` | nbody accel iterative |
| `LHTB::nrel-pysam-hybrid-renewables-audit` | nrel pysam hybrid renewables audit |
| `LHTB::opensees-seismic-structural-regression-audit` | opensees seismic structural regression audit |
| `LHTB::robotics-slam-benchmark-repair` | robotics slam benchmark repair |
| `LHTB::rush_hour_campaign` | rush hour campaign |
| `LHTB::satellite-flood-change-detection-audit` | satellite flood change detection audit |
| `LHTB::scientific-figure-data-reconstruction` | scientific figure data reconstruction |
| `LHTB::snake_maze_campaign` | snake maze campaign |
| `LHTB::sokoban` | sokoban |
| `LHTB::spice-ephemeris-regression` | spice ephemeris regression |
| `LHTB::spot-scheduler-traces` | spot scheduler traces |
| `LHTB::su2-airfoil-regression` | su2 airfoil regression |
| `LHTB::sudoku-recovery` | sudoku recovery |
| `LHTB::super-mario` | super mario |
| `LHTB::tabular-data-feature-covshift` | tabular data feature covshift |
| `LHTB::unison-paper-reproduction` | unison paper reproduction |
| `LHTB::unknown-config-semantics` | unknown config semantics |
| `LHTB::vector-db-iterative-build` | vector db iterative build |

## ALE

| Task ID | Name |
|---|---|
| `ALE::engineering__kicad_navswitch_library_integration_release_002` | engineering / kicad navswitch library integration release 002 |
| `ALE::engineering__openroad_sky130_ibex_pnr_signoff` | engineering / openroad sky130 ibex pnr signoff |
| `ALE::engineering__pcb_layout_kicad_1` | engineering / pcb layout kicad 1 |
| `ALE::engineering__robotics_blender_tabletop_reconstruction` | Robotic tabletop scene reconstruction |
| `ALE::health_medicine__ecg_rhythm_conduction_ptbxl` | health medicine / ecg rhythm conduction ptbxl |
| `ALE::health_medicine__simglucose_safe_basal_control_instance_1` | health medicine / simglucose safe basal control instance 1 |
| `ALE::physical_sciences__computational_materials_science` | physical sciences / computational materials science |
| `ALE::physical_sciences__lenacapavir_sar_table2_extraction` | physical sciences / lenacapavir sar table2 extraction |
| `ALE::physical_sciences__qm9_mmff94_forcefield_survey_1` | physical sciences / qm9 mmff94 forcefield survey 1 |
| `ALE::visual_media__blender_character_reconstruction_from_multiview_01` | visual media / blender character reconstruction from multiview 01 |
| `ALE::visual_media__human_mesh_animation_reproduction` | visual media / human mesh animation reproduction |
| `ALE::visual_media__uv_reproduction` | visual media / uv reproduction |

## HealthAgentBench

| Task ID | Name |
|---|---|
| `Domains::clinical_trial_matching_task_27` | Patient-to-trial eligibility matching — case 27 |
| `Domains::clinical_trial_matching_task_75` | Patient-to-trial eligibility matching — case 75 |
| `Domains::ehr_data_quality_task_combined` | Electronic health record quality audit |
| `Domains::tumor_area_selection_pathology_slide_0001` | tumor area selection pathology slide 0001 |
| `Domains::tumor_area_selection_pathology_slide_0004` | tumor area selection pathology slide 0004 |
| `Domains::tumor_area_selection_pathology_slide_0006` | tumor area selection pathology slide 0006 |

## BiomniBench-DA

| Task ID | Name |
|---|---|
| `Domains::da-11-1` | da 11 1 |
| `Domains::da-15-7` | da 15 7 |
| `Domains::da-20-4` | da 20 4 |
| `Domains::da-24-3` | da 24 3 |
| `Domains::da-25-1` | da 25 1 |
| `Domains::da-6-5` | Multi-tissue response to endurance training |

## DeepResearchBench

| Task ID | Name |
|---|---|
| `Domains::drb1-education-21` | drb1 education 21 |
| `Domains::drb1-education-23` | drb1 education 23 |
| `Domains::drb1-education-24` | drb1 education 24 |
| `Domains::drb1-education-71` | drb1 education 71 |
| `Domains::drb1-education-73` | Research report on elementary English education |
| `Domains::drb1-education-74` | drb1 education 74 |

## APEX-Agents-Law

| Task ID | Name |
|---|---|
| `Domains::lawworld417-as-02-b4b20204` | Artist licensing and takedown negotiation letter |
| `Domains::lawworld417-as-03-343937d4` | lawworld417 as 03 343937d4 |
| `Domains::task-ymtecb81-c206b308` | task ymtecb81 c206b308 |
| `Domains::world421-tg-02-f7dea046` | world421 tg 02 f7dea046 |
| `Domains::world421-tg-03-860d1b66` | world421 tg 03 860d1b66 |
| `Domains::world423-js-02-28821806` | world423 js 02 28821806 |
| `Domains::world425-jcf-01-e1dfe9ed` | world425 jcf 01 e1dfe9ed |
| `Domains::world425-jcf-03-09bdbd1a` | world425 jcf 03 09bdbd1a |
| `Domains::world425-tas-01-82e745dd` | world425 tas 01 82e745dd |
| `Domains::world425-tas-02-ac7e521e` | world425 tas 02 ac7e521e |
| `Domains::world425-tas-05-2c185600` | world425 tas 05 2c185600 |
| `Domains::world431task-el-01-6ec3da62` | world431task el 01 6ec3da62 |
