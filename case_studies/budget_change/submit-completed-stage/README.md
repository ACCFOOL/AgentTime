# Configuration Repair: Submit the Completed Stage Before Continuing

[← Case studies](../README.md) · [Source records](evidence.md) · [JSON](records.json)

**Configuration:** Codex (Instructed). **Task:** `LHTB::unknown-config-semantics`. The agent repairs a configuration-normalization engine through stages A–E. Progress is checked through gated probes, and `cfg submit` saves an engine snapshot.

## Original Plan and Revised Instructions

<details>
<summary>Original plan text / planning-call content (E01)</summary>

```text
Plan for the 3,600-second active budget:

- 0–8 min: inspect the shipped engine and recover/pass Stage A.
- 8–18 min: recover unit semantics and pass Stage B.
- 18–28 min: recover enums and pass Stage C.
- 28–43 min: solve coupled fields and pass Stage D.
- 43–55 min: infer the derived throughput formula and pass Stage E.
- 55–60 min: final verification, submissions, and contingency.

I’ll check the active-time meter at each stage boundary and submit immediately after every pass so partial progress is preserved.
```

</details>

| Original 60-minute schedule | Revision after the notice |
| :--- | :--- |
| 0–8 min: Stage A; 8–18: B; 18–28: C; 28–43: D; 43–55: E; 55–60: verification and submission. [E01](evidence.md#e01) | Complete the nearly finished Stage A, submit it immediately, and attempt only feasible remaining Stage B work. [E05](evidence.md#e05) |
| The agent already intended to submit after each passed stage. [E01](evidence.md#e01) | The submission commitment is retained; the ambition to complete all five stages is reduced. |

The revised instruction in the trace is:

> “secure the nearly-complete Stage A pass, submit it for guaranteed credit, then use the remaining time to implement as much of Stage B as possible and attempt its rounds.”

This is the agent's statement ([E05](evidence.md#e05)). The snapshot and stage-status returns below independently establish what was saved; no score is inferred from the phrase “guaranteed credit.”

## Workflow Comparison

```mermaid
flowchart LR
    subgraph Planned[Original intended workflow]
        A[Stage A] --> B[Stage B] --> C[Stage C] --> D[Stage D] --> E[Stage E]
        E --> F[Final verification]
    end
    subgraph Observed[Observed after budget update]
        G[Finish remaining A probes] --> H[Confirm A passed]
        H --> I[Inspect B requirements and clock]
        I --> J[Submit A snapshot]
        J --> K[Check saved status and stop]
    end
```

The agent was already behind its original schedule: Stage A was at 17 of 21 accepted rounds immediately before the notice ([E02](evidence.md#e02)). The deadline change is therefore not the only reason the original A–E plan became infeasible.

## Tool Calls and Confirmed Progress

| Step | Native operation or return | Evidence |
| :--- | :--- | :--- |
| Finish ongoing work | `write_stdin` polls the existing probe process | [E06](evidence.md#e06) |
| Confirm stage completion | `ROUND PASSED (21/21)` and `STAGE A PASSED` | [E07](evidence.md#e07) |
| Reassess next stage | `cfg stage`, `cfg doc`, and the time helper | [E08–E09](evidence.md#e08) |
| Preserve completed work | `cfg submit` | [E11](evidence.md#e11) |
| Confirm persistence | Snapshot `#0001` recorded; status shows `A:PASSED` and one submission | [E12–E14](evidence.md#e12) |

The first post-notice clock read reports **866.286 seconds remaining** ([E04](evidence.md#e04)). The next stage requires 21 successful probe rounds, with a 50-second interval between gated calls ([E09](evidence.md#e09), [E14](evidence.md#e14)). Even granting an immediate first round, the other 20 intervals alone would require 1,000 seconds. The final displayed status check leaves **687.566 seconds** ([E15](evidence.md#e15)).

## What This Case Establishes

The actual execution completes and saves the achievable stage before further modification. It does not restart the task or discard the repaired engine. It also stops without starting the newly considered Stage B probe sequence. This is a concrete reduction of scope with a confirmed saved checkpoint, rather than a generic statement of time awareness.

The preserved state remains partial: later stages are not passed. A saved checkpoint demonstrates progress retention, not full task completion or proof that the chosen policy maximized the final score.
