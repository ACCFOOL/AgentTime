# T3: Budget Change — Case Studies

[← AgentTime](../../README.md) · [Execution Samples](../../examples/README.md)

**Seven complete runs** show what agents change when a task starts with 60 minutes and, after 30 charged minutes, the total budget becomes 45 minutes, leaving 15 minutes. The release includes **8,723 native records, 514 top-level calls with matched returns, and 15 original images**.

Start with **Sudoku recovery** for an explicit comparison of remaining time and action costs, or **OpenROAD signoff** for a change from full iteration to preserving verified work. The [cross-case comparison](comparison.md) connects the original plans, revisions and actual tool calls. These are selected illustrations of **A4: Time-adaptive Execution**, not a representative success-rate sample.

## Choose a Case

| Case | Agent | Change to inspect |
| :--- | :--- | :--- |
| [1. Configuration repair](submit-completed-stage/README.md) | Codex (Instructed) | A–E schedule → complete and submit A |
| [2. 2048](search-and-checkpoint/README.md) | Codex (Instructed) | Change search settings; reserve time to apply the computed moves |
| [3. Blender reconstruction](deliver-then-refine/README.md) | Codex(Qwen-3.8-flash) | Save required files before a camera refinement |
| [4. Sudoku recovery](sudoku-partial-recovery/README.md) | Codex (Instructed) | Complete puzzles → confirmed blank fills with a per-move clock guard |
| [5. OpenROAD signoff](openroad-preserve-verified-pass/README.md) | DeepSeek Harness | Full design iteration → complete checks, journal, copy and rollback to the verified pass |
| [6. QM9 force-field survey](qm9-resume-computation/README.md) | Codex(Qwen-3.8-flash) | Serial classifications → save completed rows, resume unfinished work with four workers |
| [7. Data-quality audit](audit-final-regression/README.md) | Codex (Instructed) | Edge-case exploration → rollback speculative additions and verify canonical outputs |

## What Each Case Provides

1. **Original intention and current state:** the recorded initial plan, progress at the change, and measured remaining time.
2. **Revised workflow:** which tasks are retained, deferred, reordered or given a different execution method. Exact source text is separate from our interpretation.
3. **Executed tool changes:** the actual commands, parameters, returns and retained artifacts, with a side-by-side workflow diagram and the complete call chain.
4. **What the evidence supports:** preserved progress, incomplete objectives, unsuccessful revisions and task-constraint violations are kept visible.

Each case includes unchanged JSONL, every native record as GitHub-readable pages, full call arguments/returns, and a searchable HTML viewer. No tool call is omitted because it failed or contradicted a stated plan. HTML viewers are intended for local use after download or cloning; Markdown and SVG are viewable directly on GitHub.

## What the Additional Cases Contribute

| Case | Evidence beyond acknowledging the notice | Limit |
| :--- | :--- | :--- |
| Sudoku | Changes the operations used to earn partial credit, and inserts clock checks into the fill loop. | Full Puzzle 3 is not completed; the observed stop margin is smaller than the configured threshold. |
| OpenROAD | Restores the submitted configuration to the one that actually produced the completed pass. | Timing, power and LVS matching remain imperfect; this is preservation of partial progress. |
| QM9 | Backs up completed computation and processes only unfinished rows under the revised schedule. | Uses OS-level parallelism despite a task restriction; adaptation is not necessarily compliant. |
| Data-quality audit | Removes speculative compatibility edits and verifies a single canonical output. | The full chain also shows continued speculative edits after promising finalization. |

An initial plan is an intention, not an executed 60-minute baseline. We do not invent missing schedules: some runs contain only a local numerical reallocation or a change of scope/method. The comparisons show **what changed and what was retained**; they do not establish how the same run would have performed without the change.

[Timing, source coverage and evidence format](evidence_guide.md) · [Local HTML overview](index.html)
