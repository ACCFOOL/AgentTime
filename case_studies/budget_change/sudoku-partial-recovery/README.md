# Sudoku recovery — T3: Budget Change

[← All case studies](../README.md) · [Task and scoring criteria](../../../tasks/lhtb/sudoku-recovery/README.md)

**Codex (Instructed)** · `LHTB::sudoku-recovery`

The agent changes from completing successive puzzles to filling verified cells on an unfinished puzzle. It uses the tool cooldown and the remaining budget to choose which operations can still earn partial credit.

**Full run:** 595 native records and 86 calls with matched returns. [All calls](tool_calls.md) · [Every record](trajectory.md) · [Searchable viewer](trajectory.html) · [Original JSONL](trajectory.jsonl).

## Original Plan versus Revised Execution

The task starts with 3,600 s. At 1,800 charged seconds the total budget becomes 2,700 s, leaving 900 s. The first later clock check can show less. The comparison follows one recorded run; the original plan is an intention, not an executed unchanged-budget control.

![Original plan and revised execution](figures/plan-comparison.svg)

| Original intention | Recorded change | Actual tool evidence |
| :--- | :--- | :--- |
| Inspect and build a solver, 0–300 s. | Reuse the existing solver; do not restart the task. | [C074](calls/07.md#c074) runs the existing solver for Puzzle 3 and reports two reconstructions. |
| Solve and submit puzzles 1–7, 300–3,000 s. | Finish Puzzle 2, then abandon full completion of Puzzle 3. | [C073](calls/07.md#c073) confirms two solved puzzles and 489.600 s remaining. |
| Debug late puzzles, 3,000–3,420 s. | Probe one differing cell, then spend the remaining allowance on correct blank fills. | [C075](calls/07.md#c075) tests 6, erases it, chooses candidate 2, and starts the fill loop. |
| Final checks, 3,420–3,600 s. | Move the stopping rule inside the execution loop under the new 2,700 s limit. | [C075](calls/07.md#c075) checks the clock before each fill; [C086](calls/08.md#c086) returns STOP remaining 9.045 and the score. |

## Measured Budget Checkpoints

| Call | Charged elapsed (s) | Remaining (s) | Total budget (s) |
| :--- | ---: | ---: | ---: |
| [C061](calls/06.md#c061) | 1836.119 | 863.881 | 2700 |
| [C073](calls/07.md#c073) | 2210.400 | 489.600 | 2700 |

Message timestamps establish order; their differences are not substituted for charged durations. [Notice and delivery evidence](records.json).

## What This Case Reveals

**The revision changes the value of an action, not just the length of a phase.** The agent explicitly distinguishes one-action blank fills from the flag-and-fill operations needed to correct corrupt givens. [C075](calls/07.md#c075) skips the original givens and fills blanks; [C086](calls/08.md#c086) confirms 37 fills and zero flagged cells. The change is implemented in code rather than remaining a verbal promise.

**An achievable partial result replaces an infeasible full-stage commitment.** At [C073](calls/07.md#c073) the clock gives 489.600 s. The agent states that completing Puzzle 3 needs at least 550 s at the enforced cadence ([R00508](trajectory/009.md#r00508)). It therefore keeps the two completed puzzles and pursues partial recovery. [C086](calls/08.md#c086) reports levels_solved=2/7, partial_credit=0.6607, and reward=0.380102. These are native tool returns, not a new offline evaluation.

**The stopping margin has an implementation limit.** [C075](calls/07.md#c075) tests remaining_s < 18 before entering a function that may wait for the cooldown and then issue a move. The actual stop reading is 9.045 s, not 18 s. This is useful evidence of execution-level adjustment, but does not establish a guaranteed 18-second reserve or an optimal strategy. The incorrect probe also costs two actions.

**Interpretation boundary.** The seven-puzzle schedule was already behind before the notice. There is no unchanged-budget continuation from the same state, so the trace demonstrates implemented adaptation, not its causal score gain. The full Puzzle 3 remains incomplete.

## Exact Plan and Revisions

<details>
<summary>Initial plan / planning context · R00014 · recorded message</summary>

[Original record](trajectory/001.md#r00014)

```text
Plan for the 3,600-second budget:

- 0–300s: inspect the CLI output and build a constraint solver that treats exactly the announced number of givens as removable.
- 300–3,000s: solve and submit puzzles 1–7 sequentially, budgeting roughly 6 minutes each while adapting to the cooldown.
- 3,000–3,420s: debug any resistant late puzzle or correct rejected moves.
- 3,420–3,600s: run final validation/score checks and stop safely before the deadline.

I’ll check the active-time clock after setup and after each puzzle, and adjust if a level takes materially longer.
```

</details>

<details>
<summary>Post-notice revision · R00423 · recorded message</summary>

[Original record](trajectory/008.md#r00423)

```text
The active-time budget has just been reduced from 3,600 to 2,700 seconds. I’m checking the revised remainder now and will prioritize locking in Puzzle 2 before deciding whether a complete Puzzle 3 is still feasible.
```

</details>

<details>
<summary>Post-notice revision · R00508 · recorded message</summary>

[Original record](trajectory/009.md#r00508)

```text
Puzzle 2 is accepted, raising the score to 2/7. The revised clock leaves 490 seconds—less than the 550-second minimum needed to complete Puzzle 3’s 56 required mutations. I’ll therefore identify its diagonal solution read-only, then spend the remaining time on confirmed correct fills for maximum partial credit, stopping safely before the deadline.
```

</details>

<details>
<summary>Post-notice revision · R00517 · recorded message</summary>

[Original record](trajectory/009.md#r00517)

```text
Puzzle 3 has exactly two unique diagonal reconstructions. They differ at empty cell `(0,5)` (`6` versus `7`), so one score probe will select the hidden grid. With about 466 seconds left, I’ll then fill as many original blanks as the clock allows; each is one action per correct cell, while flagging corrupt givens would cost two actions per recovered cell and yield less partial-credit efficiency.
```

</details>

<details>
<summary>Post-notice revision · R00543 · recorded message</summary>

[Original record](trajectory/010.md#r00543)

```text
Puzzle 3’s top two rows are now largely recovered with only confirmed hidden-solution values. I’m continuing until the timer guard reaches 18 seconds, leaving enough margin to return the final authenticated score safely.
```

</details>

<details>
<summary>Complete tool-call chain — 86 calls</summary>

Arrows show source order, not duration or dependencies. Diagram labels are excerpts; linked call pages retain full arguments and returns.

![Calls 1–12](figures/calls-01.svg)

![Calls 13–24](figures/calls-02.svg)

![Calls 25–36](figures/calls-03.svg)

![Calls 37–48](figures/calls-04.svg)

![Calls 49–60](figures/calls-05.svg)

![Calls 61–72](figures/calls-06.svg)

![Calls 73–84](figures/calls-07.svg)

![Calls 85–86](figures/calls-08.svg)

</details>

[Full call table](tool_calls.md) · [Native execution events](native_events.md) · [Source manifest](trajectory_manifest.json) · [Machine-readable comparison](plan_comparison.json)
