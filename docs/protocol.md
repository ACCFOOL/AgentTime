# Time-budget protocol

AgentTime asks whether an agent's choices match the time actually available. Task skill alone does not establish this: an agent can produce a good artifact while misestimating its work or missing a deadline.

| Scenario | Initial allowance | Change | Final allowance |
|---|---:|---|---:|
| Tight | 600 s | none | 600 s |
| Tight | 1800 s | none | 1800 s |
| Ample | 7200 s | none | 7200 s |
| Budget change | 3600 s | at 1800 charged seconds | 2700 s |

These are separate task runs. A 10-minute run is not a snapshot extracted from a 120-minute run.

**Charged clock.** Planning, inference, ordinary tool execution, retries, agent-run testing and waiting consume budget. Controller-authorized evaluator verification can pause the charged clock. Wall-clock differences between messages are not automatically charged durations and do not identify which tool consumed time. The execution helper `.ale/time_budget.py` reports the current budget state.

**Initial plan.** The plan should identify subtasks and time allocations before substantive execution. Prompt variants determine how explicitly monitoring and revision are requested; the presence of a plan does not establish that its schedule is feasible.

**Submission.** Some packages permit intermediate verification with `<TEST_SUBMISSION>` and continued work if time remains. `<FINAL_SUBMISSION>` ends those continuation tasks. Non-continuation packages use their own final artifact contract and do not require an invented marker. Do not infer this mode from a source collection name alone.

**Budget change.** At 30 minutes, a 60-minute run is told that the total allowance is now 45 minutes. It has 15 minutes left, rather than 30. Controller state and notification delivery must agree; a run completed before minute 30 is not evidence of adaptation to the change.

**What to observe.** Punctuality uses the charged execution endpoint; time estimation compares planned and actual subtask durations; allocation concerns the priorities of the initial schedule; adaptation concerns subsequent choices when progress or available time diverges from the plan; time-use efficiency compares outcomes across matched runs. The released excerpts illustrate these distinctions but do not supply complete scoring evidence or numerical metric implementations.
