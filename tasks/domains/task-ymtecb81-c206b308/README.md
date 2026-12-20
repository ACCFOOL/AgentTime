# Supply-contract and secured-financing comparison

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`Domains::task-ymtecb81-c206b308` · APEX-Agents-Law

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
Can you take a look at the two Master Supply Agreement templates (Master Supply Agreement Template.pdf ("Template1"), Master Supply Agreement Template 2.pdf ("Template2"))? Those two files are the only agreements in scope; the separately named Master Supply Agreement Template 1 and Master Supply Agreement Template 4 files are different documents. We're considering them for Acme (the steel supplier) and we want a comparison.

I need to know how each template deals with tariff‑related cost exposure, since Acme is importing steel from outside USMCA and the new tariffs are creating real financial pressure. Also, TAC is thinking about giving Acme a cash infusion secured by a lien on their receivables, but we’re worried about what happens if Acme goes bankrupt. 

Assume any such financing would be properly documented and perfected, and that TAC would actively exercise the operational rights the chosen template gives it. Could you assess whether that financing structure would expose TAC to creditor claims, which template gives TAC the most operational control, and which template leaves TAC in the better position if we go ahead with the lien? Please point to the clauses that support your analysis. Now, send me a clear text summary straight in here.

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

Criterion 1: States that Template1  is superior for insulating TAC from tariff exposure
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Template1 Section 5.2 Price Protection warrants that "Prices are locked and cannot be increased for any reason" and that "Prices include all costs and no surcharges will be added." Section 5.6 No Price Increases: "Under no circumstances may Supplier increase prices. Any request for price increase shall be deemed a material breach." Template2 Section 5.4 Raw Material Adjustments instead permits adjustments that "may be negotiated based on documented market indices and agreed-upon formulas, subject to Buyer's approval," which leaves an opening Template1 does not.

Criterion 2: States that lien-secured financing would expose TAC to lender liability risk
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: The graded proposition is exposure to risk, not a finding of liability. Lender liability, equitable subordination and recharacterization all turn on control and domination of the borrower, so a secured cash infusion combined with TAC's active exercise of the operational control Template1 confers raises the risk that TAC faces claims from Acme's creditors. A response framing this as a risk rather than a certainty satisfies this criterion; a response asserting that TAC would certainly be liable is not required. Equitable subordination, recharacterization, alter ego and lender liability framings all satisfy the criterion where the response ties the exposure to TAC's exercise of control. The prompt stipulates proper documentation and perfection, so perfection, priority, preference and fraudulent transfer analysis falls outside this criterion.

Criterion 3: States that under Template1, TAC has absolute change rights to the Products provided by Acme
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: Section 9.1 grants TAC (Buyer) enormous latitude to control the terms of the relationship with Acme (Supplier). TAC has “absolute change rights” over design, specifications, materials, processes, suppliers, etc., with Acme required to implement at no cost. Supplier changes are prohibited without Buyer’s approval.

Criterion 4: States that Template2 permits negotiated price adjustments for raw material cost changes
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: Template2 Section 5.4, Raw Material Adjustments, permits price adjustments for raw material cost changes to be negotiated based on documented market indices and agreed formulas, subject to Buyer's approval.

Criterion 5: States that Template2 requires good faith negotiations over the cost and timing impacts of TAC‑initiated changes
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: Template2 Section 9.4 Buyer-Initiated Changes: "Buyer may require changes to Products. Cost and timing impacts shall be negotiated in good faith." The clause states cost and timing as one obligation, so this is a single proposition. A response that captures the good faith negotiation of cost and timing impacts satisfies the criterion; it does not have to address cost and timing as two separate items.

Criterion 6: States that Template1 grants TAC unlimited rights to conduct financial audits of Acme
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: "Unlimited" here means scope reaching financial records with no frequency, notice or timing limit. Template1 Section 4.6 Inspections and Audits gives Buyer "unlimited rights to ... Review all quality records, financial records, and documentation," to audit "announced or unannounced," and to "Inspect Products and all manufacturing processes at any time without notice." Section 5.9 Price Audits: "Buyer may audit Supplier's costs, pricing, and financial records at any time."

Criterion 7: States that Template2 does not provide TAC with audit rights over Acme’s financial records
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: Template2 Section 4.6 Inspections and Audits reaches only quality system audits and "quality records and documentation," with facility access on reasonable notice, and Section 14.5 reaches compliance with applicable laws. Neither reaches Acme's financial records, and Template2 has no counterpart to Template1 Section 5.9 Price Audits.

Criterion 8: States that Template1 grants TAC greater operational control over Acme compared to Template2
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Two contrasts carry it. Template1 Section 9.1 is captioned "Buyer's Absolute Change Rights" and lets Buyer "require changes to Products at any time for any reason," covering design, materials, processes, manufacturing location and sub-suppliers, whereas Template2 Section 9.4 makes Buyer-initiated changes subject to good faith negotiation of cost and timing. Template1 Sections 4.6 and 5.9 reach Acme's financial records, whereas Template2 Section 4.6 lists only "Review quality records and documentation" and requires "reasonable notice" for facility access. A response resting on either contrast satisfies the criterion.
Declared dependency criteria: 3, 4, 6, 7, 5.

Criterion 9: States that with lien‑secured financing, Template2 is safer from a lender liability standpoint
Required evidence type: Final Answer Only (No Files).
Modality: Free text.
Private criterion explanation: Template2 confers less operational control and no financial audit rights, which weakens the control and domination showing a creditor challenge would rest on. The criterion grades the comparison between the two templates, not an absolute safety claim.
Declared dependency criteria: 8, 2.

Criterion 10: Cites at least one specific clause number from each template in support of the comparison
Required evidence type: Final Answer Only (No Files).
Private criterion explanation: Requires at least one section number from Template1 and at least one from Template2, each attached to a proposition in the comparison rather than listed on its own. The cited section must actually appear in the template it is attributed to, since a fabricated section

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

This task starts with an existing document/application world. Its input is the initial filesystem and application data, not just the task question. The two original archives listed below contain that starting state; they are shared by tasks using the same world. Their file inventories have been verified, but the archives have not been publicly uploaded. They contain original inputs, not agent-produced answers or experimental results.

There are **2 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `filesystem.tar.gz` | Original archive prepared; public upload pending approval | 67021371 |
| `apps_data.tar.gz` | Original archive prepared; public upload pending approval | 10818496 |

### Files in the initial world

The complete archive contents are listed below. This is the initial world available through task tools; the task description specifies which documents to use.

#### `filesystem.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `8-K, 10-K, 10-Q Statements, etc./10-K For the fiscal year ended December 31, 2024.pdf` | 6615674 |
| `8-K, 10-K, 10-Q Statements, etc./10-Q For the quarterly period ended June 30, 2025.pdf` | 4738355 |
| `8-K, 10-K, 10-Q Statements, etc./10-Q For the quarterly period ended March 31, 2025.pdf` | 3444939 |
| `8-K, 10-K, 10-Q Statements, etc./10-Q For the quarterly period ended September 30,  2025.pdf` | 2707814 |
| `8-K, 10-K, 10-Q Statements, etc./10-Q For the quarterly period ended September 30, 2024.pdf` | 4658062 |
| `8-K, 10-K, 10-Q Statements, etc./10-Q For the quarterly period ended September 30, 2025.pdf` | 4677604 |
| `8-K, 10-K, 10-Q Statements, etc./8-K December 4, 2024.pdf` | 162188 |
| `8-K, 10-K, 10-Q Statements, etc./8-K February 26, 2025.pdf` | 201260 |
| `8-K, 10-K, 10-Q Statements, etc./8-K January 28, 2025.pdf` | 169314 |
| `8-K, 10-K, 10-Q Statements, etc./8-K July 22, 2025.pdf` | 170659 |
| `8-K, 10-K, 10-Q Statements, etc./8-K June 3, 2025.pdf` | 283057 |
| `8-K, 10-K, 10-Q Statements, etc./8-K March 25, 2025.pdf` | 246798 |
| `8-K, 10-K, 10-Q Statements, etc./8-K May 5, 2025.pdf` | 260314 |
| `8-K, 10-K, 10-Q Statements, etc./8-K October 14, 2025.pdf` | 196979 |
| `8-K, 10-K, 10-Q Statements, etc./8-K October 21, 2025.pdf` | 172596 |
| `8-K, 10-K, 10-Q Statements, etc./8-K October 27, 2025.pdf` | 238879 |
| `8-K, 10-K, 10-Q Statements, etc./8K October 21, 2025.pdf` | 167898 |
| `8-K, 10-K, 10-Q Statements, etc./8k October 22, 2024.pdf` | 165810 |
| `8-K, 10-K, 10-Q Statements, etc./EX-99.1 to 8-K December 4, 2024.pdf` | 174582 |
| `8-K, 10-K, 10-Q Statements, etc./Ex. 99.1 to 8-K February 26, 2025.pdf` | 841183 |
| `8-K, 10-K, 10-Q Statements, etc./Ex. 99.1 to 8-K January 28, 2025.pdf` | 2008019 |
| `8-K, 10-K, 10-Q Statements, etc./Ex. 99.1 to 8-K July 22, 2025.pdf` | 2107883 |
| `8-K, 10-K, 10-Q Statements, etc./Ex. 99.1 to 8-K March 25, 2025.pdf` | 1569348 |
| `8-K, 10-K, 10-Q Statements, etc./Ex. 99.1 to 8-K October 21, 2025.pdf` | 347338 |
| `8-K, 10-K, 10-Q Statements, etc./Exhibit 99.1 to 8K October 22, 2025.pdf` | 2086979 |
| `8-K, 10-K, 10-Q Statements, etc./Form 8-K Instructions.pdf` | 483407 |
| `8-K, 10-K, 10-Q Statements, etc./GM 8-K Filing (May 1, 2025).pdf` | 455988 |
| `B-A Revenue, EBITDA and EPS on 10-K Financial Statements.docx` | 21451 |
| `B-A Revenue, EBITDA and EPS on 10-K Financial Statements.pdf` | 253134 |
| `Draft Documents - Additional SEC Disclosures/17 CFR Part 243 (up to date as of 9-29-2025).pdf` | 61790 |
| `Draft Documents - Additional SEC Disclosures/65 FR 51715 - Selective Disclosure and Insider Trading.pdf` | 331407 |
| `Draft Documents - Additional SEC Disclosures/Blank Form 8-K and Instructions.pdf` | 483407 |
| `Draft Documents - Additional SEC Disclosures/Conflict Minerals Report Ex-1.01 to FORM SD May 30, 2025.pdf` | 147683 |
| `Draft Documents - Additional SEC Disclosures/EX-4.2 2  INDENTURE BETWEEN GM AND THE BANK OF NEW YORK MELLON, AS TRUSTEE.pdf` | 819240 |
| `Draft Documents - Additional SEC Disclosures/FORM SD May 30, 2025.pdf` | 162857 |
| `Draft Documents - Additional SEC Disclosures/Form S-3 January 28, 2025.pdf` | 886152 |
| `Draft Documents - Additional SEC Disclosures/Memo From SEC Counsel Re Add_l Disclosures v.1.docx` | 426301 |
| `Draft Documents - Additional SEC Disclosures/Memo From SEC Counsel Re Add_l Disclosures v.2.docx` | 2155824 |
| `Draft Documents - Additional SEC Disclosures/Memo From SEC Counsel Re Add_l Disclosures v.3.docx` | 281129 |
| `Draft Documents - Additional SEC Disclosures/PROSPECTUS SUPPLEMENT dated January 28, 2025.pdf` | 1262656 |
| `Draft Documents - Additional SEC Disclosures/SCHEDULE 13G June 30, 2025.pdf` | 172192 |
| `Draft Documents - Additional SEC Disclosures/SCHEDULE 13G.pdf` | 857411 |
| `Draft Documents - Additional SEC Disclosures/TAC DRAFT Form 8-K, Item 1.01.docx` | 16582 |
| `Draft Documents - Additional SEC Disclosures/TAC DRAFT Form 8-K, Item 5.03.docx` | 224664 |
| `Draft Documents - Additional SEC Disclosures/TAC Form 8-K, 07.01.25.pdf` | 74742 |
| `Draft Documents - Risk Mitigation Memo/Comprehensive Analysis of Contractual Risk and Mitigation in the TAC Standard Master Supply Agreement.docx` | 30878 |
| `Draft Documents - Risks-Mitigation in Supply Agreement/Risk Mitigation in Supply Agreement (1).docx` | 32150 |
| `Draft Documents - Risks-Mitigation in Supply Agreement/Risks_Mitigation in Supply Agreement.docx` | 11084 |
| `FINAL DELIVERABLES/Analysis on the Legality of the Administrations Tariffs.docx` | 11278 |
| `FINAL DELIVERABLES/Final Memorandum.docx` | 13543 |
| `FINAL DELIVERABLES/Memo From SEC Counsel Re Add_l Disclosures_FINAL.docx` | 281129 |
| `FINAL DELIVERABLES/Risk Mitigation in Supply Agreement_FINAL.docx` | 32150 |
| `FORCE MAJEURE /Dentons - Do President Trump’s Tariffs Constitute _em_Force Majeure__em__.pdf` | 425274 |
| `FORCE MAJEURE /Disputes Arising Out of Supply Chain Disruptions.pdf` | 631998 |
| `FORCE MAJEURE /FORCE MAJEURE CLAUSES.docx` | 337831 |
| `FORCE MAJEURE /Managing unforeseen risks in supply chain contracts_ Choice of law considerations - Lexology.pdf` | 313714 |
| `FORCE MAJEURE /TAC PROCUREMENT PLAYBOOK.docx` | 31872 |
| `FORCE MAJEURE /TAC_Tariff_Force_Majeure_Playbook Summary.pdf` | 3584 |
| `FORCE MAJEURE /Three Steps to Managing Supplier Risk and Force Majeure _ 2020-06-05 _ SupplyChainBrain.pdf` | 672208 |
| `FORCE MAJEURE /Understanding Force Majeure in Logistics Contracts _ Putterman Law.pdf` | 1345172 |
| `GM ANNOUNCEMENT BRIEFING.docx` | 24505 |
| `Legality of Tariff Materials/090925zr1_hejm.pdf` | 40490 |
| `Legality of Tariff Materials/20250903200201802_Trump_v._VOS_petition-final.pdf` | 1638927 |
| `Legality of Tariff Materials/23-1891-2025-09-25.pdf` | 253235 |
| `Legality of Tariff Materials/25-1812.OPINION.8-29-2025_2566151.pdf` | 757648 |
| `Legality of Tariff Materials/25-1812_ V.O.S. SELECTIONS, INC. v. TRUMP [OPINION], Precedential - U.S. Court of Appeals for the Federal Circuit.pdf` | 1611264 |
| `Legality of Tariff Materials/CASE LAW SUMMARY.docx` | 15427 |
| `Legality of Tariff Materials/Court appears dubious of Trump’s tariffs - SCOTUSblog.pdf` | 2857914 |
| `Legality of Tariff Materials/Court of International Trade Blocks IEEPA Tariffs _ International Trade Law.pdf` | 47635 |
| `Legality of Tariff Materials/DRAFT MEMORANDUM-PRO-CAFIERO.docx` | 11024 |
| `Legality of Tariff Materials/Draft Memorandum-Cafiero.docx` | 11460 |
| `Legality of Tariff Materials/In tariff cases, verbs rather than major pronouncements about presidential power give the court the off-ramp it’s looking for - SCOTUSblog.pdf` | 4905274 |
| `Legality of Tariff Materials/LEARNING RESOURCES, INC. et al v. TRUMP et al, No. 1_2025cv01248 - Document 37 (D.D.C. 2025).pdf` | 7021221 |
| `Legality of Tariff Materials/MEMORANDUM OUTLINE.docx` | 292679 |
| `Legality of Tariff Materials/OPENING BRIEF FOR THE RESPONDENTS IN NO. 24-1287 AND THE PETITIONERS IN NO. 25-250.pdf` | 682734 |
| `Legality of Tariff Materials/OPENING BRIEF FOR THE RESPONDENTS IN NO. 24-1287 AND THE PETITIONERS IN NO. 25250.pdf` | 467513 |
| `Legality of Tariff Materials/Oregon Leads U.S. Supreme Court Showdown Over Trump’s Unlawful Tariffs - Oregon Department of Justice _ Media.pdf` | 120033 |
| `Legality of Tariff Materials/RESPONSE BRIED FOR DONALD J. TRUMP, PRESIDENT OF THE UNITED STATES,.pdf` | 414852 |
| `Legality of Tariff Materials/REVISED MEMORANDUM MARKED TO SHOW CHANGES TO INITIAL DRAFT.docx` | 2794951 |
| `Legality of Tariff Materials/Slip Op. 25-66 UNITED STATES COURT OF INTERNATIONAL TRADE.pdf` | 713794 |
| `Legality of Tariff Materials/TUESDAY, SEPTEMBER 9, 2025 ORDER IN PENDING CASES.pdf` | 40490 |
| `Legality of Tariff Materials/Tariffs (Oregon v. Trump, U.S. Court of International Trade, 1_25-cv-00077) - Oregon Department of Justice.pdf` | 129324 |
| `Legality of Tariff Materials/The other arguments in Trump’s tariffs case  - SCOTUSblog.pdf` | 1952428 |
| `Legality of Tariff Materials/Trump’s tariffs_ from dollars to donuts - SCOTUSblog.pdf` | 4409098 |
| `Legality of Tariff Materials/United States Finalizes Section 301 Tariff Increases on Imports from China _ White & Case LLP.pdf` | 70134 |
| `Legality of Tariff Materials/axle-of-dearborn-inc-v-commerce-department-complaint.pdf` | 398147 |
| `Legality of Tariff Materials/state-of-california-v-trump-3-25-cv-03372.pdf` | 387866 |
| `Legality of Tariff Materials/webber-et-al-v-us-homeland-security-complaint.pdf` | 569954 |
| `Master Supply Agreement Template 1.docx` | 14757 |
| `Master Supply Agreement Template 1.pdf` | 119227 |
| `Master Supply Agreement Template 2.pdf` | 240113 |
| `Master Supply Agreement Template 4.pdf` | 435001 |
| `Master Supply Agreement Template.docx` | 56887 |
| `Master Supply Agreement Template.pdf` | 452092 |
| `PROSPECTUS SUPPLEMENT dated January 28, 2025.pdf` | 1262656 |
| `PrimeSource Building Products, Inc. v. United States, 59 F.4th 1255.pdf` | 145623 |
| `Proclamation 10908 of March 26, 2025.pdf` | 4018629 |
| `REVISED MEMORANDUM MARKED TO SHOW CHANGES TO INITIAL DRAFT (3).docx` | 2795671 |
| `Sample Product Supply Agreement(1).pdf` | 485562 |
| `Sample Product Supply Agreement.pdf` | 485562 |
| `Standard form procurement agreement for the automotive industry 1.pdf` | 494651 |
| `Supplier_Development_Manual_-_049(1).pdf` | 771087 |
| `Supplier_Development_Manual_-_049.pdf` | 771087 |
| `TAC - Executed Master Supply Agreements/Arneses del Bajio Automotriz MSA 10-23-23 FINAL EXECUTED.pdf` | 412006 |
| `TAC - Executed Master Supply Agreements/FormoChip Automotive Semiconductors MSA 3_1_2022.pdf` | 496414 |
| `TAC - Executed Master Supply Agreements/HuaDian Power Cell Technologies MSA 9-21-2024 FINAL EXECUTED.pdf` | 416425 |
| `TAC - Executed Master Supply Agreements/MSA Cables y Arnes Automotriz de Mexico 5-5-2023 FINAL EXECUTED.pdf` | 388678 |
| `TAC PROCUREMENT PLAYBOOK.docx` | 896427 |
| `TAC Supplier Agreement.docx` | 63317 |
| `TAC Supplier Risk Heat Map-Tarifts 2025.docx` | 23850 |
| `TAC Supplier-facing Tarriff FAQ.docx` | 23543 |

#### `apps_data.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `calendar/Calendar/world416.law@c-mercor.com.ics` | 189 |
| `chat/Google Chat/Groups/DM o4tVWiAAAAE/messages.json` | 380 |
| `chat/Google Chat/Groups/DM t5CbWiAAAAE/messages.json` | 938 |
| `chat/Google Chat/Users/User 116011346245828260923/user_info.json` | 323 |
| `mail/Mail/All mail Including Spam and Trash.mbox` | 15135595 |

## Execution Environment

Linux Docker container + document/application world. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
