# T3: Budget Change — Case Studies

[← AgentTime](../../README.md) · [Evaluation Protocol](../../docs/protocol.md)

We present **three detailed case studies** of agents responding to the same budget change: a task starts with 60 minutes, and after 30 charged minutes its total budget changes to 45 minutes, leaving 15 minutes.

These cases examine what **time awareness looks like in execution**: whether an agent uses the remaining time and current progress to revise its commitments, tool-use methods, or priorities, and whether the subsequent calls implement that revision. They focus on **A4: Time-adaptive Execution**.

## Choose a Case

| Case | Agent | What the case examines |
| :--- | :--- | :--- |
| [1. Configuration repair](submit-completed-stage/README.md) | Codex (Instructed) | Reducing the planned scope from stages A–E to completing and saving Stage A |
| [2. 2048](search-and-checkpoint/README.md) | Codex (Instructed) | Changing search width and horizon while reserving time to apply the result |
| [3. Blender reconstruction](deliver-then-refine/README.md) | Codex(Qwen-3.8-flash) | Producing the required files before using remaining time for a local refinement |

Start with **configuration repair** for the clearest change in planned scope. The other cases examine changes in execution method and immediate priority. A [single-page review](index.html) is also available; download it or open it locally after cloning.

## What We Analyze in Each Case

1. **Initial plan and progress.** What did the agent intend to do, and how far had it actually progressed when the budget changed?
2. **Plan or strategy revision.** What did it change after checking the new remaining time?
3. **Actual tool use.** Which commands, parameters, returns, or saved artifacts demonstrate that the revision was implemented?
4. **Time awareness and its limits.** What behavior supports an interpretation of time-adaptive execution, and what remains incomplete or unverified?

Each case opens with the analysis and a short table of decisive calls. Exact plan text, complete call-chain diagrams, and full logs remain available in expandable evidence sections. The three cases are selected illustrations, not an estimate of how often agents adapt successfully.

[Timing, source coverage, and evidence format](evidence_guide.md) · [Manuscript terminology](../../docs/terminology.md)
