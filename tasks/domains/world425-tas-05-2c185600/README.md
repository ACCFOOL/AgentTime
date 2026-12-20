# Seller representations and warranties

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::world425-tas-05-2c185600` · APEX-Agents (law)

Draft seller protections addressing distribution and shareholder deficiencies.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Summit diligence records and the acting CEO's explanatory letter. |
| Required output | A Word document of representations and warranties for the share purchase agreement. |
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
As you know, Harbor Bridge Private Equity sent initial inquiries to Summit Filing Solutions ("Summit") on matters related to Summit's S-Corp election. Laura Kensington, Summit's Acting CEO, responded with a letter explaining Summit's non-proportionate distributions (there were two instances) and the potential ineligible (non-resident alien) shareholder. She indicated that the shareholders would be willing to make representations and warranties (to be incorporated into the share purchase agreement) on the matters addressed in her letter. Please review the due diligence file and draft the representations and warranties, specifically to address any bad facts and/or identified deficiencies in light of the responses set forth in Ms. Kensington's letter. Prepare the requested seller representations and warranties as a Word document for inclusion in the share purchase agreement. Draft any representation covering a continuing period through the Closing Date.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
