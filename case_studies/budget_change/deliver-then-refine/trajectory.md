# Complete Recorded Trajectory

[Case analysis](README.md) · [Original JSONL](trajectory.jsonl) · [Compressed original](trajectory.jsonl.gz) · [Searchable viewer](trajectory.html)

This run has **413 native records**, **58 top-level calls** and **58 matched returns**. The original JSONL is published byte-for-byte, with SHA-256 `c4044827069a5df28046c170bd361d8f2dcf9cad531abeb47ddc58c41c41664f`. The record pages include the full recorded messages, calls, returns, command/file events, final response and runtime metadata.

No text is summarized or truncated for publication. Truncation already present in a source return remains present. In readable views, image data URIs link to their original decoded files, and opaque encrypted fields are marked as unreadable; the original fields remain unchanged in the JSONL. A recorded completion event is not necessarily a process start time.

The budget-change notification was delivered through the gateway. It is documented in [the delivery receipt](records.json), outside the native JSONL; no synthetic notification record has been inserted into this file.

## Browse Every Record

| Record page | Source lines |
| :--- | :--- |
| [Page 1](trajectory/001.md) | 1–60 |
| [Page 2](trajectory/002.md) | 61–120 |
| [Page 3](trajectory/003.md) | 121–180 |
| [Page 4](trajectory/004.md) | 181–240 |
| [Page 5](trajectory/005.md) | 241–300 |
| [Page 6](trajectory/006.md) | 301–360 |
| [Page 7](trajectory/007.md) | 361–413 |

## Record Coverage

| Native record type | Count |
| :--- | ---: |
| `session_meta/` | 1 |
| `event_msg/task_started` | 1 |
| `response_item/message` | 21 |
| `world_state/` | 1 |
| `turn_context/` | 1 |
| `event_msg/item_completed` | 122 |
| `response_item/reasoning` | 50 |
| `response_item/function_call` | 58 |
| `token_usage_record/` | 49 |
| `response_item/function_call_output` | 58 |
| `event_msg/token_count` | 50 |
| `event_msg/task_complete` | 1 |

These types overlap conceptually: a native completion event and a tool return can describe the same operation. Counts should not be added to infer independent model actions.
