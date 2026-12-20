# Colorado incident-notification analysis

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::world423-js-02-28821806` · APEX-Agents-Law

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
It has come to our attention that some of the data transferred by the "Diagnostics Analytics Module" related to residents of Colorado. Does Colorado Law require us to notify Colorado residents of this data transfer?

For context: our own customer records hold Colorado residents' names alongside medical information about those residents. The question is whether what the Module actually sent triggers the notice duty.

Please respond to me here as a memo that sets out the requirements under the relevant laws and analyses Northstar's situation against the incident documentation. Work from "Colorado Notification of Security Breach.pdf" in Relevant Laws, and "Analytics Module - for Supervisory Review.docx" and "Communication Log - Northstar to BlueQuill.docx" in Incident Documentation. Where the internal incident timeline conflicts with those two about what was transferred, those two control, and treat the investor FAQ as public messaging rather than evidence.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

This task has 9 task-specific LLM verification criteria. Each criterion is checked as met/not met against the required final response or actual artifact. The configured task aggregation is unweighted; each listed task criterion has equal nominal importance. Partial task credit comes from satisfying a subset of criteria, not from awarding fractional credit to an unmet conjunctive criterion.

The scoring configuration is task_score_unweighted_and_universal_penalty, with final floor 0, ceiling 1, universal penalty cap 0.2, edit/creation/deletion penalty-point settings 2/2/5, style cap 10, undesired-change cap 90 and total negative-point scale 100. This task config lists task verifiers only. The shared Archipelago scorer implementation is not present in the audited local source snapshot, so an exact universal-penalty formula or dependency-gating rule is not reconstructed from parameter names. Dependency edges below are preserved as metadata, not invented automatic-zero gates.

Configured expected output: message_in_console.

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

Criterion 1: States that a disclosure of a security breach to affected Colorado residents is required unless a good faith investigation determines that a misuse of personal information is not reasonably likely to occur
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Section 6-1-716(2) titled "Disclosure of Breach" provides:

A covered entity that maintains, owns, or licenses computerized data that includes personal information about a resident of Colorado shall, when it becomes aware that a security breach may have occurred, conduct in good faith a prompt investigation to determine the likelihood that personal information has been or will be misused.  The covered entity shall give notice to the affected Colorado residents unless the investigation determines that the misuse of information about a Colorado resident has not occurred and is not reasonably likely to occur. Notice must be made in the most expedient time possible and without unreasonable delay, but not later than thirty days after the date of determination that a security breach occurred, consistent with the legitimate needs of law enforcement and consistent with any measures necessary to determine the scope of the breach and to score the reasonable integrity of the computerized data system.

Criterion 2: States that a security breach means the unauthorized acquisition of unencrypted computerized data that compromises the integrity of personal data maintained by a covered entity
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Section 6-1-716(1)(h) defines "Security Breach" as:
the unauthorized acquisition of unencrypted computerized data that compromises the security, confidentiality, or integrity or personal information maintained by a covered entity. Good faith acquisition of personal information by an employee or agent of a covered entity for the covered entity's business purposes is not a security breach if the personal information is not used for a purpose unrelated to the lawful operation of the business or is not subject to further unauthorized disclosure.

Criterion 3: States that Northstar maintains personal information
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Section 6-1-716(1)(g)(I) defines "Personal Information" as:
(A)...a Colorado resident's first name or first initial and last name in combination with any one or more of the following data elements that relate to the resident, when the data elements are not encrypted, redacted, or secured by any other method rendering the name or the element unreadable or unusable: Social security number; student, military, or passport identification number; driver's license number or identification card number; medical information; health insurance identification number; or biometric data;
(B) A Colorado resident's username or e-mail address, in combination with a password or security questions and answers, that would permit access to an online account; or
(C) A Colorado resident's account number or credit or debit card number in combination with any required security code, access code, or password that would permit access to that account.
(II) "Personal Information" does not include publicly available information that is lawfully made available to the general public from federal, state, or local government records or widely distributed media.

Criterion 4: States that Northstar is a covered entity
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Section 6-1-716(b) defines "covered entity" as:

a person...that maintains, owns, or licenses personal information in the course of the person's business, vocation, or occupation. "Covered entity" does not include a person acting as a third-party service provider as defined in subsection (1)(i) of this section. 

Northstar is a covered entity because it maintains personal information.
Declared dependency criteria: 3.

Criterion 5: States that the Diagnostics Analytics Module transmitted only metadata that is not personal information as defined in 6-1-716(1)(g)(I)
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Here, there is no evidence that BlueQuill would be able to identify any person using the metadata, therefore the personal data was not compromised and the transmission of the data did not constitute a security breach.

Criterion 6: States that there is no evidence that BlueQuill can identify any individual using the metadata it received from the "Diagnostics Analytics Module."
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Here, there is no evidence that BlueQuill would be able to identify any person using the metadata, therefore the personal data was not compromised and the transmission of the data did not constitute a security breach.

Criterion 7: States that the personal information maintained by Northstar was not compromised in its security, confidentiality or integrity within the meaning of 6-1-716(1)(h)
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The Module's transmission of the data constitutes a security breach only if it comprised the personal data held by NorthStar. Here, there is no evidence that BlueQuill would be able to identify any person using the metadata, therefore the personal data was not compromised and the transmission of the data did not constitute a security breach.
Declared dependency criteria: 5, 6.

Criterion 8: States that transmission of the data by the "Diagnostics Analytics Module" did not constitute a security breach under Colorado law
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The Module's transmission of the data constitutes a security breach only if it comprised the personal data held by NorthStar. Here, there is no evidence that BlueQuill would be able to identify any person using the metadata, therefore the personal data was not compromised and the transmission of the data did not constitute a security breach.
Declared dependency criteria: 7, 2.

Criterion 9: States that Northstar is not required to notify affected Colorado residents of the data transferred by the "Diagnostics Analytics Module"
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: If the transmission of the data by the Module constitutes a security breach, Northstar would have a duty to disclose the breach unless it determines, after a good faith investigation, that the data has not been misused and it is unlikely that misuse of the information will occur. In this case there is no evidence that the transmission of the data to BlueQuill has led to the misuse of personal information or is reasonably likely to occur. BlueQuill does not have access to any personal information and there is no indication that BlueQuill can obtain access to personal information using the metadata.
Declared dependency criteria: 1, 8.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

This task starts with an existing document/application world. Its input is the initial filesystem and application data, not just the task question. The two original archives listed below contain that starting state; they are shared by tasks using the same world. Their file inventories have been verified, but the archives have not been publicly uploaded. They contain original inputs, not agent-produced answers or experimental results.

There are **2 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `filesystem.tar.gz` | Original archive prepared; public upload pending approval | 144665285 |
| `apps_data.tar.gz` | Original archive prepared; public upload pending approval | 1768141 |

### Files in the initial world

The complete archive contents are listed below. This is the initial world available through task tools; the task description specifies which documents to use.

#### `filesystem.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `GDPR Case Law/Breach insufficient for damages ECJ decision.pdf` | 223257 |
| `GDPR Case Law/Case Summaries/5 Lessons from Article 32 fines.pdf` | 514779 |
| `GDPR Case Law/Case Summaries/CJEU publishes an updated Fact Sheet.png` | 1495297 |
| `GDPR Case Law/Case Summaries/ECJ Privacy Case Summaries.pdf` | 1067913 |
| `GDPR Case Law/Case Summaries/EU Privilege Details.pdf` | 197221 |
| `GDPR Case Law/Case Summaries/one_stop_shop_case_digest_security_data_breach_en.docx` | 205404 |
| `GDPR Case Law/Case Summaries/one_stop_shop_case_digest_security_data_breach_en.pdf` | 1859864 |
| `GDPR Case Law/Copy of Breach insufficient for damages ECJ decision.pdf` | 223257 |
| `GDPR Case Law/Dedalus Biologie SAS.pdf` | 486603 |
| `GDPR Case Law/Deutsche Wohnen.pdf` | 273060 |
| `GDPR Case Law/F.F. v Österreichische Datenschutzbehörde.pdf` | 546660 |
| `GDPR Case Law/FT v. DW.pdf` | 681267 |
| `GDPR Case Law/Facebook Ireland and Others.pdf` | 346304 |
| `GDPR Case Law/GP v. juris.pdf` | 402737 |
| `GDPR Case Law/Google (Territorial scope of dereferencing).pdf` | 281419 |
| `GDPR Case Law/In the Matter of the General Data Protection Regulation.pdf` | 1631986 |
| `GDPR Case Law/Knuddels.pdf` | 960589 |
| `GDPR Case Law/Land Hessen.pdf` | 555871 |
| `GDPR Case Law/Latvijas Republikas Saeima.pdf` | 368589 |
| `GDPR Case Law/Luxembourg Business Registers.pdf` | 326366 |
| `GDPR Case Law/Meta Platforms and Others (General terms of use of a social network).pdf` | 424817 |
| `GDPR Case Law/Nacionalinis visuomenės sveikatos centras Case.pdf` | 293656 |
| `GDPR Case Law/Österreichische Datenschutzbehörde.pdf` | 252645 |
| `GDPR Case Law/Pankki.pdf` | 453859 |
| `GDPR Case Law/RW.pdf` | 526099 |
| `GDPR Case Law/Schrems I.pdf` | 1368586 |
| `GDPR Case Law/Schrems II.pdf` | 1749608 |
| `GDPR Case Law/Single Resolution Board v European Data Protection Supervisor.pdf` | 1027475 |
| `GDPR Case Law/VB.pdf` | 782438 |
| `GDPR Case Law/Vodafone.pdf` | 1191373 |
| `GDPR Case Law/X-FAB.pdf` | 307971 |
| `Governance Files/Actors & Roles Table.xlsx` | 51855 |
| `Governance Files/Awareness Timeline.xlsx` | 20716 |
| `Governance Files/Internal Memo Foundational GDPR Reference Tables – Purpose and Use.docx` | 10628 |
| `Governance Files/PRIV-01 V.1 Vendor & Subprocessor Management Policy.docx` | 13065 |
| `Governance Files/PRIV-01 V.2 Vendor & Subprocessor Management Policy.docx` | 14429 |
| `Governance Files/PRIV-02 V.1 International Data Transfers Policy.docx` | 11801 |
| `Governance Files/PRIV-02 V.2 International Data Transfers Policy.docx` | 12980 |
| `Governance Files/PRIV-03 V.1 RoPA & Processing Inventory SOP.docx` | 12751 |
| `Governance Files/PRIV-03 V.2 RoPA & Processing Inventory SOP.docx` | 12539 |
| `Governance Files/PRIV-04 V.1 Breach & Incident Response Policy.docx` | 13315 |
| `Governance Files/PRIV-04 V.2 Breach & Incident Response Policy.docx` | 12774 |
| `Governance Files/Processing Activities Table.xlsx` | 51776 |
| `Governance Files/RoPA - Controller.xlsx` | 54038 |
| `Governance Files/RoPA - Processor.xlsx` | 51646 |
| `Governance Files/SEC-01 V.1 Security & Change-Management Standard .docx` | 12547 |
| `Governance Files/SEC-01 V.2 Security & Change-Management Standard .docx` | 12273 |
| `Governance Files/Vendor and Subprocessor Register.xlsx` | 52106 |
| `Incident Documentation/AWS Letter.docx` | 8359 |
| `Incident Documentation/Analytics Module - Northstar Intenal Postmortem.docx` | 223360 |
| `Incident Documentation/Analytics Module - for Supervisory Review.docx` | 222301 |
| `Incident Documentation/Communication Log - Northstar Internal.docx` | 219085 |
| `Incident Documentation/Communication Log - Northstar to BlueQuill.docx` | 9113 |
| `Incident Documentation/Communication Log - Northstar to Zellwerk.docx` | 12154 |
| `Incident Documentation/Communication Log - Zellwerk Internal.docx` | 9167 |
| `Incident Documentation/Deliverables/Annex 1 – Northstar EU Incident Record & Classification Worksheet.docx` | 11494 |
| `Incident Documentation/Deliverables/Annex 2 – Processor-to-Controller Notification Template.docx` | 9959 |
| `Incident Documentation/Deliverables/Annex 3 – Controller-to-Supervisory Authority Notification Template.docx` | 9874 |
| `Incident Documentation/Deliverables/Annex 4 – Optional Data-Subject Notification Skeleton.docx` | 9109 |
| `Incident Documentation/Deliverables/Annex A – Northstar EU Processing Activities Snapshot.xlsx` | 5870 |
| `Incident Documentation/Deliverables/Annex B – Vendor and Transfer Register Excerpt.xlsx` | 51375 |
| `Incident Documentation/Deliverables/Annex C - 0-180 Day Remediation Roadmap.xlsx` | 55477 |
| `Incident Documentation/Deliverables/Copy of GDPR Gap Assessment Report.docx` | 792846 |
| `Incident Documentation/Deliverables/Executive Briefing Deck.pptx` | 9456638 |
| `Incident Documentation/Deliverables/GDPR Gap Assessment Report.docx` | 792846 |
| `Incident Documentation/Deliverables/Master GDRP Gap Table.xlsx` | 52496 |
| `Incident Documentation/Deliverables/Quick Reference – What To Do During an Incident.docx` | 8224 |
| `Incident Documentation/Deliverables/Revised Incident Notification Playbook.docx` | 344177 |
| `Incident Documentation/Internal Report_ Incident Timeline.docx` | 1303941 |
| `Incident Documentation/List of Persons Involved.docx` | 9212 |
| `Incident Documentation/Northstar Detailed Technical Architecture.pdf` | 433158 |
| `Incident Documentation/Northstar Initial Finance Memo.docx` | 9618 |
| `Incident Documentation/Northstar Initial Financial Data.xlsx` | 5953 |
| `Incident Documentation/Northstar Technical Impact Assessment.docx` | 227282 |
| `Incident Documentation/Northstar health-related product identifiers.xlsx` | 5640 |
| `Incident Documentation/Privileged Assessment.docx` | 222777 |
| `Incident Documentation/Root Cause Analysis.docx` | 227358 |
| `Liability Standards/71  Guide to the GDPR  Remedies and liabilities.pdf` | 132222 |
| `Liability Standards/Art. 82 GDPR – Right to compensation and liability - General Data Protection Regulation (GDPR).pdf` | 72874 |
| `Liability Standards/Ascend-Group-GDPR-DO-Cyber-Article.pdf` | 469225 |
| `Liability Standards/CNIL v. TV Service Provider.pdf` | 246478 |
| `Liability Standards/Data protection liabilities for C-suite.png` | 2076109 |
| `Liability Standards/ECJ_ Mere breach of GDPR does not justify a.png` | 1230256 |
| `Liability Standards/Employer held liable for privacy damages caused by employees_ European Court of Justice ruling - Lexology.pdf` | 275571 |
| `Liability Standards/Employers liable for employees_ GDPR errors -.png` | 2442209 |
| `Liability Standards/European Advocate General rejects the need.png` | 1185578 |
| `Liability Standards/GDPR and the Uniform Foreign Country Money.png` | 3085827 |
| `Liability Standards/German Court grants non-material GDPR damages following data breach.pdf` | 941100 |
| `Liability Standards/Professional Negligence Claims arising out of.png.pdf` | 61481 |
| `Liability Standards/What Happens When an Employee Breaches GDPR_ .png` | 4985854 |
| `Liability Standards/What US-Based Companies Need to Know About GDPR.png` | 3095726 |
| `Liability Standards/gdpr_enforcement US firms.pdf` | 179355 |
| `PR-Press/BlueQuill Analytics — Official Statement.docx` | 8442 |
| `PR-Press/Digital Supply Chain Journal Article.docx` | 8845 |
| `PR-Press/Investor Letter and FAQ.docx` | 11087 |
| `PR-Press/MedTech Supply Europa Article (German).docx` | 1294466 |
| `PR-Press/TechSignal Article.docx` | 410084 |
| `PR-Press/Zellwerk — Public Statement.docx` | 8920 |
| `PR-Press/“Digital Omnibus”_ EU Commission wants to weaken the General Data Protection Regulation and AI regulation.pdf` | 409002 |
| `Relevant Laws/3 Years Later_ An Analysis of GDPR Enforcement _ Strategic Technologies Blog _ CSIS.pdf` | 605972 |
| `Relevant Laws/42  Guide to the GDPR  Personal data breaches and notification.pdf` | 155108 |
| `Relevant Laws/45 CFR Part 164 Subpart D (up to date as of 10-15-2025).pdf` | 71107 |
| `Relevant Laws/45 CFR Part 164 Subpart E (up to date as of 10-15-2025).pdf` | 552516 |
| `Relevant Laws/5 Steps to Set Up a GDPR Training Program _ DASCIN _ The Data Science Institute.pdf` | 1216298 |
| `Relevant Laws/815-Data-protection_en.pdf` | 1193118 |
| `Relevant Laws/Anonymisation and pseudonymisation _ Data Protection Commission.pdf` | 114160 |
| `Relevant Laws/California Civil Code § 1798.82 (2024) ...des and Statutes __ U.S.pdf` | 402325 |
| `Relevant Laws/Chapter 11_ Obligations of processors – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 240630 |
| `Relevant Laws/Chapter 13_ Cross-Border Data Transfers – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 299980 |
| `Relevant Laws/Chapter 16_ Remedies and sanctions – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 224194 |
| `Relevant Laws/Chapter 17_ Issues subject to national law – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 170336 |
| `Relevant Laws/Chapter 18_ Relationships with other laws – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 142034 |
| `Relevant Laws/Chapter 7_ Legal basis for processing – Unlocking the EU General Data Protection Regulation _ White & Case LLP.pdf` | 241552 |
| `Relevant Laws/Colorado AI Act.pdf` | 1071464 |
| `Relevant Laws/Colorado Notification of Security Breach.docx` | 401880 |
| `Relevant Laws/Colorado Notification of Security Breach.pdf` | 714034 |
| `Relevant Laws/Colorado Privacy Act.pdf` | 238728 |
| `Relevant Laws/Commission Implementing Decision (EU) 2021-915 of 4 June 2021 on standard contractual clauses between controllers and processors.pdf` | 744890 |
| `Relevant Laws/Copy of GDPR Full Text.pdf` | 814932 |
| `Relevant Laws/Data Subject Access Request (DSAR) for GDPR Compliance _ DataGrail.pdf` | 2146879 |
| `Relevant Laws/Data protection laws in the Netherlands -.png` | 2280408 |
| `Relevant Laws/Dutch General General Data Protection Regulation Implemention Act.pdf` | 384982 |
| `Relevant Laws/Dutch Supervisory Authority imposes a fine on.png` | 1308110 |
| `Relevant Laws/EU SCC Module 2.pdf` | 272951 |
| `Relevant Laws/EU SCC Module 3.pdf` | 259622 |
| `Relevant Laws/European Health Data Space Regulations.pdf` | 2061578 |
| `Relevant Laws/FTC Act Section 5 Deceptive and Unfair Trade Practices.pdf` | 72953 |
| `Relevant Laws/FTC GoDaddy.pdf` | 1120367 |
| `Relevant Laws/FTC Policy Statement on Deception.pdf` | 79535 |
| `Relevant Laws/FTC Policy Statement on Unfairness.pdf` | 3226066 |
| `Relevant Laws/FTC Verkada.pdf` | 1731369 |
| `Relevant Laws/GDPR Full Text.pdf` | 814932 |
| `Relevant Laws/GDPR Recitals and Full Text.docx` | 744677 |
| `Relevant Laws/GDPR Recitals and Full Text.pdf` | 4870885 |
| `Relevant Laws/GDPR SCC.pdf` | 884814 |
| `Relevant Laws/GDPR Training.pdf` | 694884 |
| `Relevant Laws/Guidelines on the concepts of controller and.pdf` | 859797 |
| `Relevant Laws/Investigating GDPR Fines in the Light of Data.pdf` | 477673 |
| `Relevant Laws/NIS2.pdf` | 1326245 |
| `Relevant Laws/New York Section 899-AA.pdf` | 833897 |
| `Relevant Laws/One Year In - GDPR Fines and Investigations against U.S.-Based Firms.pdf` | 189495 |
| `Relevant Laws/Putting a price on data protection infringement.pdf` | 312270 |
| `Relevant Laws/Records of Processing Activities (RoPA) under Article 30 GDPR.pdf` | 2611886 |
| `Relevant Laws/Regulators, Enforcement Priorities and.png` | 658373 |
| `Relevant Laws/SCC & FAQ after Schrems II.pdf` | 7232390 |
| `Relevant Laws/SHIELD Act _ New York State Attorney General.pdf` | 277411 |
| `Relevant Laws/The EU General Data Protection Regulation - An Analysis of Enforcement Trends - USITC.pdf` | 1004176 |
| `Relevant Laws/The History of the General Data Protection.png` | 1369811 |
| `Relevant Laws/The Standard Data Protection Model.pdf` | 3294171 |
| `Relevant Laws/WORKING PARTY 29 POSITION PAPER.pdf` | 144630 |
| `Relevant Laws/What is a Data Subject Access Request (DSAR) – Data Privacy Manager.pdf` | 2207084 |
| `Relevant Laws/Who is the competent data protection authority for your company_.pdf` | 21590 |
| `Relevant Laws/Whos-a-National-Security-Risk-The-Changing-Transatlantic-Geopolitics-of-Data-Transfers_Final-1.pdf` | 1364041 |
| `Relevant Laws/dla-piper-fines-and-data-breach-survey-2025.pdf` | 2978653 |
| `Relevant Laws/eCFR __ 45 CFR Part 164 Subpart C -- Se...pdf` | 4777751 |
| `Relevant Laws/ePrivacy Directive and national implementation.pdf` | 165451 |
| `Relevant Laws/edpb guidlines on automated individual decision-making.pdf` | 2813711 |
| `Relevant Laws/edpb_guidelines_05-2021_interplay_between_the_application_of_art3-chapters-transfers.pdf` | 826412 |
| `Relevant Laws/edpb_guidelines_202209_personal_data_breach_notification_v2.0_en.pdf` | 659229 |
| `Relevant Laws/edpb_guidelines_202402_article48_v2_en.pdf` | 653670 |
| `Relevant Laws/edpb_guidelines_2_2018_derogations_en.pdf` | 750247 |
| `Relevant Laws/edpb_guidelines_technical_scope_art_53_eprivacydirective.pdf` | 1644493 |
| `Relevant Laws/edpb_recommendations_supplementarymeasurestransferstools_en.pdf` | 1374391 |
| `Relevant Laws/key-takeaways-from-the-european-commissions-article-28.pdf` | 80562 |
| `Relevant Laws/pseudonymisation guidelines.pdf` | 4302580 |
| `Sample Documents/Conduct a GDPR GAP Analysis - EU GDPR.png` | 616330 |
| `Sample Documents/DPIA Accountability.pdf` | 1600191 |
| `Sample Documents/DPIA dutch guidelines.png` | 4055103 |
| `Sample Documents/DPIA guidelines.pdf` | 1153071 |
| `Sample Documents/Data Flow Maps—Increasing Data Processing Transparency and Privacy Compliance in the Enterprise.pdf` | 288702 |
| `Sample Documents/Data Processing Agreement - Template.docx` | 13484 |
| `Sample Documents/Data Protection Addendum (DPA) - Employ.pdf` | 417922 |
| `Sample Documents/Draft practical guide - Transfer impact assessment.pdf` | 495122 |
| `Sample Documents/EU_SCCs_Controller_To_Controller_June2021.docx` | 43528 |
| `Sample Documents/EU_SCCs_Controller_To_Processor_June2021.docx` | 43153 |
| `Sample Documents/EU_SCCs_Processor_To_Controller_June2021.docx` | 33397 |
| `Sample Documents/EU_SCCs_Processor_To_Processor_June2021.docx` | 44250 |
| `Sample Documents/GDPR Flowcharts and Checklists.pdf` | 2564952 |
| `Sample Documents/GDPR Gap Analysis.pdf` | 347552 |
| `Sample Documents/GDPR compliance checklist for US companies -.png` | 1647050 |
| `Sample Documents/GDPR creating data flow maps - Termageddon.png` | 2533794 |
| `Sample Documents/GDPR_Roadmap.pdf` | 49861 |
| `Sample Documents/Gap Assessment Sample.pdf` | 530833 |
| `Sample Documents/How to Conduct a GDPR Gap Analysis – Nine.png` | 1281789 |
| `Sample Documents/Lucid Transfer Impact Assessment Draft.pdf` | 139941 |
| `Sample Documents/Mapping Data Flows - Checklist.pdf` | 924577 |
| `Sample Documents/Microsoft Word - dpia-template-v1.docx.pdf` | 81745 |
| `Sample Documents/NIST Privacy Framework.pdf` | 1830030 |
| `Sample Documents/The 5 SOC 2 Trust Services Criteria Explained _ CSA.pdf` | 1287671 |
| `Sample Documents/The GDPR Playbook_ Discover, Plan, and Act on the Upcoming EU Data Protection Regulation.pdf` | 338768 |
| `Sample Documents/Vanta Report for Terra.pdf` | 547808 |
| `Sample Documents/dpia-template.pdf` | 450347 |

#### `apps_data.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `calendar/Calendar/world423.law@c-mercor.com.ics` | 189 |
| `chat/Google Chat/Groups/DM rxyg-iAAAAE/messages.json` | 380 |
| `chat/Google Chat/Groups/DM skZs-iAAAAE/messages.json` | 938 |
| `chat/Google Chat/Users/User 100950814108262882760/user_info.json` | 323 |
| `mail/Mail/All mail Including Spam and Trash.mbox` | 2532013 |

## Execution Environment

Linux Docker container + document/application world. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
