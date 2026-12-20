# S-election corrective relief memo

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::world425-jcf-03-09bdbd1a` · APEX-Agents (law)

Analyze corrective relief and next steps under the specified ownership assumptions.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Shareholder records and supplied legal authorities, with explicit ownership dates/status assumptions. |
| Required output | A tax memorandum in a new DOCX document. |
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
Review Summit’s records to determine how it can address any questions about the validity of its S corporation tax election. For purposes of the memo, assume that Summit had a valid S election effective January 1, 2019; Gregory A. Beaumont’s transfer of Summit shares to Carrie Canuck was effective June 1, 2022; Canuck was a nonresident alien for U.S. federal income tax purposes throughout her ownership; and her transfer back to Beaumont was effective February 4, 2023.

Identify any available corrective IRS relief, explain how its requirements apply, note any material facts Summit must still establish, and recommend next steps.

Base the analysis only on Summit’s shareholder records and the supplied legal authorities. Do not rely on internal memoranda, diligence summaries or other analyses in the file system.

Write a tax memo and put it in a new document (docx) for me to review later.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
