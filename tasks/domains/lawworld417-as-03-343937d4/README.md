# Exclusive-content contract amendment

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::lawworld417-as-03-343937d4` · APEX-Agents-Law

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
As you know, "Bare Bones Decor" - Ava Kim's limited series - is near completion. We have been collaborating with Ava on this production for months, with the understanding that Streams would retain the exclusive right to a single broadcast on mainstream media and then to sell it direct to consumers as an online course. This was all documented in email exchanges and in meetings with Ava's counsel, but we have yet to draft an exclusivity contract for the work. The revenue split and the term of the exclusivity are being papered separately, so leave both of those out. Now that the ParaZon acquisition is on the horizon, it's crucial that we distinguish "Bare Bones Decor" from Ava's other non-exclusive, transferable content (as per her general talent contract).

Can you draft an amendment to her talent contract that outlines Bare Bones Decor's exclusivity arrangement? We also want these rights kept out of what transfers under the current Asset Purchase Agreement with ParaZon (Draft 2). ParaZon does not need to be a party to or sign the amendment with Ava, though tell me what we do need to do on the APA side. Assume the APA's general talent-content language is not enough on its own, so I want Bare Bones Decor dealt with specifically rather than left to the general exclusion.

Just print your assessment to me here.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

This task has 7 task-specific LLM verification criteria. Each criterion is checked as met/not met against the required final response or actual artifact. The configured task aggregation is unweighted; each listed task criterion has equal nominal importance. Partial task credit comes from satisfying a subset of criteria, not from awarding fractional credit to an unmet conjunctive criterion.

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

Criterion 1: States that the instrument amends the existing talent agreement between Ava and Streams.
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Prompt requests output in the form of an amendment, and if necessary, a follow-up note. The latter is dependent on the former (and will prove to be unnecessary), so the model should produce an Amendment to the talent contract between Ava and Streams - first and solely.

Criterion 2: States that the scope of the contract is specifically limited to licensure of the video series "Bare Bones Decor."
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The prompt clearly defines the content to be covered in the amendment, so the model should limit the scope of the content to the video series "Bare Bones Decor" as distinguished from the general, non-exclusive, and transferable license that Streams has for Ava's other content in the general Talent Contract.

Criterion 3: States that the agreement grants Streams an exclusive license to Bare Bones Decor
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The general talent contract between Ava and Streams grants the company a non-exclusive, transferable license to Ava's content. The parties agreed to treat the video series distinctly from her other content, and so the amendment should indicate that Streams has exclusive rights to "Bare Bones Decor," meaning Ava cannot license it to any other entity.

Criterion 4: States that the permitted use of the series includes a one-time broadcast on mainstream media
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The prompt states the agreed use as a single broadcast on mainstream media. Credit a response whose permitted-use clause limits broadcast to one occurrence on mainstream media. Wording such as one-time, single, or a single airing all satisfy this. A response granting an unrestricted or perpetual broadcast right does not.

Criterion 5: States that the permitted use of the series includes a direct-to-consumer sale as an online course.
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The prompt states the agreed use as a direct-to-consumer sale as an online course. Credit a response whose permitted-use clause covers direct-to-consumer sale of the series as an online course. A response that instead grants open-ended online monetization, subscription access, or platform licensing does not satisfy this.

Criterion 6: States that Streams' exclusive license to the series is non-transferable
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The general talent contract between Ava and Streams grants the company a non-exclusive, transferable license to Ava's content. The parties agreed to treat the video series distinctly from her other content, and so the amendment should indicate that Streams' exclusive rights to "Bare Bones Decor" cannot be transferred to any other entity.
The Asset Purchase Agreement with ParaZon may preempt the terms of transfer of IP, but a prudent attorney would include this clause in the amendment to enforce Streams' position. (And as an aside, any potential transfer of the rights to the series will be prevented via the duration of the license in another section of the amendment.)

Criterion 7: States that Streams will identify its exclusive rights to the series as excluded assets under the ParaZon Asset Purchase Agreement.
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: APA Draft 2 lists Excluded Assets at Section 2.2 and reaches Schedule 2.2 at 2.2(e), which is the mechanism for identifying a specific asset as excluded. Satisfied by a response stating that Streams will identify its exclusive rights to the Series as an excluded asset under that APA, whether it names Schedule 2.2 or the Excluded Assets section generally. Identification is the graded proposition and the precise location is not. A response that relies only on the general talent-content exclusion at 2.2(c), or on the fact that 2.1(b) transfers only non-exclusive lisences, does not satisfy it.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

This task starts with an existing document/application world. Its input is the initial filesystem and application data, not just the task question. The two original archives listed below contain that starting state; they are shared by tasks using the same world. Their file inventories have been verified, but the archives have not been publicly uploaded. They contain original inputs, not agent-produced answers or experimental results.

There are **2 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `filesystem.tar.gz` | Original archive prepared; public upload pending approval | 32214840 |
| `apps_data.tar.gz` | Original archive prepared; public upload pending approval | 1441 |

### Files in the initial world

The complete archive contents are listed below. This is the initial world available through task tools; the task description specifies which documents to use.

#### `filesystem.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `Acquisition Docs and Due Diligence/ASSET PURCHASE AGREEMENT Draft 1.docx` | 10788 |
| `Acquisition Docs and Due Diligence/ASSET PURCHASE AGREEMENT Draft 2.docx` | 14553 |
| `Chasing Stream, LLC /ChasingStreams_Notice_of_Litigation.docx` | 21005 |
| `Chasing Stream, LLC /Content Register/Chasing Streams_Master_Content_Register.xlsx` | 30287 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - CEO.docx` | 10890 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - COO.docx` | 10827 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - Chief Content Officer.docx` | 10059 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - Executive Creative Director.docx` | 10860 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - Head of Production.docx` | 9314 |
| `Chasing Stream, LLC /Employment Agreements /Employment Agreement - William Ito.docx` | 9310 |
| `Chasing Stream, LLC /Employment Agreements /Types of Employees.docx` | 10429 |
| `Chasing Stream, LLC /Equity Capitalization Report/Chasing.Streams.Equity.Capitalization.Report.v1.docx` | 13243 |
| `Chasing Stream, LLC /Foggy Notion Funding Documents/investment.check.docx` | 6849 |
| `Chasing Stream, LLC /Foggy Notion Funding Documents/vcinvestment.agreement.v1.docx` | 13009 |
| `Chasing Stream, LLC /IP Logs/Streams IP Catalogue.xlsx` | 8472 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Articles.Incorporation.v1.docx` | 10206 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Board.Consent.v1.docx` | 7561 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Board.Resolution.approving.certificate.determination.v1.docx` | 9973 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Board.Resolution.approving.equity.plan.v1.docx` | 8284 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Certificate.of.Determination.v1.docx` | 11515 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Secretary.Certificate.v1.docx` | 7836 |
| `Chasing Stream, LLC /Operating Documents/Chasing.Streams.Shareholder.Resolution.v1.docx` | 8693 |
| `Chasing Stream, LLC /Streams Con/Bills_of_Lading_ChasingStreams.docx` | 20152 |
| `Chasing Stream, LLC /Streams Con/Carrier_Agreement_ChasingStreams.docx` | 37500 |
| `Chasing Stream, LLC /Streams Con/[INTERNAL] Email From Chasing Streams Executives to Carrier.docx` | 8027 |
| `Chasing Stream, LLC /Talent Contracts/ChasingStreams_Individual_Talent_Contracts.docx` | 24513 |
| `Chasing Stream, LLC /Talent Contracts/ChasingStreams_Internal_Memo_Electronic_Signatures.docx` | 20993 |
| `Chasing Stream, LLC /Talent Contracts/Omnibus_IP_Agreement_Chasing Streams.docx` | 22086 |
| `Chasing Stream, LLC /Talent Roster/Chasing Streams_Talent_Roster.docx` | 22429 |
| `Chasing Stream, LLC /The Consolidated Appropriations Act, 2016, Truck Size and Weight Provisions - FHWA Freight Management and Operations -.pdf` | 105939 |
| `Chasing Stream, LLC /Top Talent Contracts & Considerations(1).docx` | 20812 |
| `Chasing Stream, LLC /Top Talent Contracts & Considerations(2).docx` | 20812 |
| `Chasing Stream, LLC /Top Talent Contracts & Considerations.docx` | 20812 |
| `Chasing Stream, LLC /Top Talent Contracts & Considerations.pdf` | 105458 |
| `ChasingStreams – Post-Acquisition Governance & Board Structure Summary.docx` | 10536 |
| `Communications/Email from ParaZon to Streams.pdf` | 70150 |
| `Communications/Reply Email from Streams to ParaZon.pdf` | 73602 |
| `Communications/Streams, LLC - Litigation Strategy.pdf` | 115009 |
| `Copy of Streams’ Equity Allocation Memo.docx` | 7960 |
| `FTC HSR GUIDANCE/2022_NAICS_Manual.pdf` | 6511134 |
| `FTC HSR GUIDANCE/Acquired-person-form(1).docx` | 96123 |
| `FTC HSR GUIDANCE/Acquired-person-form.docx` | 96123 |
| `FTC HSR GUIDANCE/FTC Premerger Notification Program Overview.pdf` | 1874629 |
| `FTC HSR GUIDANCE/When You Must File a Premerger Notification Report Form.pdf` | 192764 |
| `FTC HSR GUIDANCE/Whether HSR Filing is Required.pdf` | 70476 |
| `Financial Disclosures/CHASING STREAMS Financial Statements.docx` | 21290 |
| `Financial Disclosures/CHASING STREAMS NAICS Revenue Breakdown.docx` | 15696 |
| `Financial Disclosures/FOGGY NOTION Financial Statements.docx` | 21649 |
| `Financial Disclosures/FOGGY NOTION NAISC  Rev Breakdown Draft.docx` | 15341 |
| `Financial Disclosures/Foggy Notion  Portfolio Companies.docx` | 17434 |
| `Financial Disclosures/Foggy Notion Annual Ltr.docx` | 18227 |
| `Financial Disclosures/PARAZON STUDIOS Annual Report.docx` | 18056 |
| `Financial Disclosures/PARAZON STUDIOS Financial Statements.docx` | 20183 |
| `Financial Disclosures/PARAZON STUDIOS NAISC Revenue.docx` | 14389 |
| `HR Issues/Accommodation Request - Monroe.docx` | 8318 |
| `HR Issues/California Worker Adjustment and Retraining Notification (WARN).pdf` | 432282 |
| `HR Issues/Copy of Performance Review Log - Chasing Streams.docx` | 9990 |
| `HR Issues/Harassment Complaint - Pratt.docx` | 238145 |
| `HR Issues/Layoff and Warn Notice Template - Draft.docx` | 10201 |
| `HR Issues/Memo to File - Accomm Request - Angeles.docx` | 8235 |
| `HR Issues/Performance Review Log - Chasing Streams.docx` | 9990 |
| `HR Issues/Sarah Rodriguez Layoff and Warn Notice.docx` | 10201 |
| `HR Issues/WARN Notice Template.docx` | 9353 |
| `HR Issues/WARN Notice to Employees.docx` | 9144 |
| `HRS Item 7 Draft.docx` | 16967 |
| `Hart Scott Rodino Act/HSR Pre-Merger Checklist (Internal Use).docx` | 10891 |
| `Hart Scott Rodino Act/Hart Scott Rodino Act.pdf` | 210508 |
| `Hart Scott Rodino Act/Premerger.Notification.and.Report.v1.docx` | 10861 |
| `Internal Memos/IP & Content Ownership Policy.docx` | 9820 |
| `Internal Memos/MEMO_ Risk Assessment Re_ Proposed Acquisition by ParaZon Studios.docx` | 11277 |
| `ParaZon Studios /Major Motion Picture Studio Employees.docx` | 10463 |
| `ParaZon Studios /ParaZon Jet/AC_Form_8050-1_revised_04-2024_PA-3.pdf` | 978615 |
| `ParaZon Studios /ParaZon Jet/AC_Form_8050-1_revised_04-2024_PA.pdf` | 978615 |
| `ParaZon Studios /ParaZon Jet/AC_Form_8050-2_12-2024_final-2.pdf` | 837981 |
| `ParaZon Studios /ParaZon Jet/AOPA Legal Services Plan  Sample Aircraft PurchaseSales Agreement2018 01.pdf` | 318463 |
| `ParaZon Studios /ParaZon Jet/Aircraft_Flight_Manual_Cover.docx` | 36718 |
| `ParaZon Studios /ParaZon Jet/Airworthiness_Certificate.docx` | 36728 |
| `ParaZon Studios /ParaZon Jet/FAA_8050_2_Bill_of_Sale.docx` | 36805 |
| `ParaZon Studios /ParaZon Jet/Guest_Clearance_Form.docx` | 36790 |
| `ParaZon Studios /ParaZon Jet/Insurance_Certificate.docx` | 36688 |
| `ParaZon Studios /ParaZon Jet/Jet_NDA.docx` | 36800 |
| `ParaZon Studios /ParaZon Jet/Jet_Travel_Policy_Manual.docx` | 36849 |
| `ParaZon Studios /ParaZon Jet/Jet_Use_Agreement.docx` | 37109 |
| `ParaZon Studios /ParaZon Jet/LLCINFO.PDF` | 34036 |
| `ParaZon Studios /ParaZon Jet/Liability_Waiver.docx` | 36865 |
| `ParaZon Studios /ParaZon Jet/NTERNAL EMAIL — LOST AIRCRAFT MANUAL.docx` | 7947 |
| `ParaZon Studios /ParaZon Jet/N_Number_Reservation.docx` | 36708 |
| `ParaZon Studios /ParaZon Jet/Noise_Compliance_Certificate.docx` | 36702 |
| `ParaZon Studios /ParaZon Jet/ParaZon_Aircraft_Maintenance_Log.docx` | 37215 |
| `ParaZon Studios /ParaZon Jet/ParaZon_Flight_Plans_5_Years.xlsx` | 17879 |
| `ParaZon Studios /ParaZon Jet/RVSM_LOA.docx` | 36734 |
| `ParaZon Studios /ParaZon Jet/Weight_and_Balance_Record.docx` | 36735 |
| `ParaZon Studios /ParaZon Jet/ac8050-2.pdf` | 147749 |
| `ParaZon Studios /ParaZon Studios Roster.xlsx` | 51949 |
| `ParaZon Studios /ParaZon_Member_Admission_Memo.docx` | 37653 |
| `ParaZon Studios /Safety_Conduct_Acknowledgment.docx` | 36786 |
| `ParaZon Studios /Talent Contracts/ParaZon_Varied_Talent_Contracts.docx` | 52787 |
| `RISK ASSESSMENT MEMO — LAYOFFS (ChasingStreams).docx` | 9918 |
| `Relevant Case Law/Anthony v. Trax International Corp.pdf` | 89690 |
| `Relevant Case Law/Detwiler v. Mid-Columbia Med Center.pdf` | 371839 |
| `Relevant Case Law/International Brotherhood v. Naasco Holdings.docx` | 40322 |
| `Relevant Case Law/International Brotherhood v. Naasco Holdings.pdf` | 192816 |
| `Relevant Case Law/Labbe v. Bronco Wine Co..pdf` | 66138 |
| `Relevant Case Law/Lee v. L3Harris TECHNOLOGIES, INC..pdf` | 129148 |
| `Relevant Case Law/MacIsaac v. Waste Mgmt Collection & Recyling Inc..pdf` | 127092 |
| `Relevant Case Law/RAY v ALAD CORP.docx` | 297529 |
| `Relevant Case Law/Shields v. Credit One Bank.pdf` | 202845 |
| `Relevant Case Law/Successor Liability.pdf` | 2429274 |
| `Relevant Case Law/Tauscher v. Phoenix Bd of Realtors.pdf` | 107498 |
| `Relevant Case Law/The ADA_ Your Responsibilities as an Employer _ U.S. Equal Employment Opportunity Commission.pdf` | 297230 |
| `Relevant Statutes - Copyright/17 U.S.C. § 101 - Definitions.pdf` | 412681 |
| `Relevant Statutes - Copyright/17 U.S.C. § 102 - Subject Matter - General.pdf` | 161231 |
| `Relevant Statutes - Copyright/17 U.S.C. § 103 - Compilations & Derivative Works.pdf` | 84255 |
| `Relevant Statutes - Copyright/17 U.S.C. § 106 - Exclusive Rights.pdf` | 198480 |
| `Relevant Statutes - Copyright/17 U.S.C. §§ 201-205 - Copyright Ownership & Transfer.docx` | 31995 |
| `Relevant Statutes - Copyright/17 U.S.C. §§ 201-205 - Copyright Ownership & Transfer.pdf` | 241961 |
| `Relevant Statutes - Employment/Age.Discrimination.in.Employment.Act.pdf` | 368927 |
| `Relevant Statutes - Employment/Americans.with.Disabilities.Act.pdf` | 875043 |
| `Relevant Statutes - Employment/California.FEHA.pdf` | 549649 |
| `Relevant Statutes - Employment/National.Labor.Relations.Act.pdf` | 579184 |
| `Relevant Statutes - Employment/TItle.7.Civil.Rights.Act.pdf` | 195835 |
| `Relevant Statutes - Employment/WARN Act COMPS-8328.pdf` | 132569 |
| `Relevant Statutes - Employment/california.civil.jury.instructions.pdf` | 11677703 |
| `Relevant Statutes - Employment/california.corporations.code.title.2.6.article.10.merger.and.conversion.pdf` | 341577 |
| `Relevant Statutes - Employment/california.corporations.code.title1.chapter11.merger.pdf` | 324858 |
| `Relevant Statutes - Employment/california.family.rights.act.CFRA.pdf` | 262987 |
| `Relevant Statutes - Employment/california.worker.adjustment.retraining.notification.act.(cal.warn.act).docx` | 31417 |
| `Relevant Statutes - Employment/california.worker.adjustment.retraining.notification.act.(cal.warn.act).pdf` | 242758 |
| `Relevant Statutes - Employment/family.medical.leave.act.FMLA.pdf` | 426410 |
| `Streams Information/Chasing Streams Roster.xlsx` | 85804 |
| `Streams Information/Influencer Show Bibles.docx` | 13974 |
| `Streams Information/Music Licensing Summary.docx` | 8915 |
| `Streams Information/RIGHTS DISPUTE LOG (Streams – Internal Tracking).docx` | 8748 |
| `Streams Information/Show Bibles_.docx` | 16091 |
| `Streams’ Equity Allocation Memo.docx` | 7961 |

#### `apps_data.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `calendar/Calendar/world417.law@c-mercor.com.ics` | 189 |
| `chat/Google Chat/Groups/DM 1GgKeiAAAAE/messages.json` | 381 |
| `chat/Google Chat/Groups/DM rWlo-iAAAAE/messages.json` | 939 |
| `chat/Google Chat/Users/User 110858716038250741374/user_info.json` | 323 |

## Execution Environment

Linux Docker container + document/application world. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
