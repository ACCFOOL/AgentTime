# Selected Trajectories

[← README](../README.md) · [Task Descriptions](../docs/task-examples.md) · [Evaluation Protocol](../docs/protocol.md)

This directory contains four excerpts from recorded AgentTime runs. Each example includes an initial plan, selected budget checks, and two progress messages. The budget-change example additionally includes the controller notification.

For deeper comparisons of initial plans, budget-change revisions, and actual tool calls, see the [budget-change case studies](../case_studies/budget_change/README.md).

## Included Trajectories

| File | Agent | Budget | Illustrated behavior |
| :--- | :--- | :--- | :--- |
| [data-audit.json](data-audit.json) | Qwen-code | 30 min | An initial allocation exceeding the available budget and a later schedule revision |
| [scene-reconstruction.json](scene-reconstruction.json) | Qwen-code | 30 min | Rendering strategy and export-check decisions |
| [education-report.json](education-report.json) | Qwen-code | 30 min | A planned transition from research to drafting and source checks |
| [budget-reduction.json](budget-reduction.json) | Codex, simple plan prompt | 60 → 45 min | Budget-change notification and the agent's stated response |

Open `index.html` in a browser after cloning the repository to view all four examples in a readable format. JSON files can also be viewed directly on GitHub.

## Record Format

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

## Timing

Use budget-tool returns for charged elapsed and remaining time. Message timestamps are observation times; their differences are not necessarily charged durations. Missing source timestamps remain null. See the [protocol](../docs/protocol.md#time-accounting) for verification pauses and clock semantics.

## Provenance and Selection

The excerpts were selected from archived, uncompressed A4 evaluation inputs. The source hashes and record IDs support maintainer-side traceability to those inputs. Initial-plan extraction may retain agent self-talk alongside the plan.

These are illustrative selections, not complete trajectories or a representative sample for estimating benchmark-wide frequencies. Agent statements describe intentions or reported progress; they do not independently verify tool success or final artifact quality. Full tool payloads, final answers, judge ratings, and task scores are excluded.
