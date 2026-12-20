# Artist licensing and takedown negotiation

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::lawworld417-as-02-b4b20204` · APEX-Agents (law)

Draft a persuasive permission request grounded in the parties' obligations.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | Licensing agreements and related project records in the world tools. |
| Required output | The main body of the negotiation letter in the reply. |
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
As you know, the new artist montage reel is a hit. Unfortunately, one of the artists featured is not a fan of the wardrobe upgrade - Mara Sings sent a takedown notice, and we initially complied, but we'd like to keep the reel in production and on air.

Can you draft a letter to Mara that sets out her obligations and ours under her licensing agreements and asks her permission to keep the reel on air? You can cite those agreements and California law to defend Streams' position when relevant, but the rationale shouldn't come off heavy-handed, more like lightly persuasive - a starting point for negotiations. Reply back to me here with the main body of the letter.


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
