# Telemarketing and notice compliance

[← All 82 tasks](../../README.md) · [Environment details](../../../docs/environments.md#document-worlds) · [Full task instruction](instruction.md)

`Domains::world421-tg-02-f7dea046` · APEX-Agents (law)

Assess the specified communications and adverse-action-notice requirements.

## Task at a Glance

| Item | Specification |
| :--- | :--- |
| Inputs | TCPA.pdf, E-Sign Act.pdf, the SLL consent agreement and the two named telemarketing memoranda. |
| Required output | A response of no more than six paragraphs. |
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
SLL received a complaint from a customer regarding our text message campaign (which promotes a reverse mortgage product to existing HELOC customers that are 62 years or older). We built the campaign list from our existing HELOC book and sent it through our bulk SMS platform; we did not collect separate marketing-text consent from that list beforehand.

The customer received two texts from us (SLL):
1) he received the initial text at 4:00pm EST on Monday, so he clicked the link to the application form and applied.
2) he received an Adverse Action Notice via text at 11:00pm EST the following day. We declined him on the basis of the credit report we pulled.

Note that every SLL application package includes the SLL Consent Agreement, a mandatory document the applicant must sign, and that is how we obtain end-user consent for electronic delivery of communications. This customer signed it when he applied on the Monday.

The customer claims he was targeted and denied in violation of US federal laws (he didn't specify which law). He also threatened to file a complaint with the FTC.

Can you please research and determine if either text violated any U.S. federal laws? Address the timing of each message and what the delivery requirements are for an adverse action notice. Please send me a short response right here, no more than six paragraphs. Work from "TCPA.pdf", "E-Sign Act.pdf", the SLL Consent Agreement, "Memo - Establishing a Compliant Telemarketing Text Message Campaign Targeting Seniors.pdf" and "MEMORANDUM - Compliance and Risk Management in Telemarketing.pdf".


</details>

The instruction matches `TASK.task_description` in the historical A3 evaluation input after trimming outer whitespace. Judge ratings, agent plans and run outcomes are not part of this task page. [Time-budget and prompt conditions](../../../docs/prompts.md) are specified separately.
