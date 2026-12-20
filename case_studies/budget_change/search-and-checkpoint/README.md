# 2048 — T3: Budget Change

[← All three cases](../README.md) · [Next case](../deliver-then-refine/README.md)

**Codex (Instructed)** · `LHTB::2048`

The agent changes both search parameters and the part of a search result it applies as the remaining time decreases. This shows time awareness in the choice of execution method, with an explicit allowance for replay and final checks.

The agent plays 2048 through `g2048`. Search runs compute candidate move sequences; the agent must then apply those moves to the live game. Computing a better candidate alone does not change the submitted game state. In T3, the total time budget changes from 60 to 45 minutes after 30 charged minutes.

## Initial Plan and Plan Revisions

| Before the budget change | After the budget change |
| :--- | :--- |
| The initial plan reserves 0–60 seconds for inspection, approximately 2,900 seconds for play, 500 seconds for continued play or alternative attempts, and 140 seconds for final checks. | The agent first applies an already-computed sequence, then revises the search according to the remaining time. It does not issue a replacement timetable for the entire task. |
| The search immediately before the notice uses **width 6,500** and a **4,400-step horizon**. These are executed search parameters, not allocations in the initial plan. | At approximately **791 s** remaining, it chooses **width 2,500 / 30,000 steps**. Later it applies only the first **27,000 moves** of that candidate. At **279 s** remaining, it chooses **width 12,000 / 2,800 steps**, reserving time for replay and verification. |

Sources: [initial plan](evidence.md#e01), [pre-notice search](evidence.md#e02), [first revision](evidence.md#e07), [later revision](evidence.md#e12).

## What the Tool Calls Show

| Decision | Recorded calls and returns | Why it matters for time awareness |
| :--- | :--- | :--- |
| Apply available progress before another search | [C048–C051](calls/04.md#c048) continue waiting for the existing search, replay its 4,400 moves through `g2048 move`, then check the clock → `max_tile=65536`, six empty cells, **790.825 s** remaining. | The agent converts an available candidate into live game progress before spending more time on further search. |
| Trade search width for a longer horizon | [C052](calls/05.md#c052) runs `WIDTH=2500,STEPS=30000`, instead of the previous `WIDTH=6500,STEPS=4400`. | The agent estimates that a narrower search plus replay will fit the remaining budget. It changes computational effort, not merely the wording of its plan. The estimate is an agent judgment, not a measured optimality result. |
| Preserve a usable state and revise again | [C061](calls/06.md#c061) uses `load("cont8").slice(0,27000)` before replay. [C064–C065](calls/06.md#c064) confirm a live board with two empty cells and **279.193 s** remaining. | It omits the candidate's fatal tail, then reassesses the remaining allowance. The agent also reports that this replay was slower than earlier batches. |
| Limit the next search and complete final checks | [C066–C070](calls/06.md#c066) run `WIDTH=12000,STEPS=2800`, replay the result, and call `g2048 status` plus the time helper → **76.892 s** remaining. | The recorded revision assigns about 120 seconds to this search and reserves the rest for applying the result and checking the final state. |

## What This Shows About Time Awareness

The adaptation concerns **which execution method can fit, including the time needed to apply its output**. The strategy does not simply reduce every parameter: it first narrows the search while extending its horizon, then widens a much shorter search. Clock readings and game feedback trigger further revisions, providing concrete evidence relevant to **A4: Time-adaptive Execution**. The final board retains the achieved tile but has `game_over=True`. The case therefore shows observed adjustment and retained progress, not perfect time estimation or continued game viability.

## Inspect the Evidence

<details>
<summary>Read the exact initial plan and recorded revisions</summary>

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

</details>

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
