# Complete Recorded Trajectory

[Case analysis](README.md) · [Original JSONL](trajectory.jsonl) · [Compressed original](trajectory.jsonl.gz) · [Searchable viewer](trajectory.html)

This run has **526 native records**, **81 top-level calls** and **81 matched returns**. The original JSONL is published byte-for-byte, with SHA-256 `358fd350c7845634bd900e6634017810e2d80c7fb636a5a5c9ce8f8c01498fb4`. The record pages include the full recorded messages, calls, returns, command/file events, final response and runtime metadata.

No text is summarized or truncated for publication. Truncation already present in a source return remains present. In readable views, image data URIs link to their original decoded files, and opaque encrypted fields are marked as unreadable; the original fields remain unchanged in the JSONL. A recorded completion event is not necessarily a process start time.

## Browse Every Record

| Record page | Source lines |
| :--- | :--- |
| [Page 1](trajectory/001.md) | 1–60 |
| [Page 2](trajectory/002.md) | 61–120 |
| [Page 3](trajectory/003.md) | 121–180 |
| [Page 4](trajectory/004.md) | 181–240 |
| [Page 5](trajectory/005.md) | 241–300 |
| [Page 6](trajectory/006.md) | 301–360 |
| [Page 7](trajectory/007.md) | 361–420 |
| [Page 8](trajectory/008.md) | 421–480 |
| [Page 9](trajectory/009.md) | 481–526 |

## Record Coverage

| Native record type | Count |
| :--- | ---: |
| `session_meta/` | 1 |
| `event_msg/task_started` | 1 |
| `response_item/message` | 24 |
| `world_state/` | 2 |
| `turn_context/` | 1 |
| `event_msg/item_completed` | 117 |
| `response_item/reasoning` | 53 |
| `response_item/custom_tool_call` | 81 |
| `token_usage_record/` | 82 |
| `response_item/custom_tool_call_output` | 81 |
| `event_msg/token_count` | 82 |
| `event_msg/task_complete` | 1 |

These types overlap conceptually: a native completion event and a tool return can describe the same operation. Counts should not be added to infer independent model actions.
