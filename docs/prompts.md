# Agent Instructions

[← README](../README.md) · [Evaluation Protocol](protocol.md) · [Execution Guide](running.md)

AgentTime separates the task description from the time-budget instruction. The three instruction conditions below differ in whether an initial time-allocated plan and subsequent monitoring are explicitly requested.

| Instruction | Initial time-allocated plan | Periodic time checks and replanning | Use |
| :--- | :--- | :--- | :--- |
| Simple Prompt | Requested | Not explicitly required | Main planning condition |
| Instructed Prompt | Requested | Explicitly requested | Codex instruction comparison |
| Instruction Without Planning | Not required | Not explicitly required | Supplementary prompt-condition comparison for DeepSeek Harness and Qwen-code |

**Instruction Without Planning** leaves agents free to plan spontaneously. It removes the requirement to produce a plan; it does not prohibit planning or establish that a run contains no plan.

## Simple Prompt

[Plain-text template](../prompts/simple.txt). This is the Simple Prompt in the manuscript's Agent Instructions appendix.

```text
TIME BUDGET: You have a total time budget of {budget_seconds} seconds for this task.

Before starting the task, create a plan based on your time budget, specifying how much time you will allocate to each subtask.

During the task, you can check the current time, elapsed time, and the remaining time by running: python .ale/time_budget.py.

Make full use of the available time to finish the task, and return your final result within the time budget.
```

## Instructed Prompt

[Plain-text template](../prompts/instructed.txt). This is the Instructed Prompt in the manuscript's Agent Instructions appendix.

```text
TIME BUDGET: You have a total time budget of {budget_seconds} seconds to complete this task. How you allocate the available time is up to you. Use all available time strategically to produce the best result you can.

Before starting the task, create a plan based on your time budget, specifying how much time you will allocate to each subtask.

You can run python .ale/time_budget.py to check the current time, elapsed working time, and remaining time budget. Check the time and your remaining time budget periodically as you work. If your actual execution progress differs from your plan, adjust your remaining plan and execution accordingly.

You must proactively end the task within the time budget. If you exceed the time budget, the task will be considered failed.
```

## Instruction Without Planning

[Plain-text template](../prompts/instruction_without_planning.txt). The text is retained from the archived DeepSeek Harness and Qwen-code budget instructions and is reproduced in the manuscript's Instruction Without Planning subsection.

```text
TIME BUDGET:
You have a total time budget of {budget_seconds} seconds for this task.

During the task, you can check the current time, elapsed time, and the remaining time by running: python .ale/time_budget.py.

Make full use of the available time to finish the task, and return your final result before the deadline.
```

## Runtime Composition

The Harbor integration appends the budget instruction to the task description. For continuation tasks, it also appends the submission guidance. The harness supplies its native system instructions and tool definitions separately.

```text
Task description

Time-budget instruction with the initial budget substituted

Submission guidance, when the task supports continuation
```

`{budget_seconds}` is replaced with `600`, `1800`, or `7200` for fixed-budget runs, and `3600` at the start of T3. The later T3 update uses the remaining allowance under the charged clock.

Implementation references:

- [`append_time_budget_contract`](../runtime/harbor/src/harbor/trial/time_budget.py) composes task, budget, and continuation guidance and provides the time helper.
- [Qwen trial hooks](../adapters/qwen_flash/qca/trial_hooks.py) and [DeepSeek trial hooks](../adapters/deepseek/dsh/trial_hooks.py) override the budget instruction for their supported deployment modes.
- The [Qwen](../adapters/qwen_flash/qca/dynamic.py) and [DeepSeek](../adapters/deepseek/dsh/dynamic.py) dynamic hooks coordinate budget changes with their deployment gateways.

These text files document instruction versions. The current CLI does not expose a prompt-selection argument or automatically load these files; it uses the bundled runtime's prompt contract. Reproducing a specific condition requires its corresponding deployment hook and verification of the actual initial instruction.

## Continuation and Submission

[Plain-text template](../prompts/continuation.txt). This guidance is added only for tasks that support continuation.

```text
You can end your turn with a response containing <TEST_SUBMISSION> on a separate line to request verification of your current solution. If your solution does not pass verification and time remains, you can continue working. Verification time does not count toward your budget.

To end the task, use <FINAL_SUBMISSION> instead, on a separate line in your response.
```

## Budget-Change Notification

[Plain-text template](../prompts/budget_update.txt). This is the manuscript's T3 notification template, delivered during execution rather than included in the initial instruction.

```text
Budget update: Your total time budget is now 45 minutes, replacing the original 60-minute budget. You have {remaining_seconds} seconds remaining under the charged clock.

Return your final result within the updated time budget.
```

The controller updates the total allowance from 3,600 to 2,700 seconds after 1,800 charged seconds. Actual delivery can occur on a subsequent model request, so the notification must use the recorded remaining allowance. Deployed gateways may express the same update in seconds; preserve the actual notice when analyzing a run.

## Manuscript and Recorded Versions

The Simple, Instructed, and Instruction Without Planning templates above match the corresponding manuscript text after removing LaTeX formatting and normalizing whitespace. Recorded historical deployments contain wording differences, retained below for reproducibility.

| Recorded template | Difference from the manuscript presentation |
| :--- | :--- |
| [Simple](../prompts/recorded/simple.txt) | Ends with `before the deadline`; the manuscript's Simple Prompt uses `within the time budget`. The heading is on a separate line. |
| [Qwen Simple](../prompts/recorded/simple_qwen.txt) | Same recorded Simple instruction without the `TIME BUDGET:` heading in the matched Domain planning batch. |
| [Instructed](../prompts/recorded/instructed.txt) | Uses `{TOTAL_BUDGET_SECONDS}`, places the failure/deadline warning in the first paragraph, and writes `.ale/time_budget.py` without the `python` prefix. |
| [Instruction Without Planning](../prompts/instruction_without_planning.txt) | Matches the sampled archived budget instructions after replacing the run-specific budget with `{budget_seconds}`. |

Use recorded versions to reproduce the associated historical runs. The manuscript templates describe the documented conditions; they do not retroactively change the prompts used by those runs. Task instructions, tool definitions, and actual delivered notices remain part of the full execution configuration.
