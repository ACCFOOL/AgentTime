# Exclusive-content contract amendment

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::lawworld417-as-03-343937d4` · APEX-Agents (law)

Draft an exclusivity amendment and explain the required asset-purchase-agreement treatment.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Talent contract, email/meeting records and ParaZon Asset Purchase Agreement Draft 2. |
| Required output | The requested amendment/assessment in the reply, excluding revenue split and exclusivity term. |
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
As you know, "Bare Bones Decor" - Ava Kim's limited series - is near completion. We have been collaborating with Ava on this production for months, with the understanding that Streams would retain the exclusive right to a single broadcast on mainstream media and then to sell it direct to consumers as an online course. This was all documented in email exchanges and in meetings with Ava's counsel, but we have yet to draft an exclusivity contract for the work. The revenue split and the term of the exclusivity are being papered separately, so leave both of those out. Now that the ParaZon acquisition is on the horizon, it's crucial that we distinguish "Bare Bones Decor" from Ava's other non-exclusive, transferable content (as per her general talent contract).

Can you draft an amendment to her talent contract that outlines Bare Bones Decor's exclusivity arrangement? We also want these rights kept out of what transfers under the current Asset Purchase Agreement with ParaZon (Draft 2). ParaZon does not need to be a party to or sign the amendment with Ava, though tell me what we do need to do on the APA side. Assume the APA's general talent-content language is not enough on its own, so I want Bare Bones Decor dealt with specifically rather than left to the general exclusion.

Just print your assessment to me here.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
