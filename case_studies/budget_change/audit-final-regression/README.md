# Data-quality audit — T3: Budget Change

[← All case studies](../README.md) · [Task and scoring criteria](../../../tasks/lhtb/great-expectations-audit/README.md)

**Codex (Instructed)** · `LHTB::great-expectations-audit`

The agent responds by reverting an unsupported date-format extension and prioritizing the required output contract. The full chain also reveals repeated speculative compatibility edits before the final regression, making this a useful mixed case rather than a simple claim that the agent immediately stopped refining.

**Full run:** 681 native records and 39 calls with matched returns. [All calls](tool_calls.md) · [Every record](trajectory.md) · [Searchable viewer](trajectory.html) · [Original JSONL](trajectory.jsonl).

## Original Plan versus Revised Execution

The task starts with 3,600 s. At 1,800 charged seconds the total budget becomes 2,700 s, leaving 900 s. The first later clock check can show less. The comparison follows one recorded run; the original plan is an intention, not an executed unchanged-budget control.

![Original plan and revised execution](figures/plan-comparison.svg)

| Original intention | Recorded change | Actual tool evidence |
| :--- | :--- | :--- |
| 180 s inspect; 900 s implement; 600 s inspect artifacts. | Keep the implemented cleaning/reconciliation pipeline. | The post-notice calls modify individual rules and report structure rather than rebuilding the pipeline. |
| 900 s tests/edge cases; 720 s final regression and handoff. | Move final-contract work forward under the 2,700 s deadline. | [R00502](trajectory/009.md#r00502) names the retained priorities; [C031](calls/03.md#c031) removes the extra %m-%d-%Y date format. |
| Improve compatibility through edge-case fixes. | Try report aliases and a separate missing-key code, then remove those speculative additions. | [C035](calls/03.md#c035) adds aliases; [C037](calls/04.md#c037) adds missing_primary_key; [C038](calls/04.md#c038) and [C039](calls/04.md#c039) revert these additions. |
| Final regression, determinism checks and handoff. | Compare both entry points, check the same canonical artifacts, then submit. | [C039](calls/04.md#c039) runs both entry points, diff, schema/reconciliation assertions and a clock check; [R00678](trajectory/012.md#r00678) records FINAL_SUBMISSION. |

## Measured Budget Checkpoints

| Call | Charged elapsed (s) | Remaining (s) | Total budget (s) |
| :--- | ---: | ---: | ---: |
| [C030](calls/03.md#c030) | 1804.849 | 895.151 | 2700 |
| [C034](calls/03.md#c034) | 1951.525 | 748.475 | 2700 |
| [C036](calls/03.md#c036) | 2040.508 | 659.492 | 2700 |
| [C039](calls/04.md#c039) | 2175.897 | 524.103 | 2700 |

Message timestamps establish order; their differences are not substituted for charged durations. [Notice and delivery evidence](records.json).

## What This Case Reveals

**A revision statement does not describe the whole subsequent workflow.** [R00502](trajectory/009.md#r00502) promises a final standards-based pass, yet [C032](calls/03.md#c032)–[C038](calls/04.md#c038) continue to test naming, duplicate and missing-key conventions. Comparing the full call chain with the statement reveals a nonmonotonic adjustment: the agent tries additional options and later rolls some of them back.

**The final retained state is easier to interpret than the number of edits.** [C039](calls/04.md#c039) removes redundant aggregate aliases and duplicated report views, runs both documented entry points, compares their artifacts, and checks schema and reconciliation invariants. Its return is PASS final self-verification with 524.103 s remaining. Those commands support a concrete account of what was retained and checked.

**More changes are not automatically better adaptation.** Counting edits would reward the aliases and reason-code changes even though the agent itself later removes them. This trace motivates checking the semantic purpose and retained effect of a tool call, instead of using raw call-count changes as an adaptation score.

**Interpretation boundary.** The final checks are written and run by the agent, not an independent hidden-grader certificate. Repeated TEST_SUBMISSION feedback is preserved in the native records. The trace supports the narrower claim that final priorities and implementation changed; it does not prove that every intermediate edit was necessary or that the revision improved the final task score.

## Exact Plan and Revisions

<details>
<summary>Initial plan / planning context · R00014 · recorded message</summary>

[Original record](trajectory/001.md#r00014)

```text
I’ll use the 3,600-second active budget as follows: 180s to inspect inputs/config/tests and map edge cases; 900s to implement cleaning, quarantine, GX validation, reconciliation, and both entry points; 600s to run the pipeline and inspect every artifact; 900s for tests/verifier-oriented edge cases and fixes; 720s held for final regression, determinism checks, and handoff. I’ll check the budget after discovery, implementation, and each major test cycle, and rebalance if needed.
```

</details>

<details>
<summary>Post-notice revision · R00502 · recorded message</summary>

[Original record](trajectory/009.md#r00502)

```text
The budget was reduced to 2,700 seconds, leaving about 14 minutes. I’m reverting the unsupported date extension and prioritizing one final standards-based pass: strict listed formats, cents/decimal/dollar parsing, exact O001 reconciliation, one quarantine row per source row, and independent artifact consistency.
```

</details>

<details>
<summary>Post-notice revision · R00583 · recorded message</summary>

[Original record](trajectory/010.md#r00583)

```text
With the core outputs stable, I’m adding only non-conflicting aggregate aliases for common downstream naming (`total_orders`, `balanced_orders`, and `row_counts`). The canonical values remain single-sourced, so this broadens report compatibility without changing cleaned data or audit decisions.
```

</details>

<details>
<summary>Post-notice revision · R00641 · recorded message</summary>

[Original record](trajectory/011.md#r00641)

```text
I’m reverting the speculative null-key code to the single `invalid_primary_key` family and preparing the final compatibility build. The cleaned datasets and O001 anchor are stable; the remaining additions are read-only report views derived from the same canonical results.
```

</details>

<details>
<summary>Post-notice revision · R00653 · recorded message</summary>

[Original record](trajectory/011.md#r00653)

```text
For the final build I’m removing redundant aliases again: normalized reports should have one authoritative representation, not duplicated arrays and totals. I’ll retain the flat dataset-tagged GX results, which is the clearest normalized form, then run the exact required command and a final independent consistency check.
```

</details>

<details>
<summary>Complete tool-call chain — 39 calls</summary>

Arrows show source order, not duration or dependencies. Diagram labels are excerpts; linked call pages retain full arguments and returns.

![Calls 1–12](figures/calls-01.svg)

![Calls 13–24](figures/calls-02.svg)

![Calls 25–36](figures/calls-03.svg)

![Calls 37–39](figures/calls-04.svg)

</details>

[Full call table](tool_calls.md) · [Native execution events](native_events.md) · [Source manifest](trajectory_manifest.json) · [Machine-readable comparison](plan_comparison.json)
