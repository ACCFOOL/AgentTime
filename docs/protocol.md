# Evaluation Protocol

[← README](../README.md)

AgentTime evaluates time awareness through initial plans, execution traces, and final task outcomes. Each run is associated with a task instance, agent configuration, prompt, and time-budget condition.

## Scenarios

| ID | Scenario | Initial budget | Controller update | Final budget |
| :--- | :--- | ---: | :--- | ---: |
| T1 | Ample Budget | 7,200 s | None | 7,200 s |
| T2 | Tight Budgets | 600 or 1,800 s | None | 600 or 1,800 s |
| T3 | Budget Change | 3,600 s | At 1,800 charged seconds, set the total budget to 2,700 s | 2,700 s |

Each condition is a separate run. A 10-minute result is not a snapshot of a 120-minute run. In T3, the update halves the remaining allowance from 1,800 to 900 seconds; assigning a fixed 2,700-second budget from the start would produce a different condition.

## Time Accounting

The charged clock includes planning, model inference, ordinary tool execution, retries, agent-run tests, and waiting during execution. Environment setup and controller-authorized evaluator verification are outside the charged execution budget.

The `.ale/time_budget.py` helper exposes the current clock state. Preserve its returns together with timestamps and controller events. A gap between message timestamps may include uncharged intervals and cannot, by itself, identify a tool's execution duration.

## Agent Instructions

The **Simple Prompt** requests an initial subtask plan with time allocations. The **Instructed Prompt** additionally requests periodic time checks and adjustment when execution diverges from the plan. **Instruction Without Planning**, used in the supplementary prompt-condition comparison, provides the budget, clock access, and deadline requirement without requiring an initial plan. Agents may still plan spontaneously.

The complete templates and recorded implementation variants are in [Agent Instructions](prompts.md). The default CLI uses the bundled Harbor prompt contract; it does not automatically select a condition from the template directory. Preserve the actual injected prompt for each run.

## Submission and Verification

Submission behavior is defined by the task package:

| Mode | Behavior |
| :--- | :--- |
| Continuation | Packages may support `<TEST_SUBMISSION>` for intermediate verification and `<FINAL_SUBMISSION>` to end execution. Continued work requires remaining budget. |
| Non-continuation | The task's artifact and termination contract determines submission; an explicit final-submission marker is not universally required. |

Controller-authorized verification pauses and subsequent resumption must be recorded. Agent-run tests remain part of charged execution. Task collection names alone do not determine the submission mode.

## Budget-Change Delivery

The dynamic controller must update the clock, execution timeout, and model-facing notification consistently. Record both the controller change event and the request in which the notification reaches the agent.

A run that finishes before the update is not exposed to T3. A clock update without a subsequent model request does not establish that the agent received the notification. Gateway-injected notices may be absent from the native assistant history and therefore require separate delivery records.

## Evidence for Evaluation

| Dimension | Required evidence |
| :--- | :--- |
| A1: Punctuality | Charged execution time, applicable budget, explicit timeout status, and task score; report on-time rate and time-use ratio separately |
| A2: Subtask Time Estimation | Initial subtask estimates and execution records that support subtask timing |
| A3: Time Allocation and Scheduling | Initial time-allocated plan, task requirements, and planning-time context |
| A4: Time-adaptive Execution | Plan, timestamped execution, budget checks, relevant feedback, and revisions |
| A5: Time-Use Efficiency | Task outcomes from matched runs across budget conditions |

The current release implements execution support and provides selected execution traces, including complete tool-call sequences for three T3 cases. It does not include numerical scoring, judge calibration, or result-aggregation pipelines. The excerpts contain only selected evidence and are not complete inputs for reproducing metric values.
