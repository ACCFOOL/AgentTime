# T3: Budget Change — Case Studies

[← AgentTime](../../README.md) · [Evaluation Protocol](../../docs/protocol.md)

We publish **three complete recorded trajectories with detailed case studies** of agents responding to the same budget change: a task starts with 60 minutes, and after 30 charged minutes its total budget changes to 45 minutes, leaving 15 minutes.

These cases examine what **time awareness looks like in execution**: whether an agent uses the remaining time and current progress to revise its commitments, tool-use methods, or priorities, and whether the subsequent calls implement that revision. They focus on **A4: Time-adaptive Execution**.

**What specifically changes?** The configuration agent reduces the remaining scope to securing Stage A; the 2048 agent changes its search and explicitly divides its final allowance between search and applying the result; the Blender agent saves the deliverables before a local refinement. The [original-versus-revised comparison](comparison.md) follows each change through the actual commands and retained task state.

## Choose a Case

| Case | Agent | What the case examines |
| :--- | :--- | :--- |
| [1. Configuration repair](submit-completed-stage/README.md) | Codex (Instructed) | A–E schedule → finish A → inspect B feasibility → submit snapshot #0001 |
| [2. 2048](search-and-checkpoint/README.md) | Codex (Instructed) | Reuse prior search → change search parameters → retain a live prefix → ~120 s final search, remaining allowance for replay/checks |
| [3. Blender reconstruction](deliver-then-refine/README.md) | Codex(Qwen-3.8-flash) | Confirm scene/render/exports → reopen the saved scene → change camera framing → verify retained files |

The release contains **6,397 native records**, **209 top-level calls with their matched returns**, and **15 original images**. Each case provides unchanged JSONL, GitHub-readable record pages, and a searchable full-trajectory viewer. Calls issued before the budget change, failed calls, polling, final responses and recorded runtime metadata are included.

Start with **configuration repair** for the clearest change in planned scope. The other cases examine changes in execution method and immediate priority. A [single-page review](index.html) is also available; download it or open it locally after cloning.

## What We Analyze in Each Case

1. **Initial plan and progress.** What did the agent intend to do, and how far had it actually progressed when the budget changed?
2. **Plan or strategy revision.** What did it change after checking the new remaining time?
3. **Actual tool use.** Which commands, parameters, returns, or saved artifacts demonstrate that the revision was implemented?
4. **Time awareness and its limits.** What behavior supports an interpretation of time-adaptive execution, and what remains incomplete or unverified?

Each case includes a **side-by-side workflow diagram**, a **step-by-step comparison of the original plan and revised execution**, and **measured clock checkpoints**. Exact plan/revision text is shown directly. The complete call-chain diagrams and every native record can then be inspected without relying on our interpretation. The three cases are selected illustrations, not an estimate of how often agents adapt successfully.

The evidence differs across cases: 2048 contains an explicit **local** time reallocation; configuration repair records a scope revision; Blender records a change of immediate execution priority. None supplies a complete replacement per-subtask timetable for the whole 45-minute run. Analyst-organized comparisons are labeled separately from the agent's original words.

[Timing, source coverage, and evidence format](evidence_guide.md)

## Observations Across the Three Cases

| Observation | Evidence in the full run | Interpretation boundary |
| :--- | :--- | :--- |
| A schedule can omit unavoidable tool delays, while a later adjustment preserves completed work. | Configuration repair allocates 8 min to a stage whose 21 gated rounds require at least 16 min 40 s; after the budget change, the agent finishes and submits that stage. | This establishes a mismatch with the tool contract and an implemented scope reduction in this run, not a benchmark-wide frequency. |
| Producing a candidate and applying it consume different parts of the budget. | The 2048 agent changes search width/horizon, then sends 27,000 moves through 1,350 native commands before revising again. | Parameter changes and clock checks show adaptation; they do not establish optimal search or replay estimates. |
| Observable adaptation need not take the form of a successful planning-tool update. | Blender's `update_plan` call is rejected, but later calls create the required files and then revise the saved camera configuration. | The case supports execution-level adjustment; it does not supply an accepted initial time-allocation plan. |

The shared point is that time awareness must be checked in the relationship between a stated intention, the remaining budget, subsequent tool operations and preserved task state. A budget acknowledgment or final completion claim alone does not show that relationship.
