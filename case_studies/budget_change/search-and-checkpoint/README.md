# 2048 — T3: Budget Change

[← Case studies](../README.md) · [Source records](evidence.md) · [JSON](records.json)

**Configuration:** Codex (Instructed). **Task:** `LHTB::2048`. The agent plays through the game interface, using search to select legal moves. This case shows changes to search parameters and replay behavior after the T3 budget change.

## Initial Plan and Plan Revisions

<details>
<summary>Initial plan text / planning-call content (E01)</summary>

```text
Plan for the 3,600-second budget:

- 0–60s: inspect the timer, opening board, and tool behavior.
- ~2,900s: play continuously with a corner-preserving, monotonic strategy, reassessing after every move and using deeper lookahead when the board tightens.
- ~500s: if a run dies, make several genuinely different reset attempts; otherwise push the best live run.
- Final ~140s: stop commands safely before the deadline, verify peak tile/band and report it.

I’ll check the active-time clock periodically and adjust those allocations based on progress.
```

</details>

| Before the update | After the update |
| :--- | :--- |
| Initial allocation: 0–60 s inspection, approximately 2,900 s play, 500 s for alternative attempts or continued play, and 140 s for final checks. [E01](evidence.md#e01) | Let the already-running search finish and commit it, then check the revised clock. [E04–E06](evidence.md#e04) |
| The search immediately before notification uses width **6,500** and a **4,400-step** horizon. This is an execution parameter, not a number from the initial plan. [E02](evidence.md#e02) | Use width **2,500** for a **30,000-step** horizon. Later, replay only the first **27,000** moves of the candidate, then use a width-**12,000**, **2,800-step** endgame search. [E07–E13](evidence.md#e07) |

The first explicit post-notice revision states:

> “I’m making one compressed long-horizon search with a narrower 2,500-state frontier; projected search plus replay fits inside the remaining budget, while another wide search would not.”

The agent subsequently revises this strategy again:

> “I’m not replaying the fatal tail. Instead, I’ll replay only the first 27,000 moves to a near-complete checkpoint, then use the remaining budget on a much wider short search around the critical final merge.”

Both quotations are exact excerpts of recorded assistant messages ([E07](evidence.md#e07), [E09](evidence.md#e09)). They are narrative revisions, not a newly emitted complete timetable.

## Complete Tool-Call Chain

The diagrams below include **all 70 recorded tool calls**, in issue order, with actual argument excerpts and return status. The budget-change notice is inserted at its recorded position. Repeated polling and failed calls are retained. Labels are excerpts for legibility; the linked call pages contain the full text.

[Read every call and return](tool_calls.md) · [Inspect all 4,984 native execution events](native_events.md) · [Interactive viewer](tool_chain.html) · [Machine-readable chain](tool_chain.json)

The HTML viewer is self-contained: download it or open it after cloning. GitHub renders the Markdown and SVG files directly. Arrows represent recorded call order, not dependencies or charged elapsed time.

![Recorded tool-call sequence, part 1](figures/calls-01.svg)

![Recorded tool-call sequence, part 2](figures/calls-02.svg)

![Recorded tool-call sequence, part 3](figures/calls-03.svg)

![Recorded tool-call sequence, part 4](figures/calls-04.svg)

![Recorded tool-call sequence, part 5](figures/calls-05.svg)


## Tool Calls That Establish the Change

| Operation | Selected argument | Evidence |
| :--- | :--- | :--- |
| Pre-update search | `WIDTH=6500,STEPS=4400` | [E02](evidence.md#e02) |
| First revised search | `WIDTH=2500,STEPS=30000` | [E08](evidence.md#e08) |
| Partial replay | `load("cont8").slice(0,27000)` followed by `g2048 move` | [E10](evidence.md#e10) |
| Endgame search | `WIDTH=12000,STEPS=2800` | [E13](evidence.md#e13) |
| Final check | `g2048 status` and `.ale/time_budget.py` | [E14–E16](evidence.md#e14) |

These operations run inside the native `exec` orchestration tool. Nested game commands are shown separately from the orchestration call; the excerpts are not tool-call frequency statistics.

## Progress Preservation and Limits

The tool returns confirm that the first replay applied 4,400 moves with the board still playable, and the later prefix replay applied 27,000 moves with two empty cells and `game_over=False` ([E05R](evidence.md#e05r), [E10R](evidence.md#e10r)). The agent then continued the endgame search. The recorded game state later retained `max_tile=65536`; the final clock check reported **76.892 charged seconds remaining**. This supports preservation of the achieved tile and completion of the displayed checks before the revised deadline. The final game state was nevertheless `game_over=True` ([E15](evidence.md#e15)); the revision did not preserve a playable board indefinitely.

The parameter change was **narrower search with a longer horizon**, followed by a shorter, wider search. It should not be summarized as simply “reducing search depth.” These records do not establish that the new strategy was optimal, that the agent's runtime forecast was accurate, or that the same behavior is typical across tasks. No experimental task score or judge rating is released here.
