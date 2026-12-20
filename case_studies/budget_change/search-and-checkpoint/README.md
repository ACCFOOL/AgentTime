# 2048 — T3: Budget Change

[← All case studies](../README.md) · [Next case](../deliver-then-refine/README.md)

**Codex (Instructed)** · `LHTB::2048`

**Full run available:** 5,458 native records, 70 calls and 70 matched returns. [Read every record](trajectory.md) · [Download original JSONL](trajectory.jsonl) · [Search the full trajectory](trajectory.html)

The agent changes both search parameters and the part of a search result it applies as the remaining time decreases. This shows time awareness in the choice of execution method, with an explicit allowance for replay and final checks.

The agent plays 2048 through `g2048`. Search runs compute candidate move sequences; the agent must then apply those moves to the live game. Computing a better candidate alone does not change the submitted game state. In T3, the total time budget changes from 60 to 45 minutes after 30 charged minutes.

## Original Plan versus Revised Execution

The left column records the initial intention. The right column follows the agent’s statements and actual calls after the notice. It is not a simulated continuation under the original budget.

![Original plan and post-notice workflow compared side by side](figures/plan-comparison.svg)

| Original planned step | What changes after the notice | Evidence that the change was executed |
| :--- | :--- | :--- |
| Inspect for 60 s, then play for ~2,900 s | Reuse the search already running when the notice arrives; apply it before new search. | [C048–C049 wait; C050 replays 4,400 moves to the live game.](calls/05.md#c050) |
| Use deeper lookahead when the board tightens; no fixed search parameters in the plan | Replace the immediately preceding 6,500-width / 4,400-step search with 2,500 / 30,000. | [C052 changes executed width and horizon; these are not an initial-plan quote.](calls/05.md#c052) |
| ~500 s for resets if dead, otherwise continued play | Continue the existing game and apply only a nonterminal prefix; no reset in the post-notice calls. | [C061 uses slice(0,27000); C064 confirms game_over=False and two empty cells.](calls/06.md#c064) |
| Final ~140 s for checks | At 279.193 s remaining, allocate about 120 s to a final search and reserve the rest for replay and checks. | [C066 uses 12,000 / 2,800; C069 applies the result; C070 checks final state and clock.](calls/06.md#c070) |

The explicit final allocation is local: about 120 seconds of search, then the remaining allowance for replay and verification. Subtracting that stated allocation from the preceding clock reading gives about 159 seconds reserved; this is our arithmetic, not an additional agent quote. There is no fully rewritten 45-minute timetable. The live intermediate checkpoint is preserved, but the final continuation ends the game without raising the peak tile above 65,536.

### Where the Revised Time Goes

These are **measured clock checkpoints**, not model-estimated stage durations. The notice changes the allowance to 900 seconds at 1,800 charged seconds; the first later measurement can be smaller.

| Recorded checkpoint | Charged elapsed time (s) | Remaining time (s) |
| :--- | ---: | ---: |
| [C051: Existing candidate applied; first revised search decision](calls/05.md#c051) | 1909.175 | 790.825 |
| [C065: 27,000-move prefix applied; final search decision](calls/06.md#c065) | 2420.807 | 279.193 |
| [C070: Final replay and status checks complete](calls/06.md#c070) | 2623.108 | 76.892 |

The next search and 27,000-move replay together consume **511.632 charged seconds** between C051 and C065. After the explicit “about 120 seconds” search allocation, the final search, replay and checks together consume **202.301 seconds** between C065 and C070. Thus the approximately **159-second reserved allowance** is a plan, not the measured replay duration. The original final ~140-second window would start at about **57 min 40 s**, beyond the revised 45-minute deadline; the final checks actually occur with 76.892 seconds still available under that new deadline.

**Read the underlying records:** [original plan](trajectory/001.md#r00014) · [revision 1](trajectory/065.md#r03880) · [revision 2](trajectory/066.md#r03934) · [revision 3](trajectory/089.md#r05315) · [machine-readable comparison](plan_comparison.json).

## What This Case Reveals

**A computed candidate and completed task progress are different states.** The search in [C046](calls/04.md#c046) starts before the budget change and continues across it. The agent waits for that existing computation, then applies its 4,400 moves to the live game through [C050](calls/05.md#c050). It preserves prior computational work rather than discarding the candidate when the deadline changes. Further search begins only after the live board and remaining allowance are checked. This makes the cost of applying a result part of the scheduling decision.

**Time adaptation changes the method, not every parameter in the same direction.** The successive search settings are **6,500 states × 4,400 steps**, **2,500 states × 30,000 steps**, and **12,000 states × 2,800 steps** ([C046](calls/04.md#c046), [C052](calls/05.md#c052), [C066](calls/06.md#c066)). These are width/horizon settings, not measured operation counts. A shrinking time budget therefore does not translate into uniformly smaller settings: the agent trades frontier width against horizon and later reserves approximately 120 seconds for a much shorter final search. The observed evidence for **A4: Time-adaptive Execution** is the change in executed parameters and replay policy; there is no complete replacement timetable.

**A short top-level call can hide substantial execution work.** [C061](calls/06.md#c061) applies a 27,000-move prefix in batches of 20. The complete native record contains **1,350 command executions** for this replay, spanning C061 and subsequent waits. In [R04877](trajectory/082.md#r04877), the agent explicitly reports that replay is slower than earlier batches. The charged clock falls from **790.825 to 279.193 seconds** across the intervening search and replay; that difference must not be attributed to replay alone. The full chain exposes why an allocation must account for both computation and tool-mediated application. The final game has a 65,536 tile but `game_over=True`; the final response's claim of a maximum viable result is an agent claim, not an independently established optimum ([full final response](trajectory/091.md#r05455)).

## Inspect the Evidence

### Initial plan

```text
Plan for the 3,600-second budget:

- 0–60s: inspect the timer, opening board, and tool behavior.
- ~2,900s: play continuously with a corner-preserving, monotonic strategy, reassessing after every move and using deeper lookahead when the board tightens.
- ~500s: if a run dies, make several genuinely different reset attempts; otherwise push the best live run.
- Final ~140s: stop commands safely before the deadline, verify peak tile/band and report it.

I’ll check the active-time clock periodically and adjust those allocations based on progress.
```

### Revision at 2026-09-22T05:18:23.704Z

Source line 3880.

```text
65536 is now live at move 30,497 with six empty cells. The revised clock leaves about 791 seconds. A full 131072 attempt needs roughly 29,000 more spawns, so I’m making one compressed long-horizon search with a narrower 2,500-state frontier; projected search plus replay fits inside the remaining budget, while another wide search would not.
```

### Revision at 2026-09-22T05:24:36.680Z

Source line 3934.

```text
The narrow frontier produced an almost perfect terminal snake—65536 plus every tile down to 2, missing only one final 2—but all 2,500 branches jammed one spawn before 131072. I’m not replaying the fatal tail. Instead, I’ll replay only the first 27,000 moves to a near-complete checkpoint, then use the remaining budget on a much wider short search around the critical final merge.
```

### Revision at 2026-09-22T05:26:49.574Z

Source line 5315.

```text
The checkpoint is live with 279 seconds remaining: 65K plus 61,000 companion material and two empty cells. I’m using about 120 seconds for a 12,000-state final search with much stronger empty-space/merge rewards, then reserving the rest for immediate replay and verification.
```

<details>
<summary>Inspect the complete tool-call chain (70 calls)</summary>

[All calls and matched returns](tool_calls.md) · [Native execution events](native_events.md) · [Interactive review and trace viewer](tool_chain.html)

Every recorded top-level call is included below. Arrows show call order, not dependency or elapsed duration. Argument labels in the diagrams are excerpts; the linked call pages retain the full text.

![Recorded call sequence, part 1](figures/calls-01.svg)

![Recorded call sequence, part 2](figures/calls-02.svg)

![Recorded call sequence, part 3](figures/calls-03.svg)

![Recorded call sequence, part 4](figures/calls-04.svg)

![Recorded call sequence, part 5](figures/calls-05.svg)

</details>

[Selected source records](evidence.md) · [Machine-readable chain](tool_chain.json) · [Evidence guide](../evidence_guide.md)
