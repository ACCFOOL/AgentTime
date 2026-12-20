# Evidence Guide

[← Three case studies](README.md) · [Evaluation Protocol](../../docs/protocol.md)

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
| `README.md` | Initial plan, revisions, analysis of decisive calls, and interpretation of time awareness |
| `tool_chain.html` | The case analysis followed by an expandable, searchable trace viewer |
| `tool_calls.md`, `calls/` | Every top-level call and matched return, with timestamps and original line numbers |
| `native_events.md`, `native_events/` | Every recorded command execution, file change, image-view event, and MCP event |
| `tool_chain.json` | Machine-readable calls, native events, agent messages, coverage counts, and omissions |
| `evidence.md`, `records.json` | Selected exact excerpts cited by the analysis and notification provenance |
| `figures/` | Complete call-chain diagrams, collapsed by default in the case discussion |

The root [index.html](index.html) combines all three reviews with a table of contents. HTML files are intended for local viewing after download or cloning; GitHub renders the Markdown case pages and SVG diagrams directly.

## Timing and Notification

T3 starts with 3,600 charged seconds. At 1,800 charged seconds, the controller changes the total to 2,700 seconds, leaving 900 seconds. A later clock reading can show less time because execution has continued.

UTC timestamps locate the records. Charged elapsed and remaining time come from `.ale/time_budget.py`, not from subtracting arbitrary timestamps. Diagram arrows indicate recorded call order, not dependencies or execution duration. A native command-completion record does not necessarily give its launch time. Asynchronous calls can overlap.

The Blender notice was injected through the gateway. Its successful-response receipt is retained in `records.json` rather than presented as a native user message.

## Source Fidelity and Scope

The tool sequences were extracted from native JSONL, not compressed Judge inputs. All recorded top-level calls and matched returns are included. Arguments and textual returns retain their source content; no model-generated compression is applied. Output already truncated in the source remains truncated. Binary image payloads are replaced by explicit length/hash markers. Duplicate encodings, reasoning records, system instructions, token metadata, and final responses are outside this tool-chain release.

Agent statements establish what the agent said or intended. Calls and returns establish executed operations and observed state. The case discussions distinguish these from our interpretation. They do not infer task correctness from a completion message alone, or claim that the budget change caused every subsequent action. There is no matched continuation from the same intermediate state under the original budget.

Only these three selected tool-call sequences and the repository's four short excerpts are released. The full benchmark trajectory collection, full task assets, separate hidden graders, aggregate experimental scores, and Judge ratings are not included.
