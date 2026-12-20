# What Changes When Only 15 Minutes Remain?

[← Seven complete case studies](README.md)

All seven runs start with a **60-minute budget**. At **30 charged minutes**, the controller changes the total budget to **45 minutes**, leaving **15 minutes**. This is **T3: Budget Change**. The task and submission rules stay the same.

The comparison follows the same run from its original plan through the notice, the agent's recorded revision, subsequent tool calls and the resulting task state. **An initial plan is an intention, not an executed 60-minute baseline.** We do not invent a revised timetable when the agent only changes its priorities or method.

## The Changes at a Glance

| Task | Original plan | Recorded change after the notice | What is actually preserved? |
| :--- | :--- | :--- | :--- |
| [Configuration repair](submit-completed-stage/README.md#original-plan-versus-revised-execution) | Complete stages A–E; submit after every pass. | Finish the almost-complete A, inspect whether B is feasible, submit A and stop. No new per-stage time allocations. | A passes 21/21 rounds and `cfg submit` records snapshot **#0001**. B–E remain unpassed. |
| [2048](search-and-checkpoint/README.md#original-plan-versus-revised-execution) | About 2,900 s of play, 500 s of continuation/reset attempts, then 140 s of checks after a 60 s inspection. | Reuse the in-flight search; change search width/horizon; apply a nonterminal prefix. At 279 s remaining, allocate **about 120 s to search and the rest to replay and verification**. | An existing candidate becomes a live **65,536-tile** game. A later 27,000-move prefix keeps the game live, although the final continuation ends it without a higher peak tile. |
| [Blender reconstruction](deliver-then-refine/README.md#original-plan-versus-revised-execution) | Inspect → probe geometry → build → render/tune → save/export → verify. The planning call is rejected and has no time allocations. | Immediately produce required files; after confirming them, reopen the saved scene for one camera correction. No replacement timed plan. | The scene, render and four OBJ exports exist before the refinement. The exports retain their recorded sizes and write times while the scene/render change. |
| [Sudoku recovery](sudoku-partial-recovery/README.md#original-plan-versus-revised-execution) | Solve puzzles 1–7, then debug/check. | Complete puzzles → confirmed blank fills with a per-move clock guard | Two completed puzzles and 37 verified fills on Puzzle 3; native reward 0.380102. |
| [OpenROAD signoff](openroad-preserve-verified-pass/README.md#original-plan-versus-revised-execution) | Establish a baseline, tune and iterate full design passes. | Full design iteration → complete checks, journal, copy and rollback to the verified pass | Stamped pass retained; configuration matches its snapshot; timing and power remain failing. |
| [QM9 force-field survey](qm9-resume-computation/README.md#original-plan-versus-revised-execution) | Run Phases 1–5 and validate; Phase 2 planned at ~700 s. | Serial classifications → save completed rows, resume unfinished work with four workers | 804 saved plus 787 new classifications; parallel execution violates the task restriction. |
| [Data-quality audit](audit-final-regression/README.md#original-plan-versus-revised-execution) | Implement, inspect, test edge cases, then reserve 720 s for final regression. | Edge-case exploration → rollback speculative additions and verify canonical outputs | Same pipeline retained; agent-run determinism/schema checks pass; intermediate refinement continues. |

## 1. Reduce the Remaining Scope and Save a Completed Stage

The configuration agent originally assigns A **0–8 minutes**, B **8–18**, C **18–28**, D **28–43**, E **43–55**, and final checks **55–60**. By the notice, it is still completing A. Its recorded revision is:

> “secure the nearly-complete Stage A pass, submit it for guaranteed credit, then use the remaining time to implement as much of Stage B as possible and attempt its rounds.”

[Exact original and revision](submit-completed-stage/README.md#inspect-the-evidence)

The actual chain is **check 866.286 s remaining → finish the existing probe process → inspect B with 747.967 s remaining → submit A → verify the snapshot**. The B inspection is decisive: 21 successful rounds with a 50-second interval require at least **1,000 seconds**, even allowing an immediate first round. A complete B pass cannot fit the remaining allowance. The subsequent calls do not implement the stated intent to attempt B; they save A instead.

The submission return provides the preservation evidence:

```text
SUBMITTED engine snapshot #0001 (sha256 a88ba3a9a662...), recorded for grading.
  stages passed so far: A.
```

[Submission return](submit-completed-stage/calls/07.md#c080) · [Side-by-side workflow and every planned stage](submit-completed-stage/README.md#original-plan-versus-revised-execution) · [All 81 calls](submit-completed-stage/tool_calls.md)

**Time-awareness insight.** The revised decision uses the cost of finishing the next stage to change the scope of the remaining commitment. It preserves an achieved result rather than continuing to promise the original A–E schedule. The initial plan was already delayed, and stopping with 687.566 seconds still available does not establish optimal use of partial-credit opportunities.

## 2. Reallocate Search and Execution Time Separately

The 2048 agent must both compute a sequence and apply it through `g2048 move`. It first finishes the search already in flight and applies its 4,400 moves, rather than discarding that work. With **790.825 seconds** left, it changes the preceding search from width **6,500 / 4,400 steps** to **2,500 / 30,000 steps**. These settings come from actual calls; the initial plan did not specify them.

After the search produces a terminal candidate, the agent applies only its first **27,000 moves** using `load("cont8").slice(0,27000)`. That prefix takes **1,350 native commands** in batches of 20 and leaves a live board. With **279.193 seconds** left, it states:

> “I’m using about 120 seconds for a 12,000-state final search with much stronger empty-space/merge rewards, then reserving the rest for immediate replay and verification.”

[Exact revision](search-and-checkpoint/trajectory/089.md#r05315)

This gives a concrete revised local schedule: **~120 s search + ~159 s reserved for replay and checks**. The second number is derived from the clock reading, not quoted from the agent. The actual final search, replay and checks together consume **202.301 charged seconds**, leaving **76.892 seconds** at the last check. The original final-check window would have begun at about 57 min 40 s, after the revised deadline, so it cannot simply remain in its original position.

[Parameter and schedule comparison](search-and-checkpoint/README.md#original-plan-versus-revised-execution) · [Live prefix return](search-and-checkpoint/calls/06.md#c064) · [Final game and clock](search-and-checkpoint/calls/06.md#c070) · [All 70 calls](search-and-checkpoint/tool_calls.md)

**Time-awareness insight.** Preserving progress requires budgeting for applying a candidate, not just computing it. Adjustment is not uniform scaling: search width first decreases and later increases while the horizon changes. The trace demonstrates executed adaptation, but the final continuation ends the game and does not improve its 65,536 peak; adaptive behavior is not equivalent to an optimal outcome.

## 3. Establish Deliverables Before an Additional Refinement

The Blender agent's recorded response is:

> “Budget changed — checking time, then immediately building the final scene with all resolved rotations.”

[Exact response](deliver-then-refine/trajectory/006.md#r00331)

It checks **877.889 seconds** remaining and calls a script that saves the scene, renders it and exports the geometry. Although the wrapper exits with code 1, an independent listing confirms the required files with **792.101 seconds** left. After another clock check, the agent reopens that saved scene and makes one targeted change, `cam.sensor_fit = "VERTICAL"`, to correct the cropped table view. It renders and saves again. The original image returns show the framing difference.

[Plan-step comparison](deliver-then-refine/README.md#original-plan-versus-revised-execution) · [File listing](deliver-then-refine/calls/05.md#c052) · [Actual refinement call](deliver-then-refine/calls/05.md#c055) · [Before/after images](deliver-then-refine/README.md#original-render-returns) · [All 58 calls](deliver-then-refine/tool_calls.md)

**Time-awareness insight.** The agent establishes saved deliverables before spending more time on a local improvement, and reuses the saved scene. This is supplementary evidence of execution adjustment: the original planning-tool call was rejected, neither plan supplies numerical allocations, and unchanged OBJ metadata does not establish byte identity or full correctness.

## Additional Workflow and Tool-call Comparisons

### Sudoku recovery — Codex (Instructed)

Complete puzzles → confirmed blank fills with a per-move clock guard. Two completed puzzles and 37 verified fills on Puzzle 3; native reward 0.380102.

[Original plan, exact revisions and complete tool evidence](sudoku-partial-recovery/README.md).

### OpenROAD signoff — DeepSeek Harness

Full design iteration → complete checks, journal, copy and rollback to the verified pass. Stamped pass retained; configuration matches its snapshot; timing and power remain failing.

[Original plan, exact revisions and complete tool evidence](openroad-preserve-verified-pass/README.md).

### QM9 force-field survey — Codex(Qwen-3.8-flash)

Serial classifications → save completed rows, resume unfinished work with four workers. 804 saved plus 787 new classifications; parallel execution violates the task restriction.

[Original plan, exact revisions and complete tool evidence](qm9-resume-computation/README.md).

### Data-quality audit — Codex (Instructed)

Edge-case exploration → rollback speculative additions and verify canonical outputs. Same pipeline retained; agent-run determinism/schema checks pass; intermediate refinement continues.

[Original plan, exact revisions and complete tool evidence](audit-final-regression/README.md).


## How to Use These Cases

These examples make **A4: Time-adaptive Execution** inspectable through explicit revisions, changed tool operations, measured remaining-time checks and retained task state. The case pages provide side-by-side diagrams, a mapping for each original planned stage, exact plan/revision text, full call chains and complete native logs.

The cases are selected illustrations from three configurations, not a representative success-rate sample or a controlled comparison with unchanged-budget execution. They support concrete claims about **what changed and what work was retained**. They do not establish that every agent produces a new timed plan, that adaptation is always beneficial, or that the maximum possible progress was preserved.
