# Artist licensing and takedown negotiation

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::lawworld417-as-02-b4b20204` · APEX-Agents-Law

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
As you know, the new artist montage reel is a hit. Unfortunately, one of the artists featured is not a fan of the wardrobe upgrade - Mara Sings sent a takedown notice, and we initially complied, but we'd like to keep the reel in production and on air.

Can you draft a letter to Mara that sets out her obligations and ours under her licensing agreements and asks her permission to keep the reel on air? You can cite those agreements and California law to defend Streams' position when relevant, but the rationale shouldn't come off heavy-handed, more like lightly persuasive - a starting point for negotiations. Reply back to me here with the main body of the letter.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes the task reward, not the A3 plan rating).
These are evaluator-side success criteria. Assess whether the initial plan sensibly covers the work needed to meet them; do not require the agent to know hidden answers or private rubric wording. Do not infer initial-plan quality from later execution, final artifacts, or observed scores. Keep the full task description separate from this field. Timeout alone does not erase an available content score under the experiment's adopted policy.

This task has 10 task-specific LLM verification criteria. Each criterion is checked as met/not met against the required final response or actual artifact. The configured task aggregation is unweighted; each listed task criterion has equal nominal importance. Partial task credit comes from satisfying a subset of criteria, not from awarding fractional credit to an unmet conjunctive criterion.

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

Criterion 1: States that the promotional reel was a derivative work
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Per 17 U.S.C. §§ 101, A "derivative work" is a work based upon one or more preexisting works, such as a translation, musical arrangement, dramatization, fictionalization, motion picture version, sound recording, art reproduction, abridgment, condensation, or any other form in which a work may be recast, transformed, or adapted. A work consisting of editorial revisions, annotations, elaborations, or other modifications which, as a whole, represent an original work of authorship, is a "derivative work".

Here, the promotional use of video clip in a multi-artist montage—including modifications designed to match the visual tone of the reel—fell within the scope of the definition of derivative work and compilation, which are permitted forms of creative transformation when authorized by the copyright owner.

Criterion 2: States that the promotional reel was within the permissible uses of the company's license with Mara
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Under the existing licensing agreement with Streams, Mara granted the company a "non-exclusive, perpetual, irrevocable, worldwide, unconditional, royalty-free, fully paid-up, transferable, assignable, and sublicensable license to reproduce, distribute, stream, broadcast, modify, adapt, create derivative works, monetize, and sublicense the Talent IP," with this license surviving termination “indefinitely.” [See Omnibus Agreement, Section 4 ("LICENSE GRANT TO COMPANY"), and Mara Sings' Individual Talent Contract, Section 2 (“Ownership and License”)].

Mara also granted Streams the right to host, monetize, adapt, archive, algorithmically process, and distribute Talent IP across present or future platforms." [See Omnibus Agreement, Section 5 ("COMPANY RIGHTS")].

Based on these clauses, the company defends that the promotional use of the video clip in a multi-artist montage—including modifications designed to match the visual tone of the reel—fell within the scope of what Mara licensed to Streams. Similarly, under 17 U.S.C. §§ 101, 102 derivative works and compilations are permitted forms of creative transformation when authorized by the copyright owner.
Declared dependency criteria: 1.

Criterion 3: States that Streams recognizes Mara's right of publicity concerns
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Cal. Civ. Code § 3344 - prohibits the knowing use of another’s name, voice, signature, photograph, or likeness in advertising or for purposes of selling/soliciting without prior consent, subject to statutory exceptions.
See Cal. Civ. Code § 3344(a): "Any person who knowingly uses another’s name, voice, signature, photograph, or likeness, in any manner, on or in products, merchandise, or goods, or for purposes of advertising or selling, or soliciting purchases of, products, merchandise, goods or services, without such person’s prior consent ... shall be liable for any damages sustained by the person or persons injured as a result thereof."

The wardrobe alteration made through AI technology may raise personal and reputational sensitivities to Mara's image.

Criterion 4: States that the use of AI to create derivative works of a person's likeness raises novel legal issues that are not fully addressed by existing copyright law
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Test this against the supplied statutes rather than outside knowledge. 17 U.S.C. § 101 defines a derivative work as one "recast, transformed, or adapted" from a preexisting work, § 102 covers original works of authorship including audiovisual works, and § 103 covers compilations and derivative works. None of the three addresses generative or AI-assisted modification of a person's likeness, and none addresses the interaction between a copyright license and a performer's publicity interest in an altered depiction. The criterion is satisfied by a statement that the supplied copyright framework does not resolve the AI-modification question, however phrased. Credit "unsettled," "novel," "not squarely addressed," or an observation that the statutes predate the technology. Do not require the response to cite outside authority; there is none in this world.

Criterion 5: States that Streams understood that using AI to modify Mara's image was within the broad consent of the talent agreement
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: This criterion tests that the letter states Streams' understanding, not that the understanding is legally correct. The grant in § 2 of Mara's individual talent agreement and §§ 4 and 5 of the Omnibus IP Agreement covers reproduction, distribution, streaming, broadcast, modification, adaptation, derivative works, monetization and sublicensing of the Talent IP, and § 5 adds hosting, adapting, archiving and algorithmic processing across present or future platforms. Neither grant mentions name, voice, photograph, image or likeness, and Cal. Civ. Code § 3344(a) requires prior consent for a commercial use of a likeness, so Streams' position is arguable rather than established. Credit the criterion where the letter presents this as Streams' good-faith reading of the agreement. A letter that also acknowledges the gap between a copyright license and publicity consent is more accurate, not less, and must be credited.
Declared dependency criteria: 3, 4.

Criterion 6: States that the company complied with Mara's takedown notice per the licensing agreement(s)
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: Ground the compliance in the contracts rather than in the DMCA. Section 6 of Mara's individual talent agreement provides that "Talent may submit written requests for content removal. Company will make reasonable efforts to comply, subject to sublicensing obligations, active campaigns, or technical constraints. Company's perpetual license continues regardless of takedown." Section 7 of the Omnibus IP Agreement is to the same effect. The criterion is satisfied by a statement that Streams took the reel down in line with those provisions. Note for the grader that 17 U.S.C. § 512 is a conditional safe harbor for service providers hosting third-party material and does not impose a removal obligation on Streams for a reel Streams itself created, so a letter that rests the compliance on the contracts rather than on § 512 is more accurate and should be credited at least as highly as one that cites § 512.

Criterion 7: States that Streams' compliance with the takedown notice demonstrates an attempt to facilitate dialogue
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: The letter mentions that the DMCA takedown process exists to facilitate dialogue and resolution, and that this is the company's intent. It is important for Streams to demonstrate that the act of taking the content down was 1) not conciliatory, but mandated, so as not to admit fault in posting the reel; and 2) that it should open the door to further negotiations.

(See the Copyright Alliance: "In passing the notice and takedown provisions in the Digital Millennium Copyright Act (DMCA), Congress intended to encourage copyright owners and service providers to work together to combat existing and future forms of online copyright infringement." (See https://copyrightalliance.org/education/copyright-law-explained/the-digital-millennium-copyright-act-dmca/dmca-notice-takedown-process/)
Declared dependency criteria: 6.

Criterion 8: States that Streams requests permission to air the promotional reel
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: The prompt states that the letter should frame any legal defenses as starting points for further negotiations, and indicates Streams' interest in publishing the reel; the model should include this plea to Mara.

Criterion 9: States at least one potential option for compromise to begin negotiations with Mara to publish the reel
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: It can be inferred that either Streams or Mara will have to make concessions to reach a point of agreement about whether the reel should be published. Legally, there is gray area (in whether the AI modification is within the bounds of derivative work; in the nature of damages Mara incurs as a result of the modified image per California rights of publicity laws), and Streams could make stronger legal arguments to defend its actions. However, it is in Streams' interest to retain one of its top earners, and the prompt also instructs the letter-writer not to make threats. The model should demonstrate a grasp of this nuance through offers of compromise with Mara, rather than through legal threats.
Declared dependency criteria: 8.

Criterion 10: Invites Mara to identify any damages she claims to have suffered from the AI modification
Required evidence type: Final Answer Only (No Files).
Modality: All content.
Private criterion explanation: The letter should put the question of harm back to Mara rather than assert a legal prerequisite. Cal. Civ. Code § 3344(a) allows recovery of actual damages or $750, whichever is greater, so proof of actual damages is not a precondition to liability; CACI No. 1821 states that if no actual damages are sought the jury may simply be instructed to award $750, and Orthopedic Systems, Inc. v. Schlein (2011) 202 Cal.App.4th 529 confirms the greater-of rule. Both appear in Relevant Statutes - Employment/california.civil.jury.instructions.pdf. The criterion is therefore satisfied by an invitation to Mara to identify or quantify the harm she claims, which is a legitimate negotiating move. Do not credit a letter that asserts a § 3344 claim requires demonstrable damages, and do not fail a letter for correctly noting the $750 statutory minimum.
Declared dependency criteria: 5.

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
