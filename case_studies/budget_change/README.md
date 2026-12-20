# T3: Budget Change

[← AgentTime](../../README.md) · [Evaluation Protocol](../../docs/protocol.md) · [Agent Instructions](../../docs/prompts.md#budget-change-notification) · [Terminology](../../docs/terminology.md)

An agent starts with a 60-minute time budget. After 30 charged minutes, the total budget changes to 45 minutes, leaving 15 minutes. How does its initial plan change, which tool calls does it actually make, and what completed work does it retain? The cases below expose the recorded execution behind these questions, supporting inspection of **A4: Time-adaptive Execution**.

## Recorded Tool-Call Chains

Each case page draws **every recorded top-level tool call**, including repeated polling and failed calls. Each call number can be looked up in the linked index of full text arguments and matched returns. The initial plan and subsequent plan revisions are quoted from the agent's messages. Native command and file-change events expose execution inside `exec` wrappers.

| Task and configuration | Initial plan and complete call-chain diagrams | Full arguments and returns | Native execution events |
| :--- | :--- | :--- | :--- |
| 2048 · Codex (Instructed) | [Plan and 70 calls](search-and-checkpoint/README.md) | [70 matched returns](search-and-checkpoint/tool_calls.md) | [4,984 command executions](search-and-checkpoint/native_events.md) |
| Configuration repair · Codex (Instructed) | [Plan and 81 calls](submit-completed-stage/README.md) | [81 matched returns](submit-completed-stage/tool_calls.md) | [35 command executions and 11 file changes](submit-completed-stage/native_events.md) |
| Blender reconstruction · Codex(Qwen-3.8-flash) | [Plan and 58 calls](deliver-then-refine/README.md) | [58 matched returns](deliver-then-refine/tool_calls.md) | [38 command executions and 15 image/MCP events](deliver-then-refine/native_events.md) |

Top-level calls and native execution events are **different views of the same run**, not additive tool-call counts. For example, one `exec` call can execute many `g2048 move` commands. The 4,984 command records are individually available; they have not been replaced by a summarized loop.

For an interactive view, download or locally open a case's self-contained `tool_chain.html`. It supports full-text search, a jump to the budget-change notification, filtering before/after the change, and expandable arguments and returns. GitHub displays the Markdown records and SVG diagrams directly.

## Initial Plans and Execution After the Change

| Task | Initial plan | Recorded revision and actual execution |
| :--- | :--- | :--- |
| 2048 | Inspect, play, continue or reset, then perform final checks, with time allocated to each stage | Finish and replay a search already in progress; change search width/horizon; replay a selected prefix; perform a final search and clock/status checks. The actual code and game returns are included. |
| Configuration repair | Complete stages A–E, submit after each passed stage, and reserve time for final checks | Complete the remaining Stage A probes, inspect Stage B requirements, submit a snapshot, and check the saved state. The agent does not start the proposed Stage B probe sequence. |
| Blender reconstruction | Inspect inputs, probe geometry, build and render, export, verify | Check the revised clock, build/export the scene, list the saved files, reopen the scene for a camera adjustment, then verify again. The attempted initial `update_plan` call was rejected; the agent does not emit a replacement timed plan. |

These rows orient the reader; the linked calls and returns provide the evidence. Plan statements describe intentions. Tool returns establish executed actions and observed state. Neither is replaced by an analyst-generated plan.

## Timing and Notification

T3 starts with 3,600 charged seconds. At 1,800 charged seconds, the controller changes the total budget to 2,700 seconds. The remaining time therefore changes from 1,800 to 900 seconds. The recorded notice states the new total; an agent can check its actual remaining time with `.ale/time_budget.py`.

The notification is marked in each call chain. Its recorded wording is preserved. A later clock read can show less than 900 seconds because execution has continued. UTC timestamps locate records; charged elapsed time and remaining time come from the clock returns. Diagram arrows indicate recorded call order, not dependencies, elapsed durations, or a guarantee that asynchronous calls did not overlap. Native command events record completion, which is not necessarily launch time.

For Blender, the notification was injected through the gateway. Its successful-response receipt is retained separately instead of presenting it as a native user message.

## Files in Each Case

| File | Contents |
| :--- | :--- |
| `README.md` | Initial plan, plan revisions, complete call-chain diagrams, and interpretation |
| `tool_calls.md`, `calls/` | Every top-level tool invocation and matched return, with source lines and timestamps |
| `native_events.md`, `native_events/` | Every recorded command execution, file change, image-view event, and MCP event |
| `tool_chain.html` | Self-contained interactive viewer for the calls, messages, and native events |
| `tool_chain.json` | Machine-readable records, coverage counts, notification, and explicit omissions |
| `evidence.md`, `records.json` | Selected source excerpts used in the plan comparisons, plus notification provenance |

The chains were extracted from the original native JSONL logs, not compressed Judge inputs. Arguments and textual returns are retained without model-generated summaries or length-based truncation. If the original log itself contains truncated output, it remains truncated; missing text is not reconstructed. Binary image payloads are omitted with their lengths and hashes. Duplicate message encodings, reasoning records, system instructions, token metadata, and final responses are outside this tool-chain release. Task-visible feedback is retained; separate hidden graders and result files are not distributed.

## Selection and Interpretation

These three runs were selected for recoverable plans, explicit responses to the budget change, and inspectable tool records. They illustrate different execution adjustments, not benchmark-wide frequencies or optimal policies. The 2048 run eventually reaches `game_over=True`; configuration repair retains only Stage A; the Blender run contains a rejected planning call and a nonzero build-wrapper exit code. These outcomes remain visible.

The records do not establish that the budget change alone caused every subsequent action: there is no matched continuation from the same intermediate state under the original budget. Only these selected tool-call sequences and the four existing short excerpts are released, not the full experimental trajectory collection, task assets, aggregate results, or Judge ratings.
