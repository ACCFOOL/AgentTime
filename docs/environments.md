# Runtime Environments

[← README](../README.md) · [Project Architecture](architecture.md) · [Execution Guide](running.md)

AgentTime runs agent harnesses on server-hosted task environments and accesses the backbone models through their configured APIs. Task software runs in containers or virtual machines, depending on the required operating system and applications. The host coordinates execution, time accounting, and verification.

## Task Environments

| Collection | Environment | Task interaction |
| :--- | :--- | :--- |
| LHTB | Linux Docker task environments | Terminal commands, local repositories, task-specific software, and output files |
| ALE | Docker environments and QEMU-managed Windows/Linux VMs | Native applications, staged task assets, guest command wrappers, and file export |
| BiomniBench-DA | Containerized local analysis environment | Python/R analysis of supplied scientific data and written analysis records |
| HealthAgentBench | Task-specific data workspace and verification integration | Local clinical-trial documents or other selected task inputs and required submission files |
| APEX-Agents (law) | Agent container connected to an isolated document/application world | World tools for project documents, applications, and responses |
| DeepResearchBench | Agent container with a controlled research service | Search and page-reading tools, source collection, and Markdown report submission |

Task dependencies are installed or staged for the task environment. For example, the tabletop reconstruction task uses a task-local Blender launcher in Windows, while the molecular-analysis task provides Python and R with common analysis packages. These environments are task-specific rather than one shared software image for all 82 tasks.

## Network and Model Access

Model requests use the configured provider route or host gateway. Task-network permissions are controlled separately. LHTB execution configurations enforce model-only egress; APEX project access uses its world service; DeepResearchBench permits designated research tools while disallowing direct internet access from the shell. The dataset's task rules also prohibit retrieving benchmark answers or hidden reference materials.

Qwen and DeepSeek gateway deployments keep upstream model credentials on the host and expose a task-local relay to the agent. The ALE adapters bridge the harness and guest tools through the configured channel and transport components.

## Time and Verification

The execution budget measures charged agent working time. Planning, model inference, ordinary tools, retries, agent-run tests, and waiting count toward the allowance. Environment setup and controller-authorized evaluator verification are excluded.

Agents can inspect the budget with `python .ale/time_budget.py`. The helper reads controller-maintained state and reports elapsed time, remaining time, and the current total budget. In T3, the controller changes the budget and delivers a notification during execution.

Submission and scoring depend on the task. Continuation tasks permit an intermediate verification request and further work if time remains. Other tasks use their specified artifact and termination contract. ALE serial-verification deployments preserve the output and release the agent guest before starting the separate verifier guest.

## Configuration and Reproduction

A run is identified by its task package, image or VM, native harness/runtime, model route, prompt, budget, and submission mode. The release contains execution and adapter source, but not the full task assets, VM images, per-run configurations, or experimental records. Required external components are listed in the [Execution Guide](running.md) and [Release Status](release-status.md).

The command-line package requires Python 3.12 or later on the host. This is the runner requirement; individual task environments have their own language and application versions. The generic Docker quick start does not automatically provision the specialized environments above.
