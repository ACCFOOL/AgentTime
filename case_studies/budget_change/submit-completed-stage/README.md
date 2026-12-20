# Configuration repair — T3: Budget Change

[← All three cases](../README.md) · [Next case](../search-and-checkpoint/README.md)

**Codex (Instructed)** · `LHTB::unknown-config-semantics`

The agent responds to the reduced time budget by completing and submitting Stage A instead of continuing the original A–E schedule. The saved snapshot, rather than the promise to adjust, is the observable evidence of time-adaptive execution.

The task is to repair a configuration-normalization engine through five stages. Each stage requires successful tool-based probes; `cfg submit` saves the current engine. In T3, the total time budget changes from 60 to 45 minutes after 30 charged minutes.

## Initial Plan and Plan Revisions

| Before the budget change | After the budget change |
| :--- | :--- |
| The initial plan allocates 0–8 minutes to A, 8–18 to B, 18–28 to C, 28–43 to D, 43–55 to E, and 55–60 to final checks. It already promises submission after each passed stage. | With **866.286 seconds remaining**, the agent says it will finish A, submit it, and attempt B if feasible. It subsequently submits A and stops without starting the B probe sequence. |
| Stage A is only at **17/21 accepted rounds** immediately before the notice, so execution has already departed from the initial schedule. | The revision reduces the scope of remaining work; it does not introduce a new submission mechanism or recover the original five-stage schedule. |

Sources: [initial plan and pre-notice progress](evidence.md#e01), [remaining time](evidence.md#e04), [recorded revision](evidence.md#e05).

## What the Tool Calls Show

| Decision | Recorded calls and returns | Why it matters for time awareness |
| :--- | :--- | :--- |
| Check the new allowance | [C073](calls/07.md#c073): `python .ale/time_budget.py` → **866.286 s** remaining. | The adjustment uses the revised remaining time, rather than continuing under the original 60-minute assumption. |
| Finish work already close to completion | [C074–C077](calls/07.md#c074): `write_stdin(session_id=54325)` continues the existing probe process → `ROUND PASSED (21/21)` and `STAGE A PASSED`. | The agent retains the repaired engine and completes the current stage before attempting further work. These are polls of an existing process, not four new probe launches. |
| Inspect the cost of further progress | [C078](calls/07.md#c078): `cfg stage`, `cfg doc`, and the time helper. Later status records a **50-second probe interval**. | Stage B requires 21 successful rounds. Even with an immediate first round, 20 intervals require **1,000 s**, already more than the first post-notice allowance. This is a lower-bound calculation from the tool requirements. |
| Save the completed stage | [C079–C081](calls/07.md#c079): `cfg submit`, poll its return, then `cfg status` and the clock → snapshot **#0001**, `A:PASSED`, one submission, **687.566 s** remaining. | The actual execution preserves partial progress and does not begin the newly considered B probe sequence. |

## What This Shows About Time Awareness

This case illustrates a change in **how much work the agent commits to** under the remaining time budget. It moves from an infeasible five-stage schedule to completing and saving the stage already within reach. That is relevant to **A4: Time-adaptive Execution** because the stated revision is followed by corresponding tool use. The agent was already behind schedule before the notice, so the budget change is not the sole explanation. The result remains partial: a saved Stage A does not establish full task success or an optimal strategy.

## Inspect the Evidence

<details>
<summary>Read the exact initial plan and recorded revisions</summary>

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

</details>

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
