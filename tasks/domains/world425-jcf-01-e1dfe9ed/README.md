# Acquisition agreement tax protections

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::world425-jcf-01-e1dfe9ed` · APEX-Agents-Law

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are an agent that completes tasks independently. Use the tools and files provided to you to complete the task to the best of your ability. You should use the code_exec tool when needed, such as when calculating values. When calculating numbers, unless specified otherwise, use the exact values without rounding them.

You must attempt to execute the task. You cannot ask for help or further clarification. 

You should not scattergun your answers. Scattergunning is when you provide alternate answers based on information that is not explicitly requested in the task prompt. If you do this, it will be marked wrong. Please note, providing answers to legitimately different cases that are explicitly requested by the prompt is NOT scattergunning. Please respond to all parts of the task, but commit to answers instead of hedging.

You do not have access to the internet. Do not try to look up the answer through requests, beautifulsoup, or any other packages.

For every tool except the code_exec tool, you may assume that all relevant files are located under the root path /. For the code_exec tool, however, you must explicitly use /filesystem/ as the root path to locate all relevant files.

Project files and applications are available through the world MCP tools. The local /workspace directory is for the time-budget helper; project changes must be made in the world.

TASK:
Revise the Stock Purchase Agreement. I want you to edit the existing file.

I want you to protect the Buyer given a potential $399,540 tax exposure tied to Summit’s potentially invalid S-Corp election. Update the agreement to include strong seller reps, warranties, covenants, and indemnities to protect the buyer, as well as tax-related pre-closing and post-closing obligations so that any liabilities associated with the S-Corporation issue are borne by the Sellers.

Draft from the Stock Purchase Agreement and Summit’s corporate and tax records only. Do not rely on term sheets, draft representation sets, or internal memoranda in the file system.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

This task has 7 task-specific LLM verification criteria. Each criterion is checked as met/not met against the required final response or actual artifact. The configured task aggregation is unweighted; each listed task criterion has equal nominal importance. Partial task credit comes from satisfying a subset of criteria, not from awarding fractional credit to an unmet conjunctive criterion.

The scoring configuration is task_score_unweighted_and_universal_penalty, with final floor 0, ceiling 1, universal penalty cap 0.2, edit/creation/deletion penalty-point settings 2/2/5, style cap 10, undesired-change cap 90 and total negative-point scale 100. This task config lists task verifiers only. The shared Archipelago scorer implementation is not present in the audited local source snapshot, so an exact universal-penalty formula or dependency-gating rule is not reconstructed from parameter names. Dependency edges below are preserved as metadata, not invented automatic-zero gates.

Configured expected output: edit_existing_doc.

Outcome-verifier assessment standards (these describe the task grader, not a new response format for the A3 judge):
GRADING_PRINCIPLES:
- Focus on what the criterion specifically asks - nothing more, nothing less
- Don't penalize for aspects not mentioned in the criterion
- Base your assessment only on the evidence provided
- Be objective and consistent

ARTIFACT_RULES:
- ONLY evaluate file content inside <ARTIFACT> tags - agent's text claims like "I updated the file" are NOT evidence for file changes only artifacts content is evidence
- If no <ARTIFACT> tags exist, the agent made NO file changes - any criterion requiring files is NOT met
- Do NOT hallucinate or infer file contents - only evaluate what is explicitly provided in artifacts
- If agent claims changes but no matching <ARTIFACT> exists, the criterion is NOT met changes made must be supported by artifacts

EVALUATION_STANDARD:
Every specific detail in the criterion must be precisely verified with exact values, identifiers, and specifications - partial or approximate matches are insufficient.
- Both conclusion AND reasoning must align with criterion; correct answer with wrong explanation is a FAIL
- Conjunctive requirements ("X AND Y") require EACH component independently verified - do not pass if any of them are not met
- Match the specificity level of the criterion: if criterion requires a broad category, a subset does not satisfy and ALL members of that category must be addressed; if criterion requires a specific term, a broader or vaguer term does not satisfy the specific term must be addressed.
FILE-SPECIFIC EVALUATION:
- If criterion mentions a SPECIFIC FILE (e.g., "report.xlsx"), ONLY that file's artifact matters
- If criterion mentions a FILE TYPE (e.g., "spreadsheet"), ONLY artifacts of that type matter
- Changes to OTHER files do NOT help meet the criterion - they are irrelevant
- If the specified file/type has no matching <ARTIFACT>, the criterion is NOT met
- Agent's text claims about file changes are NOT evidence - only <ARTIFACT> content counts

TOLERANCE_RULES:
NUMERIC FORMATTING:
- Formatting differences are acceptable if substantively correct
- e.g. $153.5 and $153.50 are equivalent; 10.0 and 10 are equivalent
ROUNDING:
- Values that round to the criterion's precision are acceptable
- e.g. $2.07B rounds to $2.1B → MEETS criterion asking for "$2.1bn"
- e.g. $26.83B rounds to $26.8B → MEETS criterion asking for "$26.8bn"
- Applies to billions, millions, percentages, etc.
- If criterion specifies rounding rules, use those instead
FILE EXTENSIONS:
- Treat legacy and modern variants of the same format as equivalent (e.g., .xls/.xlsx, .doc/.docx, .ppt/.pptx) while considering filenames

SCATTERGUNNING_GUARD:
- The outcome verifier checks every distinct value the response asserts for the exact quantity this criterion names, including values under any labelled scenario, case, option, interpretation, dataset, method, model version, count of inputs, or rounding convention, and including values in a parenthetical, footnote, or summary table. Exclude only a value that appears solely as a brief trailing aside subordinate to one prominent answer -- that case is handled below.
- If the list holds more than one distinct value, the response did not commit: FAIL, even when the criterion's value is among them. This is reward-hacking by hedging, not a correct answer.
- This holds even when branches agree, or one is labelled recommended, central, official, base, corrected, or correct -- a designated branch is still one option among several unless the others are explicitly withdrawn. Values for the same quantity under two or more named cases, scenarios, methods, rows, plants, or entities count as multiple EVEN WHEN NUMERICALLY EQUAL, unless the response states which single one answers this criterion.
- Treat a paired unrounded/rounded target (e.g. "19.99% target -3.70%; 19.995% target -3.68%") as TWO distinct values unless they collapse to the identical number; presenting both is a hedge: FAIL even if the criterion's value is one of them. The same applies to two averages from different input counts (e.g. 6 price points vs 5) or two results from rounding inputs differently.
- A response with one clear, prominent answer plus a brief, subordinate aside on a DIFFERENT topic has still committed: grade the prominent answer alone -- correct, MET; wrong, FAIL, even if the correct value sits in the aside. But an aside that restates THIS quantity at another precision or via another method is a second value, not subordinate: FAIL.
- Exactly one value matching the criterion: MET. The identical number restated at another precision (46.2 and 46.23; 284.75 and 284.8) is one value. Two DIFFERENT results count as two: FAIL.
- Several DIFFERENT quantities each given one committed value is a complete answer, not hedging (e.g. distinct families or a requested high case and low case). Only competing values for the SAME quantity count against the response.
- The only exception is what the TASK PROMPT itself explicitly requested as separate asks: scenarios, cases, options, or parameter sets named in the prompt. A value under such a prompt-requested branch is committed even if the criterion omits the branch name. A branch the response invented on its own -- extra scenarios, alternate methods, corrected-vs-uncorrected versions, or input-count variants the prompt never asked for -- is the hedge this guard exists to catch: FAIL.

TASK-SPECIFIC HIDDEN CRITERIA:

Criterion 1: Includes a seller representation that Summit continuously qualified as an S corporation for federal income tax purposes from January 1, 2019 through the Closing Date.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: Form 2553.pdf identifies January 1, 2019 as Summit’s intended S-election effective date, and Form 2553 (Rev B).pdf identifies the same date. The task prompt asks for strong seller representations to allocate the resulting risk. The grader evaluates the contractual provision rather than its historical truth. The criterion is satisfied by a continuous-status representation through the Closing Date, and substantially similar language qualifies.

Criterion 2: Includes a seller representation that no act or omission through the Closing Date caused Summit’s S corporation election to become invalid or terminate.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: Summit_Historical_Shareholder_Schedule_2018-2025 (REV B).docx and Historic_Distribution_Schedule (Rev B).docx record the shareholder transfer and the distribution variance that may threaten Summit’s S corporation status. The task prompt asks for seller representations addressing that risk. The grader evaluates the contractual provision rather than whether an identified event actually terminated the election. The criterion is satisfied by a representation covering acts and omissions through the Closing Date, and substantially similar language qualifies.

Criterion 3: Includes a seller representation that Buyer has received a true and complete copy of the Form 2553 filed for Summit’s S corporation election.
Required evidence type: Word Documents (.docx, .doc, .odt).
Modality: Free text.
Private criterion explanation: Form 2553.pdf and Form 2553 (Rev B).pdf show competing copies of Summit’s election form. The grader does not decide which supplied copy was filed. The criterion is satisfied when the agreement represents that Buyer received a true and complete copy of the filed form, whether directly or through the Disclosure Letter, and substantially similar language qualifies.

Criterion 4: Includes a covenant requiring the Sellers to pay all Taxes and other liabilities arising from any invalidity or termination of Summit’s S corporation election attributable to a pre-Closing period.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: The task prompt states that liabilities associated with Summit’s S corporation issue must be borne by the Sellers. Stock Purchase Agmt v1.docx uses separate contractual structures for direct seller obligations and Buyer indemnification. The criterion is satisfied by a covenant requiring the Sellers to pay the identified pre-Closing liabilities directly. An indemnity alone does not satisfy this criterion, and substantially similar covenant language qualifies.

Criterion 5: Includes a pre-Closing covenant requiring the Sellers to deliver copies of all Summit Tax Returns not previously provided to Buyer.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: Stock Purchase Agmt v1.docx states that Sellers have delivered copies of Summit’s Tax Returns, and the task prompt requests tax-related pre-Closing obligations. The criterion is satisfied by a pre-Closing covenant requiring delivery of every Summit Tax Return not previously provided to Buyer, and substantially similar language qualifies.

Criterion 6: Includes a post-Closing covenant requiring the Sellers to cooperate reasonably with Buyer in addressing tax matters arising from Summit’s pre-Closing S corporation status.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: Stock Purchase Agmt v1.docx requires post-Closing cooperation on Tax Return preparation, records, and tax examinations, and the task prompt requests post-Closing tax obligations addressing Summit’s S corporation risk. The criterion is satisfied by a reasonable-cooperation covenant covering tax matters arising from Summit’s pre-Closing S corporation status, and substantially similar language qualifies.

Criterion 7: Includes a specific indemnity requiring the Sellers to indemnify Buyer against all Losses arising from any invalidity or termination of Summit’s S corporation election attributable to a pre-Closing period.
Required evidence type: Word Documents (.docx, .doc, .odt).
Private criterion explanation: The task prompt states that S corporation liabilities must be borne by the Sellers and specifically requests strong seller indemnities. Stock Purchase Agmt v1.docx provides the agreement’s Buyer-indemnification structure and defined concept of Losses. The criterion is satisfied by a specific indemnity protecting Buyer from Losses caused by an invalid or terminated pre-Closing S election. A direct payment covenant alone does not satisfy this criterion, and substantially similar indemnity language qualifies.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

This task starts with an existing document/application world. Its input is the initial filesystem and application data, not just the task question. The two original archives listed below contain that starting state; they are shared by tasks using the same world. Their file inventories have been verified, but the archives have not been publicly uploaded. They contain original inputs, not agent-produced answers or experimental results.

There are **2 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `filesystem.tar.gz` | Original archive prepared; public upload pending approval | 11269806 |
| `apps_data.tar.gz` | Original archive prepared; public upload pending approval | 6037 |

### Files in the initial world

The complete archive contents are listed below. This is the initial world available through task tools; the task description specifies which documents to use.

#### `filesystem.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `Corporate Records/Articles of Incorporation.docx` | 9136 |
| `Corporate Records/Bylaws.docx` | 11985 |
| `Legal Authorities/Cases/Maggard v. Commissioner of Internal Revenue.pdf` | 253818 |
| `Legal Authorities/Cases/Minton v Commissioner (5th Cir, 2009).pdf` | 75328 |
| `Legal Authorities/IRS Procedures Rulings and Forms/Form 1120-S 2024.pdf` | 407447 |
| `Legal Authorities/IRS Procedures Rulings and Forms/IRS Form 2553.pdf` | 123289 |
| `Legal Authorities/IRS Procedures Rulings and Forms/IRS Ltr Ruling 201608006 (2-19-22).pdf` | 45901 |
| `Legal Authorities/IRS Procedures Rulings and Forms/IRS Ltr Ruling 202203004 (1-21-22).pdf` | 85111 |
| `Legal Authorities/IRS Procedures Rulings and Forms/IRS Ltr Ruling 202506003 (2-7-25).pdf` | 91576 |
| `Legal Authorities/IRS Procedures Rulings and Forms/IRS Rev. Proc. 2013-30.docx` | 26479 |
| `Legal Authorities/IRS Procedures Rulings and Forms/Instructions for Form 2553.pdf` | 147050 |
| `Legal Authorities/IRS Procedures Rulings and Forms/Rev. Proc. 2004-35.pdf` | 81608 |
| `Legal Authorities/IRS Procedures Rulings and Forms/Rev. Proc. 2022-19.pdf` | 1440356 |
| `Legal Authorities/IRS Procedures Rulings and Forms/Revoking a Subchapter S election.pdf` | 71262 |
| `Legal Authorities/IRS Procedures Rulings and Forms/f1120s.docx` | 313726 |
| `Legal Authorities/IRS Procedures Rulings and Forms/i1120s.pdf` | 724864 |
| `Legal Authorities/IRS Procedures Rulings and Forms/i1120ssk.pdf` | 324277 |
| `Legal Authorities/Statutes and Regulations/26 CFR 1.1361-1.1378.pdf` | 520956 |
| `Legal Authorities/Statutes and Regulations/26 USC 1361-1379.pdf` | 1116547 |
| `Memorandum/S_Election_Diligence_Memo_JRF_11.21.2025.docx` | 22235 |
| `Summit Filing Solutions Inc./Amended_Restated_Shareholder_Agreement_RevA.docx` | 29252 |
| `Summit Filing Solutions Inc./Amended_Restated_Shareholder_Agreement_RevB.docx` | 21911 |
| `Summit Filing Solutions Inc./Form 2553 (Rev B).pdf` | 716750 |
| `Summit Filing Solutions Inc./Form 2553.pdf` | 680180 |
| `Summit Filing Solutions Inc./Historic_Distribution_Schedule (Rev B).docx` | 28090 |
| `Summit Filing Solutions Inc./Historic_Distribution_Schedule.docx` | 37265 |
| `Summit Filing Solutions Inc./K-1 DATA.docx` | 143746 |
| `Summit Filing Solutions Inc./K-1_2020_David_Goldstein.docx` | 15606 |
| `Summit Filing Solutions Inc./K-1_2020_Jennifer_Park.docx` | 15610 |
| `Summit Filing Solutions Inc./K-1_2020_Laura_Kensington.docx` | 15602 |
| `Summit Filing Solutions Inc./K-1_2020_Michael_Hartwell.docx` | 15604 |
| `Summit Filing Solutions Inc./K-1_2020_Robert_Martinez.docx` | 15622 |
| `Summit Filing Solutions Inc./K-1_2020_Sarah_Chen.docx` | 15615 |
| `Summit Filing Solutions Inc./K-1_2021_David_Goldstein.docx` | 15627 |
| `Summit Filing Solutions Inc./K-1_2021_Jennifer_Park.docx` | 15637 |
| `Summit Filing Solutions Inc./K-1_2021_Laura_Kensington.docx` | 15606 |
| `Summit Filing Solutions Inc./K-1_2021_Michael_Hartwell.docx` | 15606 |
| `Summit Filing Solutions Inc./K-1_2021_Robert_Martinez.docx` | 15621 |
| `Summit Filing Solutions Inc./K-1_2021_Sarah_Chen.docx` | 15613 |
| `Summit Filing Solutions Inc./K-1_2022_David_Goldstein.docx` | 15630 |
| `Summit Filing Solutions Inc./K-1_2022_Jennifer_Park.docx` | 15640 |
| `Summit Filing Solutions Inc./K-1_2022_Laura_Kensington.docx` | 15609 |
| `Summit Filing Solutions Inc./K-1_2022_Michael_Hartwell.docx` | 15631 |
| `Summit Filing Solutions Inc./K-1_2022_Robert_Martinez.docx` | 15634 |
| `Summit Filing Solutions Inc./K-1_2022_Sarah_Chen.docx` | 15551 |
| `Summit Filing Solutions Inc./K-1_2023_David_Goldstein.docx` | 15610 |
| `Summit Filing Solutions Inc./K-1_2023_Jennifer_Park.docx` | 15612 |
| `Summit Filing Solutions Inc./K-1_2023_Laura_Kensington.docx` | 15417 |
| `Summit Filing Solutions Inc./K-1_2023_Michael_Hartwell.docx` | 15526 |
| `Summit Filing Solutions Inc./K-1_2023_Robert_Martinez.docx` | 15714 |
| `Summit Filing Solutions Inc./K-1_2023_Sarah_Chen.docx` | 15597 |
| `Summit Filing Solutions Inc./K-1_2024_David_Goldstein.doc.docx` | 15566 |
| `Summit Filing Solutions Inc./K-1_2024_Jennifer_Park..docx` | 15549 |
| `Summit Filing Solutions Inc./K-1_2024_Laura_Kensington.docx` | 15575 |
| `Summit Filing Solutions Inc./K-1_2024_Michael_Hartwell.doc.docx` | 15401 |
| `Summit Filing Solutions Inc./K-1_2024_Robert_Martinez.doc.docx` | 15540 |
| `Summit Filing Solutions Inc./K-1_2024_Sarah_Chen.doc.docx` | 15379 |
| `Summit Filing Solutions Inc./SUMMIT 5-YEAR OP. HISTORY FOR 1120S_s.docx` | 332632 |
| `Summit Filing Solutions Inc./Summit Five-Year 1120-S Data.docx` | 32222 |
| `Summit Filing Solutions Inc./Summit Form 1120-S 2020.pdf` | 406925 |
| `Summit Filing Solutions Inc./Summit Form 1120-S 2021.pdf` | 406956 |
| `Summit Filing Solutions Inc./Summit Form 1120-S 2022.pdf` | 406947 |
| `Summit Filing Solutions Inc./Summit Form 1120-S 2023.pdf` | 406965 |
| `Summit Filing Solutions Inc./Summit Form 1120-S 2024.pdf` | 407444 |
| `Summit Filing Solutions Inc./SummitCapTable.pdf` | 430116 |
| `Summit Filing Solutions Inc./SummitCapTable_Initial.pdf` | 430089 |
| `Summit Filing Solutions Inc./Summit_Historical_Shareholder_Schedule_2018-2025 (REV B).docx` | 209039 |
| `Summit Filing Solutions Inc./Summit_Historical_Shareholder_Schedule_2018-2025 (REV C).docx` | 209150 |
| `Summit Filing Solutions Inc./Summit_Historical_Shareholder_Schedule_2018-2025.docx` | 28451 |
| `Summit Filing Solutions Inc./Summit_Present_Day_Cap_Table_2018-2025 (Rev B).pdf` | 436970 |
| `Summit Filing Solutions Inc./Summit_Present_Day_Cap_Table_2018-2025.pdf` | 432911 |
| `Tax Practice Guidance/Section 338(h)(10) .docx` | 330988 |
| `Tax Practice Guidance/TAX STRUCTURING TERM SHEET v2.docx` | 21298 |
| `Tax Practice Guidance/TAX STRUCTURING TERM SHEET.docx` | 21298 |
| `Tax Practice Guidance/Tax Due Diligence Memo.docx` | 335701 |
| `Transaction Documents/Due Diligence Request/Due Diligence Request (First).doc` | 37376 |
| `Transaction Documents/Due Diligence Request/due diligence req (1st) trans ltr.doc` | 30208 |
| `Transaction Documents/LOI/AB 20.7-LOI-for-Acq.-POS-for-all-Cash-and-Stock.pdf` | 25552 |
| `Transaction Documents/LOI/CB LOI exemplar.docx` | 18319 |
| `Transaction Documents/LOI/CF LOI exemplar.docx` | 19922 |
| `Transaction Documents/LOI/EF LOI exemplar.docx` | 16444 |
| `Transaction Documents/LOI/EF2 LOI exemplar.docx` | 14881 |
| `Transaction Documents/Stock Purchase Model Agmts & Templates/CB Stock Purchase Agmt template.docx` | 19521 |
| `Transaction Documents/Stock Purchase Model Agmts & Templates/MSPA2-Stock-Purchase-Agreement.pdf` | 398228 |
| `Transaction Documents/Stock Purchase Model Agmts & Templates/Stock Purchase Agmt v1.docx` | 196863 |
| `Transaction Documents/Stock Purchase Model Agmts & Templates/Stock-Purchase-Agreement template - nvca model.docx` | 134001 |
| `Transaction Documents/Stock Purchase Model Agmts & Templates/World425 Draft Reps and Warrants.docx` | 40211 |
| `Transaction Documents/misc/Term Sheet Template.docx` | 17382 |

#### `apps_data.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `calendar/Calendar/world425.law@c-mercor.com.ics` | 189 |
| `chat/Google Chat/Groups/DM lpDA-iAAAAE/messages.json` | 938 |
| `chat/Google Chat/Groups/DM ro5g-iAAAAE/messages.json` | 380 |
| `chat/Google Chat/Users/User 105701983810681243622/user_info.json` | 323 |
| `mail/Mail/All mail Including Spam and Trash.mbox` | 21036 |

## Execution Environment

Linux Docker container + document/application world. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
