# Release Status

[← README](../README.md) · [Execution Guide](running.md)

## Availability

| Component | Status |
| :--- | :--- |
| Fixed-budget command-line entry point | Included; requires a separately supplied task package and model configuration |
| Harbor runtime with time-budget integration | Included |
| Qwen, DeepSeek, ALE, and domain adapters | Source snapshots included; deployment-specific dependencies required |
| Task catalog | All 82 task pages with original instructions, input/output specifications and environment records |
| Task descriptions | Full requirements for all 82 tasks, checked against historical A3 TASK descriptions; six introductory examples retained |
| Environment documentation | Detailed host/container/VM/world architecture, per-task configuration extracts, 40 LHTB recipes and two domain base recipes |
| Agent instructions | Manuscript templates, Instruction Without Planning, and recorded deployment variants included |
| Trajectory examples | Three complete native trajectories (6,397 records), all 209 calls/returns, 15 original images and evidence-linked analyses; four earlier short excerpts retained |
| Original task inputs | Original workspace/input files and specific external download links are provided per task; APEX archive upload is pending approval |
| Hidden reference answers and grader fixtures | Not included |
| Full benchmark trajectory collection and experimental score tables | Not included |
| Metric computation and LLM-judge pipelines | Not included |

## Source Provenance

The Harbor runtime and Qwen/DeepSeek adapters were assembled from the local execution source. ALE components were collected from the corresponding server deployment. This release is a curated source snapshot; it is not a per-run manifest of the exact files deployed in every historical experiment.

Private deployment paths have been replaced with `/srv/agenttime` and `/srv/agenttime-host`. Credentials, deployment-specific configurations, and experimental result files are excluded. Upstream attribution is retained in [NOTICE](../NOTICE) and the applicable license files.

## Validation

| Check | Coverage |
| :--- | :--- |
| Python syntax | All shipped Python files |
| Core imports | Harbor job runner, configuration schema, and budget helper in the existing experiment environment |
| Offline entry-point tests | Configuration creation, schema validation, overwrite refusal, missing-task rejection, and fixed-budget restrictions |
| Task catalog | 82 unique identifiers; 40 LHTB, 12 ALE, and 30 domain tasks |
| Task provenance | 82 archived instruction texts matched to historical A3 TASK descriptions; per-task source/configuration hashes |
| Example provenance | Source hashes, retained record IDs, messages, timestamps, budget readings, exhaustive call/return pairing, and native-event coverage for the three T3 cases |
| Publication contents | Credential patterns, private host identifiers, and unintended result/data files |

## Deployment Requirements

The fixed-budget entry point needs a complete task environment and provider authentication. The historical adapter snapshots additionally require compatible native runtimes, task-specific images or VMs, control receipts, and gateway integration. These dependencies are described in the [Execution Guide](running.md).

A clean-machine installation, full Docker/VM benchmark execution, and end-to-end score reproduction have not been validated for this release. The offline checks do not establish those capabilities.
