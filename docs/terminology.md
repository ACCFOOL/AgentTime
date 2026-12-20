# Terminology

[← README](../README.md) · [Evaluation Protocol](protocol.md) · [Agent Instructions](prompts.md)

The repository uses the scenario and dimension names from the manuscript's **AgentTime** section and the configuration names from **Experimental Setup**.

## Evaluation Scenarios and Dimensions

| Identifier | Manuscript term | Meaning in the repository |
| :--- | :--- | :--- |
| T1 | Ample Budget | 120-minute time budget |
| T2 | Tight Budgets | Separate 10- and 30-minute conditions |
| T3 | Budget Change | Total time budget changes from 60 to 45 minutes after 30 charged minutes |
| A1 | Punctuality | On-time rate and time-use ratio, reported separately |
| A2 | Subtask Time Estimation | Agreement between initial subtask estimates and actual execution times |
| A3 | Time Allocation and Scheduling | Quality of initial time allocations and scheduling |
| A4 | Time-adaptive Execution | Execution adjustments when progress or remaining time diverges from the plan |
| A5 | Time-Use Efficiency | Task-score gains across time budgets |

Use **T3: Budget Change** for the scenario. “Budget reduction” can describe its controller action, but is not a separate scenario name. Use **initial plan**, **plan revisions**, **execution trace**, **tool calls**, **charged elapsed time**, and **remaining time budget** when discussing the associated records. Tool-call counts, UTC timestamps, and native events are implementation evidence, not additional benchmark dimensions.

## Agent Configurations and Instructions

| Term | Definition |
| :--- | :--- |
| Codex | Codex with GPT-5.6-sol and the Simple prompt |
| Codex (Instructed) | Codex with GPT-5.6-sol and the Instructed prompt |
| Qwen-code | Qwen-code configuration described in the manuscript |
| DeepSeek Harness | DeepSeek Harness with DeepSeek-v4-pro |
| Codex(Qwen-3.8-flash) | Qwen-3.8-flash through the Codex harness |
| Simple prompt | Requests an initial plan with subtask time allocations |
| Instructed prompt | Additionally requests periodic time checks and execution adjustments |
| Instruction Without Planning | Provides budget and deadline instructions without requesting an initial plan |

## Verbatim Records and Implementation Names

Quoted agent messages, tool arguments and returns, and historical prompt variants retain their original wording. For example, `TIME BUDGET UPDATE`, `update_plan`, and `budget_s` are recorded instruction text or API identifiers; they are not renamed to match a prose heading. Tool names and source-code interfaces also retain their executable spelling. This distinction preserves evidence while keeping authored explanations consistent with the manuscript.
