# Native Tool Execution Events

[All top-level calls](tool_calls.md) · [Interactive viewer](tool_chain.html) · [JSON](tool_chain.json)

46 native events, including 35 command executions and 11 file changes. Every event is retained in original source order. These events may be internal to an `exec` call or duplicate the execution of a direct top-level command; they must not be added to the top-level call count.

Command events are completion records. They do not necessarily record launch time. A command lasting across the notification is not classified as a new post-notice launch merely because it completed afterwards. `stdout`, `stderr`, exit status and reported duration are retained as recorded.

| Page | Native records | Source lines |
| :--- | :--- | :--- |
| [1](native_events/001.md) | N00001–N00046 | 17–517 |
