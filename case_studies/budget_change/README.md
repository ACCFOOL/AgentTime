# Adapting to a Shortened Time Budget

[← AgentTime](../../README.md) · [Protocol](../../docs/protocol.md) · [Budget-update prompt](../../docs/prompts.md#budget-change-notification)

What changes when an agent starts with 60 minutes and, after 30 charged minutes, is left with only 15 minutes? These case studies place the original plan beside the agent's post-notice instructions, then inspect the tool calls and returns that establish what it actually did.

## Case Studies

| Task and configuration | Recorded response to the change | Evidence of preserved work |
| :--- | :--- | :--- |
| [2048 — Codex (Instructed)](search-and-checkpoint/README.md) | Change search width and horizon; commit an available result; replay a viable prefix before a short endgame search | Game returns confirm the replayed prefix retained a playable board; the achieved tile remains present at the final check |
| [Configuration repair — Codex (Instructed)](submit-completed-stage/README.md) | Reduce scope from stages A–E to completing and submitting Stage A | A tool return confirms snapshot `#0001`; subsequent status retains `A:PASSED` |
| [Blender reconstruction — Codex harness with Qwen](deliver-then-refine/README.md) | Move from diagnostic work to delivery, then refine the saved scene | Required files are listed before the refinement; the edit reopens the existing scene and the OBJ metadata remains stable |

Each case includes a plan comparison, a workflow diagram, selected tool arguments and responses, and links to timestamped source excerpts. The first two show explicit revisions of a timed plan. The Blender case shows a narrower form of adaptation: a change of immediate execution priority, without a replacement timed plan.

## How to Read the Comparisons

The evidence chain has five parts:

1. **Original intention:** the agent's initial plan or attempted planning-tool content.
2. **Situation at the update:** work already performed and the actual remaining allowance.
3. **Revised intention:** the agent's recorded response or subsequent revision.
4. **Implemented behavior:** tool calls, changed arguments, order of operations, and returned evidence.
5. **Preserved progress:** a saved snapshot, an applied game state, or existing task artifacts.

Original and revised text is quoted from records. Workflow diagrams and comparison tables are analyst summaries with source links. They are not newly generated plans attributed to the agent. A notification acknowledgment alone is not treated as evidence that a workflow changed.

## Timing and Notification

T3 starts with 3,600 charged seconds. After 1,800 charged seconds, the controller changes the total to 2,700 seconds. The intended remaining allowance therefore falls from 1,800 to 900 seconds. The actual notice states that the total budget has changed; the agent checks the remaining allowance through the clock tool. It need not contain the literal phrase “15 minutes.”

The examples preserve the recorded notice rather than replacing it with an idealized message. A clock read after delivery can show less than 900 seconds because execution has continued. Message timestamps are observation times; charged elapsed and remaining times come from the time helper, not subtraction of arbitrary wall-clock timestamps.

## Source Records

Each case directory contains:

| File | Contents |
| :--- | :--- |
| `README.md` | Task context, plan/workflow comparison, tool-call differences, and interpretation |
| `evidence.md` | Readable source excerpts with record IDs, timestamps, and original line numbers |
| `records.json` | The same selected evidence, including native-source SHA-256 and exact fragment offsets |

Tool evidence was checked against native JSONL, rather than inferred from compressed judge inputs. The Blender notice additionally has a gateway delivery receipt because it was injected outside the native assistant history. Some tool arguments and responses are excerpted; omissions are explicit. Fragments are evidence, not complete executable scripts. Source hashes and line numbers allow maintainers to locate the originals, which are not part of this release.

## Selection and Interpretation

The cases were selected from notice-confirmed budget-change runs for recoverable plans, explicit post-notice responses, and inspectable tool evidence. They illustrate different kinds of adaptation across task types; they are not a random sample or an estimate of how often agents adapt successfully.

Progress preservation does not imply complete success. The 2048 run eventually ends in a game-over state; the configuration task preserves only Stage A; and the Blender planning call is rejected by the harness, with one build wrapper returning a nonzero code. These details are retained in the case discussions rather than removed from the evidence.

The comparisons do not establish that the shortened budget alone caused each change or that the revised policy was optimal. There is no matched continuation of the same intermediate state under the original deadline. Full task datasets, complete trajectories, hidden grading materials, experimental scores, and judge ratings are not published here.
