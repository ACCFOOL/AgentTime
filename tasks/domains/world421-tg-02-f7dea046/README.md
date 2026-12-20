# Telemarketing and notice compliance

[← All tasks](../../README.md)

`Domains::world421-tg-02-f7dea046` · APEX-Agents-Law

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
SLL received a complaint from a customer regarding our text message campaign (which promotes a reverse mortgage product to existing HELOC customers that are 62 years or older). We built the campaign list from our existing HELOC book and sent it through our bulk SMS platform; we did not collect separate marketing-text consent from that list beforehand.

The customer received two texts from us (SLL):
1) he received the initial text at 4:00pm EST on Monday, so he clicked the link to the application form and applied.
2) he received an Adverse Action Notice via text at 11:00pm EST the following day. We declined him on the basis of the credit report we pulled.

Note that every SLL application package includes the SLL Consent Agreement, a mandatory document the applicant must sign, and that is how we obtain end-user consent for electronic delivery of communications. This customer signed it when he applied on the Monday.

The customer claims he was targeted and denied in violation of US federal laws (he didn't specify which law). He also threatened to file a complaint with the FTC.

Can you please research and determine if either text violated any U.S. federal laws? Address the timing of each message and what the delivery requirements are for an adverse action notice. Please send me a short response right here, no more than six paragraphs. Work from "TCPA.pdf", "E-Sign Act.pdf", the SLL Consent Agreement, "Memo - Establishing a Compliant Telemarketing Text Message Campaign Targeting Seniors.pdf" and "MEMORANDUM - Compliance and Risk Management in Telemarketing.pdf".

---

## Provided Inputs

This task starts with an existing document/application world. Its input is the initial filesystem and application data, not just the task question. The two original archives listed below contain that starting state; they are shared by tasks using the same world. Their file inventories have been verified, but the archives have not been publicly uploaded. They contain original inputs, not agent-produced answers or experimental results.

There are **2 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `filesystem.tar.gz` | Original archive prepared; public upload pending approval | 107831619 |
| `apps_data.tar.gz` | Original archive prepared; public upload pending approval | 14313 |

### Files in the initial world

The complete archive contents are listed below. This is the initial world available through task tools; the task description specifies which documents to use.

#### `filesystem.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `Case Law/23-1226 McLaughlin Chiropractic Associates, Inc. v. McKesson Corp. (06_20_2025).pdf` | 205070 |
| `Case Law/ACA International v. FCC.pdf` | 189409 |
| `Case Law/Aaland v. CRST Home Solutions, LLC,.pdf` | 182187 |
| `Case Law/Agne v. Papa John_s.pdf` | 1139527 |
| `Case Law/Allan v. Penn Higher Ed.pdf` | 229577 |
| `Case Law/An Phan v. Agoda Co. , No. 19-15015 (9th Cir. Mar 17, 2020).pdf` | 176175 |
| `Case Law/BANK OF AMERICA v. LA JOLLA GROUP II (2005) _ FindLaw.pdf` | 1259867 |
| `Case Law/Barr v. American Assn. of Political Consultants, Inc. (07_06_2020).pdf` | 235165 |
| `Case Law/Black v. Financial Freedom Senior Funding Corp. (2001) __ __ California Court of Appeal Decisions __ California Case Law __ California Law __ U.S. Law __ Justia.pdf` | 202002 |
| `Case Law/Bounds v. Superior Court of LA County_KMA Group.pdf` | 208338 |
| `Case Law/CFPB v. Morgan Drexen Inc.pdf` | 79799 |
| `Case Law/Campbell-Ewald v. Gomez _ 577 U.S. 153 (2016) _ Justia U.S. Supreme Court Center.pdf` | 302996 |
| `Case Law/Chair King, Inc. v. GTE Mobilnet of Houston, Inc., 184 S.W.3d 707 (Tex. 2006).pdf` | 914399 |
| `Case Law/Charvat v. NMP.pdf` | 69220 |
| `Case Law/Customer Solutions REO LLC.pdf` | 171448 |
| `Case Law/DAVIS v. CVS PHARMACY INC (2025) _ FindLaw.pdf` | 350355 |
| `Case Law/Dobronski v. NPS, Inc., .pdf` | 352554 |
| `Case Law/Doctors Direct Ins., Inc. v. Bochenek, 38 N.E.3d 116 (Ill. App. 2015)` | 70692 |
| `Case Law/Doctors Direct Ins., Inc. v. Bochenek, 38 N.E.3d 116 (Ill. App. 2015).pdf` | 125892 |
| `Case Law/Duran v. La Boom.pdf` | 280010 |
| `Case Law/FTC v. Day Pacer LLC.pdf` | 274724 |
| `Case Law/FTC v. E.M.A. Nationwide, Inc.PDF` | 306317 |
| `Case Law/Facebook v. Duguid.pdf` | 137830 |
| `Case Law/GORDON v. VIRTUMUNDO INC (2009) _ FindLaw.pdf` | 1468397 |
| `Case Law/Gadelhak v. ATT.pdf` | 224969 |
| `Case Law/Golan v. Veritas.pdf` | 84864 |
| `Case Law/Gragg v. Orange Cab Co., 145 F.Supp.3d 1046 (W.D. Wash. 2015).pdf` | 181987 |
| `Case Law/Gross v. Wells Fargo Bank.pdf` | 161707 |
| `Case Law/HOLTON v. EXP REALTY LLC (2023) _ FindLaw.pdf` | 1199372 |
| `Case Law/Hall v. Smosh Dot Com, Inc.PDF` | 214488 |
| `Case Law/Jackson v. Meadowbrook Fin. Mortage Bankers Corp., 4_22-CV-01659 (M.D. Pa. Mar 10, 2023).pdf` | 322478 |
| `Case Law/Jackson-v-Athena-Bitcoin-Inc.pdf` | 260959 |
| `Case Law/Jones v. Blackstone Medical.pdf` | 204988 |
| `Case Law/Krakauer v. Dish Network.pdf` | 83656 |
| `Case Law/Kristensen v. Credit Payment Services.pdf` | 91690 |
| `Case Law/Lozano v. Twentieth Century Fox Film Corp..pdf` | 62309 |
| `Case Law/Lyshe v. Levy, 854 F.3d 855 (6th Cir. 2017)` | 89930 |
| `Case Law/MIMS v. ARROW FINANCIAL SERVICES, LLC.pdf` | 165370 |
| `Case Law/MacDonald v. Rocket Mortgage.pdf` | 313681 |
| `Case Law/Marks v. Crunch.pdf` | 137853 |
| `Case Law/McLaughlin Chiropractic v. Mckesson (2025) .pdf` | 226462 |
| `Case Law/Mims v. Arrow Financial Services, LLC (01_18_2012).pdf` | 132814 |
| `Case Law/Natl Fedn of the Blind v. FTC.PDF` | 283491 |
| `Case Law/Northrup v. Innovative Health.pdf` | 5928513 |
| `Case Law/Omega World Travel v. Mummagraphics, 469 F.3d 348, 352-356 (4th Cir. 2006).pdf` | 88360 |
| `Case Law/Orcilla v. Big Sur.pdf` | 381532 |
| `Case Law/PENZER v. TRANSPORTATION INSURANCE COMPANY (2010) _ FindLaw.pdf` | 1285552 |
| `Case Law/PET SUPERMARKET INC v. ELDRIDGE (2023) _ FindLaw.pdf` | 1262172 |
| `Case Law/Parchman v. SLM Corp.pdf` | 389633 |
| `Case Law/Reyes v. Lincoln Automotive.pdf` | 242124 |
| `Case Law/Rose v. Bank of America.pdf` | 100209 |
| `Case Law/SATTERFIELD v. SIMON SCHUSTER INC (2009) _ FindLaw.pdf` | 1274836 |
| `Case Law/STATE OF TEXAS,  vs. LEADGEN SALES AND MARKETING LLC and OKIE OLEN MILLER.pdf` | 98678 |
| `Case Law/STATE STENEHJEM v. FREEEATS COM INC (2006) _ FindLaw.pdf` | 1307531 |
| `Case Law/STEBLEY v. LITTON LOAN SERVICING LLP (2011) _ FindLaw.pdf` | 1224068 |
| `Case Law/Sieleman v. Freedom Mortgage.pdf` | 52681 |
| `Case Law/Silbaugh v. Viking Magazine.pdf` | 32264 |
| `Case Law/Soto Leigue v. Everglades College Inc.,.pdf` | 666848 |
| `Case Law/Soundboard Assn v. FTC.PDF` | 326665 |
| `Case Law/State of North Carolina v. Dish Network, LLC.pdf` | 148184 |
| `Case Law/State of Texas v. Rising Eagle Capital Group LLC.pdf` | 383139 |
| `Case Law/United States v. Dish Network.pdf` | 125034 |
| `Case Law/WOOD v. JAMISON (2008) _ FindLaw.pdf` | 1232115 |
| `Case Law/Wilkins v. HSBC.pdf` | 98043 |
| `Case Law/Williams v. National Western Life.pdf` | 378014 |
| `Case Law/Wilson v. Skopos Financial, LLC.pdf` | 171721 |
| `Guidance/(Real) TCPA Guidance from Mortgage Lender.pdf` | 2961063 |
| `Guidance/201211_cfpb_generic_warning_letter_older_Americans.pdf` | 32592 |
| `Guidance/201408_cfpb_consent-order_amerisave.pdf` | 14336634 |
| `Guidance/201603_cfpb_recommendations-and-report-for-financial-institutions-on-preventing-and-responding-to-elder-financial-exploitation.pdf` | 383256 |
| `Guidance/201708_cfpb-treasury-fincen_memo_elder-financial-exploitation.pdf` | 164366 |
| `Guidance/AZ MINI TCPA GEN OVERVIEW.pdf` | 145641 |
| `Guidance/An Overview of The Federal Telephone Consumer Protection Act (TCPA) _ Shipkevich PLLC - JDSupra.pdf` | 695956 |
| `Guidance/Article - Privacy Concerns for Telemarketing.pdf` | 344644 |
| `Guidance/CAN-SPAM Act_ A Compliance Guide for Business _ Federal Trade Commission.pdf` | 522800 |
| `Guidance/CFPB -Advisory for financial institutions on preventing elder financial exploitation.pdf` | 1136507 |
| `Guidance/CFPB Sues Comerica Bank for Systematically Failing Disabled and Older Americans.pdf` | 268272 |
| `Guidance/CFPB Warns Companies Against Misleading Consumers with False Mortgage Advertisements.pdf` | 251229 |
| `Guidance/CFPB_ Don’t be misled by reverse mortgage advertising.pdf` | 356317 |
| `Guidance/CT MINI TCPA GEN OVERVIEW.pdf` | 175553 |
| `Guidance/Capital One to Pay Largest TCPA Settlement on Record.pdf` | 13319 |
| `Guidance/Complying with the Telemarketing Sales Rule _ Federal Trade Commission.pdf` | 1578743 |
| `Guidance/Consumer-Law-Guide.pdf` | 3582662 |
| `Guidance/Developments in Adv. and Con. Protection.pdf` | 71806 |
| `Guidance/District courts no longer bound by FCC Telephone Consumer Protection Act.pdf` | 2565519 |
| `Guidance/Encompass Guide to Sending eConsent Requests.pdf` | 556356 |
| `Guidance/FTC Protecting Older Consumers ReportFY22.pdf` | 2816593 |
| `Guidance/FTC_Are you in the telemarketing business_ Here’s what to know about Citizens Disability.pdf` | 571050 |
| `Guidance/FTSA General Overview.pdf` | 158328 |
| `Guidance/Federal Reserve Consumer Compliance Handbook.pdf` | 4188173 |
| `Guidance/FinCEN Advisory Elder Financial Exploitation FINAL 508.pdf` | 824692 |
| `Guidance/GA Mini TCPA GEN OVERVIEW.pdf` | 160056 |
| `Guidance/Injured by a Text - Art 3 Standing for TCPA texting claims.pdf` | 370909 |
| `Guidance/MD Mini TCPA Gen Overview.pdf` | 165477 |
| `Guidance/NY MINI TCPA GEN OVERVIEW.pdf` | 145626 |
| `Guidance/National Reverse Mortgage Lenders Association Ethical Advertising-FINAL VERSION 2-28-08.pdf` | 41114 |
| `Guidance/New FTC Telemarketing Sales Rule Amendments _ Crowell & Moring LLP.pdf` | 67038 |
| `Guidance/Nooks - Privacy and Marketing Compliance.pdf` | 5138174 |
| `Guidance/OK Telemarketer Registration .pdf` | 86999 |
| `Guidance/Oklahoma Mini-TCPA.pdf` | 936607 |
| `Guidance/Scams Against the Elderly & Consumer Fraud Laws _ Consumer Protection Law Center _ Justia.pdf` | 293208 |
| `Guidance/Tele Compliance State-By-State.pdf` | 6622140 |
| `Guidance/Telemarketing Fraud_ How to Protect Elders.pdf` | 286001 |
| `Guidance/Telemarketing Pros and Cons by Hasan Mohammed.pdf` | 759457 |
| `Guidance/Telemarketing Technology Regulation by Hurwitz.pdf` | 1366823 |
| `Guidance/Telemarketing Violations of Consumer Protection Laws _ Consumer Protection Law Center _ Justia.pdf` | 265489 |
| `Guidance/Telephone Consumer Protection Act Exam Procedures.pdf` | 381834 |
| `Guidance/Text Messages and the TCPA.pdf` | 2000771 |
| `Guidance/WA TCPA GENERAL OVERVIEW.pdf` | 261181 |
| `Guidance/Why Your Business Should Use SMS Marketing - business.com.pdf` | 1448310 |
| `Guidance/Wisconsin MINI TCPA.pdf` | 692790 |
| `Guidance/cfpb_interagency-statement-on-elder-financial-exploitation_2024-12.pdf` | 248090 |
| `Guidance/cfpb_nationwide-equities-corporation_consent-order_2021-04.pdf` | 1035409 |
| `Guidance/cfpb_privacy laws and elder-abuse-guidance_2013-09.pdf` | 47090 |
| `Guidance/cfpb_suspected-elder-financial-exploitation-financial-institutions_report.pdf` | 394801 |
| `Guidance/cfpb_suspicious-activity-reports-elder-financial-exploitation_report.pdf` | 810018 |
| `Legal Memos/CAN-SPAM Act Compliance for SMS Marketing Memo.docx` | 23873 |
| `Legal Memos/Federal and State Telemarketing Laws Memo.pdf` | 87756 |
| `Legal Memos/Kansas MEMO.pdf` | 250152 |
| `Legal Memos/MEMORANDUM - Compliance and Risk Management in Telemarketing.pdf` | 223380 |
| `Legal Memos/MEMORANDUM - Texts as Calls under TCPA.pdf` | 162686 |
| `Legal Memos/Memo - Compliance in Text Markteting.pdf` | 180851 |
| `Legal Memos/Memo -Establishing a Compliant Telemarketing Text Message Campaign Targeting Seniors.pdf` | 3993224 |
| `Legal Memos/SLL 50-State Survey of Telemarketing Laws.docx` | 24245 |
| `Legal Memos/SLL CFPB Oversight of Senior-Focused Mortgage Marketing Memo.docx` | 24405 |
| `Legal Memos/SLL Class Action Liability Risk Assessment.docx` | 25044 |
| `Legal Memos/SLL Complaint Response and Regulatory Investigation Protocols Memo.docx` | 24545 |
| `Legal Memos/SLL Elder Financial Protection Laws Impact Analysis.docx` | 22034 |
| `Legal Memos/SLL Federal Telemarketing Regulatory Memo.docx` | 26312 |
| `Legal Memos/SLL Insurance Coverage Gap Analysis Legal Memo.docx` | 23942 |
| `Legal Memos/SLL Priority State Analysis Memo.docx` | 26523 |
| `Legal Memos/SLL Privacy & Data Security Requirements Memo.docx` | 26663 |
| `Legal Memos/SLL Record Retention and Call Recording Obligations for Telemarketing Program.docx` | 23783 |
| `Legal Memos/SLL Script Approval and Disclosure Requirements for Text-Based Telemarketing.docx` | 23330 |
| `Legal Memos/SLL TSR Application to Mortgage Telemarketing Programs.docx` | 23034 |
| `Legal Memos/SLL Telemarketing Privacy Memo to CEO.docx` | 31538 |
| `Legal Memos/SLL Telemarketing Regulatory Framework Memo.docx` | 23237 |
| `Legal Memos/SLL Training and Monitoring Program Requirements for Telemarketing Operations Memo.docx` | 18131 |
| `Legal Memos/SLL Vendor Management Vicarious Liability Memo.docx` | 25693 |
| `Legal Memos/Sample Memo SLL (AI Lexis Protege).pdf` | 158638 |
| `Legal Memos/State Law Memo.pdf` | 7549 |
| `Legal Memos/State Telemarketing Memo with Case Law.docx` | 28583 |
| `Miscellaneous Sample Forms-Documents/FCC Complaint Form Unwanted Texts.pdf` | 221680 |
| `Miscellaneous Sample Forms-Documents/Sample Consent Disclosure to comply with TCPA.pdf` | 101224 |
| `Miscellaneous Sample Forms-Documents/Sample Do-Not-Call List.pdf` | 125561 |
| `Miscellaneous Sample Forms-Documents/Sample Mortgage Lender Web-Disclosure for Borrower.pdf` | 84502 |
| `Miscellaneous Sample Forms-Documents/TELEMARKETING SERVICES AGREEMENT.docx` | 18307 |
| `Miscellaneous Sample Forms-Documents/TELEMARKETING SERVICES AGREEMENT.pdf` | 4095129 |
| `Role_Milestone Tracking spreadsheet.xlsx` | 8897 |
| `Rules & Regulations/15 U.S. Code § 7707 - Effect on other laws _ U.S. Code _ US Law _ LII _ Legal Information Institute.pdf` | 97948 |
| `Rules & Regulations/15 U.S.C 45.PDF` | 26449 |
| `Rules & Regulations/15 USC 6102.PDF` | 13426 |
| `Rules & Regulations/16 Tex. Admin. Code § 26.37 - Texas No-Call List _ State Regulations _ US Law _ LII _ Legal Information Institute.pdf` | 157319 |
| `Rules & Regulations/47 USCS  227.PDF` | 67279 |
| `Rules & Regulations/ARIZONA Telemarketing Law 2.pdf` | 20276 |
| `Rules & Regulations/ARIZONA Telemarketing Law.pdf` | 81103 |
| `Rules & Regulations/CA Consumer Privacy Law.pdf` | 711623 |
| `Rules & Regulations/CA Financial Code.pdf` | 258485 |
| `Rules & Regulations/CAN-SPAM Act.pdf` | 185399 |
| `Rules & Regulations/California Code, CIV 1608_.pdf` | 218445 |
| `Rules & Regulations/California Code, CIV 1668_.pdf` | 215494 |
| `Rules & Regulations/California Code, CIV 1670.5_.pdf` | 217653 |
| `Rules & Regulations/California Code, CIV 2923.5_.docx` | 30299 |
| `Rules & Regulations/California Code, CIV 2923.5_.pdf` | 246386 |
| `Rules & Regulations/California Code, CIV 2924_.pdf` | 246345 |
| `Rules & Regulations/California Code, CIV 2924_chapter 2.pdf` | 246345 |
| `Rules & Regulations/California Code, CIV 2945.4_.pdf` | 234479 |
| `Rules & Regulations/California Code, Civil Code - CIV § 1667 _ FindLaw.pdf` | 1130970 |
| `Rules & Regulations/California Code, Financial Code - FIN § 4970 _ FindLaw.pdf` | 1170527 |
| `Rules & Regulations/California Code, Financial Code - FIN § 4973 _ FindLaw.pdf` | 1178603 |
| `Rules & Regulations/California Consumer Privacy Act.pdf` | 711923 |
| `Rules & Regulations/Conneticut Telemarketing Law.pdf` | 2497027 |
| `Rules & Regulations/DoNotCallAct.pdf` | 139636 |
| `Rules & Regulations/DoNotCallActExtension.pdf` | 142617 |
| `Rules & Regulations/E-Sign Act.pdf` | 50747 |
| `Rules & Regulations/FCC 2016 TCPA Advisory on Robotexts.pdf` | 114436 |
| `Rules & Regulations/FCC Implementing Rules 47 cfr 64.1200.pdf` | 199865 |
| `Rules & Regulations/FCC Targeting and Eliminating Unlawful Text Messages 47 cfr parts 0 and 64.pdf` | 323548 |
| `Rules & Regulations/FCC-07-232A1.pdf` | 128218 |
| `Rules & Regulations/FCC-12-21A1.pdf` | 288789 |
| `Rules & Regulations/FL Statutes & Constitution _View Statutes _ Online Sunshine.pdf` | 184669 |
| `Rules & Regulations/Florida Telemarketing Laws.pdf` | 1391979 |
| `Rules & Regulations/GA - Do Not Call Law.pdf` | 1171620 |
| `Rules & Regulations/Indiana Telemarketing Law.pdf` | 169735 |
| `Rules & Regulations/MD Stop the Spam Calls.pdf` | 222907 |
| `Rules & Regulations/Michigan Home Solicitation Sales Act.pdf` | 86128 |
| `Rules & Regulations/Michigan Unfair or Deceptive act or practice .pdf` | 42481 |
| `Rules & Regulations/NJ No. 617 law prohibits unsolicited text messages for advertising purposes..pdf` | 120882 |
| `Rules & Regulations/New Jersey Telemarketing Law.pdf` | 30489 |
| `Rules & Regulations/New York Consolidated Laws, General Business Law - GBS § 399-z _ FindLaw.pdf` | 1223716 |
| `Rules & Regulations/New York’s Telemarketing and Consumer Fraud and Abuse Prevention Act.pdf` | 481980 |
| `Rules & Regulations/No Call Law _ Georgia Attorney General_s Consumer Protection Division.pdf` | 122318 |
| `Rules & Regulations/OK Telemarketer Restriction Act.pdf` | 27125 |
| `Rules & Regulations/Oklahoma Telemarketing Law.pdf` | 84021 |
| `Rules & Regulations/PART 1014—MORTGAGE ACTS AND PRACTICES—ADVERTISING (REGULATION N) .pdf` | 118247 |
| `Rules & Regulations/Regulation Z (Truth in Lending Act) CFR-2025-title12-vol9-sec1026-24.pdf` | 166227 |
| `Rules & Regulations/SC Telephone Privacy Protection Act.pdf` | 183879 |
| `Rules & Regulations/Senior Citizens Against Marketing Scams Act.pdf` | 154952 |
| `Rules & Regulations/TCPA General.pdf` | 59047 |
| `Rules & Regulations/TCPA.pdf` | 59047 |
| `Rules & Regulations/Telemarketing Sales Rule.pdf` | 187068 |
| `Rules & Regulations/Texas Business and Commerce Code - BUS & COM § 17.46 _ FindLaw.pdf` | 1220247 |
| `Rules & Regulations/VIII. Privacy - TCPA.pdf` | 382645 |
| `Rules & Regulations/Virginia Telemarketing Law.pdf` | 52235 |
| `Rules & Regulations/WA COMMERCIAL TELEPHONE SOLICITATION LAW.pdf` | 192074 |
| `Rules & Regulations/WY 35-20-103. Reports of abuse, neglect, exploitation, intimidation or abandonment of vulnerable adult.PDF` | 10304 |
| `Rules & Regulations/Washington Telemarketing Law.pdf` | 380769 |
| `Rules & Regulations/Wisconsin MINI TCPA.pdf` | 692790 |
| `SLL Policies & Procedures/SLL Customer Do Not Call List.pdf` | 28870 |
| `SLL Policies & Procedures/SLL Telemarketing Policies Manual.docx` | 22443 |
| `SLL Policies & Procedures/Telemarketing Scripts for Senior Lending.docx` | 23041 |

#### `apps_data.tar.gz`

| Path inside original archive | Size (bytes) |
| :--- | ---: |
| `calendar/Calendar/world421.law@c-mercor.com.ics` | 189 |
| `chat/Google Chat/Groups/DM 2I7I-iAAAAE/messages.json` | 939 |
| `chat/Google Chat/Groups/DM hQmmeiAAAAE/messages.json` | 381 |
| `chat/Google Chat/Users/User 117058517282481688175/user_info.json` | 323 |
| `mail/Mail/All mail Including Spam and Trash.mbox` | 46995 |

## Execution Environment

Linux Docker container + document/application world. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
