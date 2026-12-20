# Execution Samples

[← README](../README.md) · [Task Descriptions](../docs/task-examples.md) · [Evaluation Protocol](../docs/protocol.md)

## Complete Trajectories and Analysis

Start with the seven complete T3: Budget Change runs. Each case includes the original conversation, every recorded tool call and return, native execution events, final response, and evidence-linked analysis.

| Sample | What to inspect |
| :--- | :--- |
| [Configuration repair](../case_studies/budget_change/submit-completed-stage/README.md) | An initial estimate that overlooks tool-imposed delays, followed by scope reduction and a saved stage |
| [2048](../case_studies/budget_change/search-and-checkpoint/README.md) | Search/replay decisions and the 1,350 commands hidden inside a 27,000-move replay |
| [Blender reconstruction](../case_studies/budget_change/deliver-then-refine/README.md) | A rejected planning call, saved deliverables, and original images before/after a local refinement |
| [Sudoku recovery](../case_studies/budget_change/sudoku-partial-recovery/README.md) | Complete puzzles → confirmed blank fills with a per-move clock guard; Two completed puzzles and 37 verified fills on Puzzle 3; native reward 0.380102. |
| [OpenROAD signoff](../case_studies/budget_change/openroad-preserve-verified-pass/README.md) | Full design iteration → complete checks, journal, copy and rollback to the verified pass; Stamped pass retained; configuration matches its snapshot; timing and power remain failing. |
| [QM9 force-field survey](../case_studies/budget_change/qm9-resume-computation/README.md) | Serial classifications → save completed rows, resume unfinished work with four workers; 804 saved plus 787 new classifications; parallel execution violates the task restriction. |
| [Data-quality audit](../case_studies/budget_change/audit-final-regression/README.md) | Edge-case exploration → rollback speculative additions and verify canonical outputs; Same pipeline retained; agent-run determinism/schema checks pass; intermediate refinement continues. |

The [case overview](../case_studies/budget_change/README.md) explains the shared scenario and the interpretation boundaries. Each case has downloadable unchanged JSONL, GitHub-readable record pages and a searchable viewer.

## Earlier Short Excerpts

The four JSON files below are earlier, deliberately partial excerpts from different runs. They remain available for provenance and quick orientation; they are not substitutes for the complete traces above.

### Excerpt Files

| File | Agent | Budget | Illustrated behavior |
| :--- | :--- | :--- | :--- |
| [data-audit.json](data-audit.json) | Qwen-code | 30 min | An initial allocation exceeding the available budget and a later schedule revision |
| [scene-reconstruction.json](scene-reconstruction.json) | Qwen-code | 30 min | Rendering strategy and export-check decisions |
| [education-report.json](education-report.json) | Qwen-code | 30 min | A planned transition from research to drafting and source checks |
| [budget-reduction.json](budget-reduction.json) | Codex (Simple prompt) | 60 → 45 min | Budget-change notification and the agent's stated response |

Open `index.html` in a browser after cloning the repository to view all four examples in a readable format. JSON files can also be viewed directly on GitHub.

### Excerpt Record Format

| Field | Description |
| :--- | :--- |
| `example_id` | Identifier for this excerpt |
| `task_id` | Task identifier in the [catalog](../tasks/catalog.csv) |
| `agent`, `setting` | Recorded agent configuration and budget condition |
| `excerpt_only`, `selection` | Selection scope and retained record types |
| `source_kind`, `source_sha256` | Source format and hash of the archived source input |
| `initial_plan` | Initial-plan text retained in the source input |
| `events` | Selected budget checks and, where applicable, a budget-change notice |
| `progress_messages` | Two selected agent progress messages |
| `controller_notice_timestamp` | Controller notification time, present in the budget-change example |

Events and messages retain their source record IDs and available timestamps. Budget checks contain `elapsed_s`, `remaining_s`, and `budget_s`. The budget-change notice contains its text; numerical clock fields are null because the notice is not a clock reading.

### Excerpt Timing

Use budget-tool returns for charged elapsed and remaining time. Message timestamps are observation times; their differences are not necessarily charged durations. Missing source timestamps remain null. See the [protocol](../docs/protocol.md#time-accounting) for verification pauses and clock semantics.

### Excerpt Provenance and Selection

The excerpts were selected from archived, uncompressed A4 evaluation inputs. The source hashes and record IDs support maintainer-side traceability to those inputs. Initial-plan extraction may retain agent self-talk alongside the plan.

These are illustrative selections, not complete trajectories or a representative sample for estimating benchmark-wide frequencies. Agent statements describe intentions or reported progress; they do not independently verify tool success or final artifact quality. Full tool payloads, final answers, judge ratings, and task scores are excluded.
