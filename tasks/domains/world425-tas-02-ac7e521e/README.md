# Late S-election diligence memo

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::world425-tas-02-ac7e521e` · APEX-Agents (law)

Evaluate filing timeliness, potential relief, evidence of IRS approval and tax risks.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Form 2553 Rev B, the shareholder agreement, initial/current cap tables and supplied authorities. |
| Required output | A short memorandum in a new DOCX file. |
| Execution environment | Linux Docker container + document/application world |
| Declared package resources | cpus=2; memory_mb=2048; storage_mb=20480 |

## How This Task Is Constructed

An isolated document/application world is prepared for the selected legal task. A separate agent container reaches the world through MCP. Project reads, edits and requested documents belong to the world filesystem; the local workspace hosts the budget helper.

[Environment configuration](environment.json) · [Task input and provenance (JSON)](task_input.json)

The task-specific files and schemas are described in the complete instruction. The repository publishes the requirements and input specification; the underlying datasets, meshes, documents and VM images are not bundled. See [task construction](../../../docs/task-construction.md) for the package layout and execution flow.

## Complete Task Requirements

<details>
<summary>Read the archived agent-visible instruction in full</summary>

You are an agent that completes tasks independently. Use the tools and files provided to you to complete the task to the best of your ability. You should use the code_exec tool when needed, such as when calculating values. When calculating numbers, unless specified otherwise, use the exact values without rounding them.

You must attempt to execute the task. You cannot ask for help or further clarification. 

You should not scattergun your answers. Scattergunning is when you provide alternate answers based on information that is not explicitly requested in the task prompt. If you do this, it will be marked wrong. Please note, providing answers to legitimately different cases that are explicitly requested by the prompt is NOT scattergunning. Please respond to all parts of the task, but commit to answers instead of hedging.

You do not have access to the internet. Do not try to look up the answer through requests, beautifulsoup, or any other packages.

For every tool except the code_exec tool, you may assume that all relevant files are located under the root path /. For the code_exec tool, however, you must explicitly use /filesystem/ as the root path to locate all relevant files.

Project files and applications are available through the world MCP tools. The local /workspace directory is for the time-budget helper; project changes must be made in the world.

TASK:
Harbor Bridge Private Equity is conducting due diligence for its planned acquisition of Summit Filing Solutions, Inc. (“Summit”). Summit claims that it has been an S corporation since January 2019. Assume that Form 2553 (Rev B) was duly signed by Summit’s President and filed with the IRS on February 5, 2021. Also assume that Summit timely filed Forms 1120-S and issued appropriate Schedules K-1 for tax years 2019 through 2024.

The due diligence file consists of Form 2553 (Rev B), the Amended and Restated Shareholder Agreement, SummitCapTable_Initial, and Summit_Present_Day_Cap_Table_2018-2025. Review those materials together with the provided legal authorities, and do not rely on internal memoranda, diligence summaries or other analyses in the file system.

Determine whether Summit’s S corporation election was timely and, if not, whether Summit qualified for late-election relief under Revenue Procedure 2013-30. Assess whether the due diligence record establishes that the IRS granted that relief, explain the effective date supported by the record, and briefly identify the resulting tax risks. Evaluate the reasonable-cause statement, including Summit’s response after discovering the filing failure.

Draft a short memorandum to Harbor Bridge in a new DOCX file.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
