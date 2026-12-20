# Evidence Guide

[← Seven case studies](README.md) · [Evaluation Protocol](../../docs/protocol.md)

The case discussions explain the observed decisions. The files below let readers check those interpretations against the native records.

## Evidence Available

| Case | Top-level calls and matched returns | Native execution records |
| :--- | ---: | :--- |
| [Configuration repair](submit-completed-stage/README.md) | 81 | 35 command executions and 11 file changes |
| [2048](search-and-checkpoint/README.md) | 70 | 4,984 command executions |
| [Blender reconstruction](deliver-then-refine/README.md) | 58 | 38 command executions and 15 image/MCP events |

These are different views of the same runs, not additive call counts. One `exec` invocation can produce many native commands. Repeated polls, failed calls, and all recorded commands inside wrappers are retained.

## Files in Each Case

| File | Purpose |
| :--- | :--- |
| `README.md` | Exact plans/revisions, decision-linked analysis, workflow transitions and original render comparison |
| `plan_comparison.json` | Exact plan/revision text with native source lines, measured clock checkpoints, stage-by-stage analysis and derived intervals |
| `figures/plan-comparison.svg` | Original intended workflow beside the actual post-notice sequence; box sizes do not represent duration |
| `trajectory.jsonl`, `trajectory.jsonl.gz` | Complete original native stream, byte-for-byte; compressed copy decodes to the same bytes |
| `trajectory.md`, `trajectory/` | Every native record in order, with source-line anchors |
| `trajectory.html` | Search/filter all record types across the entire run or either side of the budget change |
| `trajectory_manifest.json`, `media/` | Record coverage, source hashes and original decoded image bytes |
| `tool_chain.html` | The case analysis followed by an expandable, searchable trace viewer |
| `tool_calls.md`, `calls/` | Every top-level call and matched return, with timestamps and original line numbers |
| `native_events.md`, `native_events/` | Every recorded command execution, file change, image-view event, and MCP event |
| `tool_chain.json` | Machine-readable calls, native events, agent messages, coverage counts, and omissions |
| `evidence.md`, `records.json` | Selected exact excerpts cited by the analysis and notification provenance |
| `figures/` | Complete call-chain diagrams, collapsed by default in the case discussion |

The root [index.html](index.html) provides a table of contents for all seven reviews. HTML files are intended for local viewing after download or cloning; GitHub renders the Markdown case pages and SVG diagrams directly.

## Timing and Notification

T3 starts with 3,600 charged seconds. At 1,800 charged seconds, the controller changes the total to 2,700 seconds, leaving 900 seconds. A later clock reading can show less time because execution has continued.

UTC timestamps locate the records. Charged elapsed and remaining time come from `.ale/time_budget.py`, not from subtracting arbitrary timestamps. Diagram arrows indicate recorded call order, not dependencies or execution duration. A native command-completion record does not necessarily give its launch time. Asynchronous calls can overlap.

The new comparison tables subtract consecutive charged-clock readings. Such an interval includes all charged work between those readings; it is not assigned entirely to a single tool or to thinking. Agent-stated allocations, observed clock readings and our derived differences are labeled separately. In 2048, the approximately 159-second replay/check allowance is 279.193 minus the agent's approximately 120-second search allocation, not a measured replay duration. Original intended steps are not an executed unchanged-budget comparison branch.

The Blender notice was injected through the gateway. Its successful-response receipt is retained in `records.json` rather than presented as a native user message.

## Source Fidelity and Scope

The complete native JSONL streams are now published unchanged: 526 records for configuration repair, 5,458 for 2048, and 413 for Blender. They include the full recorded conversation, tool calls/returns, native execution records, final responses and runtime metadata. Their SHA-256 hashes match the archived sources. No model-generated compression is used. Output already truncated by the original tool remains truncated.

The readable full-trajectory pages preserve every record and externalize original image bytes into `media/`. Opaque encrypted fields are marked as unreadable in this view; their ciphertext remains unchanged in the source JSONL. Codex reasoning fields do not thereby become readable. The earlier `tool_chain.json` view remains a focused extraction, with its original scope and image-omission markers; the new full trajectory supplies the additional records and images.

Agent statements establish what the agent said or intended. Calls and returns establish executed operations and observed state. The case discussions distinguish these from our interpretation. They do not infer task correctness from a completion message alone, or claim that the budget change caused every subsequent action. There is no matched continuation from the same intermediate state under the original budget.

These seven complete selected trajectories and four earlier short excerpts are released, not the full benchmark trajectory collection. Agent-reported results in a final message are retained as source statements; no separate Judge ratings or aggregate experimental scores are injected. Task requirements and input-file availability are documented in the [task catalog](../../tasks/README.md).

## How the Additional Observations Were Checked

- **Configuration time floor:** C001 reports 21 successful rounds and a 50-second interval. The stated lower bound is 20 × 50 = 1,000 seconds, allowing an immediate first round and excluding debugging/submission. Compare this with the original eight-minute Stage A allocation, not with an inferred model runtime.
- **2048 replay workload:** C061 applies 27,000 moves in batches of 20. Native source lines 3935–5303 contain 1,350 command executions. The difference between C051 and C065 clock readings includes both the intervening search and replay, so it is not reported as replay duration.
- **Blender refinement:** original image returns at source lines 351 and 395 are decoded without editing and shown together. C055 changes the saved camera configuration. C058 supplies file sizes and modification times, which are not treated as content hashes.

These are observations from selected runs. A plausible mechanism is identified only where the task contract, agent statement and executed action can be checked together; these cases do not establish population-level effects or a controlled counterfactual.

The comparison's exact quotations, source hashes, clock readings and derived intervals can be checked locally without an API:

```bash
python scripts/verify_budget_change_cases.py
```

Run this from the repository root. It reads the unchanged native returns, rather than treating the analysis tables as the source of truth. It verifies evidence fidelity, not the agents' task performance or the optimality of their decisions.

## Additional Native Format

The OpenROAD case uses DeepSeek Harness notifications. Its `tool/call` events define the 119 top-level calls, matched to `tool/result` by call ID. Tool-call blocks repeated inside assistant messages are not counted again. All 587 native records are still retained. Its timestamps are harness observation times, not charged durations. For the two additional ALE cases, `records.json` preserves gateway delivery receipts separately from the native source.
