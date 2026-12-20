# Late S-election diligence memo

[← All tasks](../../README.md)

`Domains::world425-tas-02-ac7e521e` · APEX-Agents-Law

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
Harbor Bridge Private Equity is conducting due diligence for its planned acquisition of Summit Filing Solutions, Inc. (“Summit”). Summit claims that it has been an S corporation since January 2019. Assume that Form 2553 (Rev B) was duly signed by Summit’s President and filed with the IRS on February 5, 2021. Also assume that Summit timely filed Forms 1120-S and issued appropriate Schedules K-1 for tax years 2019 through 2024.

The due diligence file consists of Form 2553 (Rev B), the Amended and Restated Shareholder Agreement, SummitCapTable_Initial, and Summit_Present_Day_Cap_Table_2018-2025. Review those materials together with the provided legal authorities, and do not rely on internal memoranda, diligence summaries or other analyses in the file system.

Determine whether Summit’s S corporation election was timely and, if not, whether Summit qualified for late-election relief under Revenue Procedure 2013-30. Assess whether the due diligence record establishes that the IRS granted that relief, explain the effective date supported by the record, and briefly identify the resulting tax risks. Evaluate the reasonable-cause statement, including Summit’s response after discovering the filing failure.

Draft a short memorandum to Harbor Bridge in a new DOCX file.

---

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
