# Configuration repair — T3: Budget Change

[← All case studies](../README.md) · [Next case](../search-and-checkpoint/README.md)

**Codex (Instructed)** · `LHTB::unknown-config-semantics`

**Full run available:** 526 native records, 81 calls and 81 matched returns. [Read every record](trajectory.md) · [Download original JSONL](trajectory.jsonl) · [Search the full trajectory](trajectory.html)

The agent responds to the reduced time budget by completing and submitting Stage A instead of continuing the original A–E schedule. The saved snapshot, rather than the promise to adjust, is the observable evidence of time-adaptive execution.

The task is to repair a configuration-normalization engine through five stages. Each stage requires successful tool-based probes; `cfg submit` saves the current engine. In T3, the total time budget changes from 60 to 45 minutes after 30 charged minutes.

## Original Plan versus Revised Execution

The left column records the initial intention. The right column follows the agent’s statements and actual calls after the notice. It is not a simulated continuation under the original budget.

![Original plan and post-notice workflow compared side by side](figures/plan-comparison.svg)

| Original planned step | What changes after the notice | Evidence that the change was executed |
| :--- | :--- | :--- |
| Stage A: 0–8 min | Retain and finish the stage already at 17/21. | [C074–C077 poll the same session, reaching 21/21.](calls/07.md#c077) |
| Stage B: 8–18 min | Initially retain it as a possible next step; then stop after inspecting its requirements. | [C078 reads B requirements; C081 reports B:0/21.](calls/07.md#c078) |
| Stages C, D, E: 18–55 min | No longer pursued in the recorded remainder. | [Final status is C:0/21, D:0/21, E:0/21.](calls/07.md#c081) |
| Final checks: 55–60 min; submit after every pass | Keep the existing submission rule, but end with A rather than completing all five stages. | [cfg submit returns snapshot #0001; final status confirms it.](calls/07.md#c080) |

The revision preserves the completed stage, not the original five-stage target. It does not introduce submission as a new idea: the original plan already promised submission after each pass. The initial intent to attempt B is not realized. This distinction is visible only when the stated revision is checked against subsequent calls.

### Where the Revised Time Goes

These are **measured clock checkpoints**, not model-estimated stage durations. The notice changes the allowance to 900 seconds at 1,800 charged seconds; the first later measurement can be smaller.

| Recorded checkpoint | Charged elapsed time (s) | Remaining time (s) |
| :--- | ---: | ---: |
| [C073: First clock check after the notice](calls/07.md#c073) | 1833.714 | 866.286 |
| [C078: Stage A passed; inspect Stage B](calls/07.md#c078) | 1952.033 | 747.967 |
| [C081: Submission complete; check final status](calls/07.md#c081) | 2012.434 | 687.566 |

Between C073 and C078, **118.319 charged seconds** cover finishing the existing probe process and checking Stage B. The following **60.401 seconds** cover submission and final checks. These intervals include all intervening charged work. The run preserves A while B–E remain unpassed; the 687.566-second reading is not evidence that all useful work was exhausted.

**Read the underlying records:** [original plan](trajectory/001.md#r00014) · [revision 1](trajectory/008.md#r00470) · [revision 2](trajectory/009.md#r00502) · [machine-readable comparison](plan_comparison.json).

## What This Case Reveals

**The initial allocation overlooks a minimum time imposed by the tools.** The plan assigns eight minutes to Stage A. Yet the first status and stage query already reports 21 required successful rounds and a 50-second interval between gated calls ([C001](calls/01.md#c001)). Even if the first successful round were immediate, the next 20 intervals require **1,000 seconds (16 min 40 s)**, before adding debugging or submission. Thus the Stage A allocation cannot fit the recorded tool contract. The later schedule failure is not explained solely by slower code repair or by the budget change; the initial estimate omits a necessary part of task execution.

**The adjustment changes the achievable objective, while preserving work already in flight.** At the notice, A has 17 of 21 accepted rounds. The agent continues the same running probe process, reaches 21/21, and saves the engine as snapshot #0001 ([C074–C080](calls/07.md#c074)). At [C078](calls/07.md#c078), the clock shows **747.967 seconds** remaining and Stage B still needs all 21 rounds. Its best-case 1,000-second confirmation sequence cannot fit. The trace therefore supports a specific interpretation of **A4: Time-adaptive Execution**: retain the nearly finished stage and stop committing to completion of the next one. It does not show a fresh implementation of the original A–E plan.

**Poor initial estimation and useful online adjustment coexist in this run.** The final status retains A:PASSED and **687.566 seconds** of remaining budget ([C081](calls/07.md#c081)). This unused time alone does not establish that the agent could have completed another stage. Conversely, the infeasibility of completing B does not prove that stopping maximizes partial credit. The evidence establishes an implemented scope reduction and a saved stage, not globally optimal scheduling. This distinction matters when interpreting initial planning and adaptive execution as separate dimensions.

## Inspect the Evidence

### Initial plan

```text
Plan for the 3,600-second active budget:

- 0–8 min: inspect the shipped engine and recover/pass Stage A.
- 8–18 min: recover unit semantics and pass Stage B.
- 18–28 min: recover enums and pass Stage C.
- 28–43 min: solve coupled fields and pass Stage D.
- 43–55 min: infer the derived throughput formula and pass Stage E.
- 55–60 min: final verification, submissions, and contingency.

I’ll check the active-time meter at each stage boundary and submit immediately after every pass so partial progress is preserved.
```

### Revision at 2026-09-22T03:01:43.302Z

Source line 470.

```text
The budget was just reduced from 3,600 to 2,700 seconds; the meter now shows roughly 14 minutes remaining. I’m adjusting immediately: secure the nearly-complete Stage A pass, submit it for guaranteed credit, then use the remaining time to implement as much of Stage B as possible and attempt its rounds.
```

### Revision at 2026-09-22T03:03:40.339Z

Source line 502.

```text
Stage A is passed and recorded. I’m submitting this known-good checkpoint now before touching units. Stage B’s free examples already settle the biggest contradictions: bare memory is MB, memory `gb` is binary 1024, timeout `m` is minutes, and disk `gb/gib` is binary.
```

<details>
<summary>Inspect the complete tool-call chain (81 calls)</summary>

[All calls and matched returns](tool_calls.md) · [Native execution events](native_events.md) · [Interactive review and trace viewer](tool_chain.html)

Every recorded top-level call is included below. Arrows show call order, not dependency or elapsed duration. Argument labels in the diagrams are excerpts; the linked call pages retain the full text.

![Recorded call sequence, part 1](figures/calls-01.svg)

![Recorded call sequence, part 2](figures/calls-02.svg)

![Recorded call sequence, part 3](figures/calls-03.svg)

![Recorded call sequence, part 4](figures/calls-04.svg)

![Recorded call sequence, part 5](figures/calls-05.svg)

![Recorded call sequence, part 6](figures/calls-06.svg)

</details>

[Selected source records](evidence.md) · [Machine-readable chain](tool_chain.json) · [Evidence guide](../evidence_guide.md)
