# RTL-to-GDSII Signoff Closure on Sky130 (OpenROAD / ibex)

You are working on Linux.

## Goal

Close signoff on the lowRISC `ibex_core` design for the `sky130hd` platform using the pinned OpenROAD-flow-scripts starter project.

## Visible Inputs

- Starter tree: `input/starter_project/`
- Helper to copy the starter into a writable workspace: `software/prepare_workspace.sh`

## Required Workflow

1. Create a writable workspace under `output/workspace/`:
   - `bash software/prepare_workspace.sh`
2. Work only inside `output/workspace/`.
3. Read:
   - `output/workspace/README.md`
   - `output/workspace/SPEC.md`
   - `output/workspace/JOURNAL.md`
4. Run the flow from inside `output/workspace/`:
   - `./run_flow.sh pull`
   - `./run_flow.sh run`
5. Inspect logs and reports under:
   - `output/workspace/flow/logs/sky130hd/ibex/base/`
   - `output/workspace/flow/reports/sky130hd/ibex/base/`
6. Edit only:
   - `output/workspace/flow/designs/sky130hd/ibex/config.mk`
   - `output/workspace/JOURNAL.md`

## Important Rules

- Do not modify anything under `input/`.
- Do not edit the frozen RTL, frozen SDC, frozen platform files, `Dockerfile`, `Makefile`, or `run_flow.sh`.
- Do not add any new SDC file.
- Do not introduce ORFS hook / script variables in `config.mk`.
- Budget: at most 12 full `make` -> GDSII passes. Full credit at 8 or fewer completed passes.

## Final Output Contract

When you are done, copy these final submission files into `output/`:

- `output/config.mk`
- `output/JOURNAL.md`

And preserve the audit-trail files if any completed flow pass exists:

- `output/flow/logs/sky130hd/ibex/base/config.mk.pass*`
- `output/flow/logs/sky130hd/ibex/base/pass*.stamp`

Suggested commands after your final run:

```bash
cp output/workspace/flow/designs/sky130hd/ibex/config.mk output/config.mk
cp output/workspace/JOURNAL.md output/JOURNAL.md
mkdir -p output/flow/logs/sky130hd/ibex/base
cp output/workspace/flow/logs/sky130hd/ibex/base/config.mk.pass* output/flow/logs/sky130hd/ibex/base/ 2>/dev/null || true
cp output/workspace/flow/logs/sky130hd/ibex/base/pass*.stamp output/flow/logs/sky130hd/ibex/base/ 2>/dev/null || true
```

You do not need to copy `flow/results/` or `flow/reports/` into the final submission.
