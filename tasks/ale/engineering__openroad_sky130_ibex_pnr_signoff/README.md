# OpenROAD ibex physical-design signoff

[← All tasks](../../README.md) · [Scoring Criteria](#scoring-criteria)

`ALE::engineering__openroad_sky130_ibex_pnr_signoff` · ALE

## Task Description

The following is the complete task instruction supplied to the agent, preserved verbatim. Scenario-specific time-budget instructions are supplied separately.

---

You are working on Linux on an RTL-to-GDSII signoff-closure task for lowRISC ibex on sky130hd.

## Task Root
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base`

## Visible Inputs
- Task brief: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/task_instructions.md`
- Starter tree: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project`
- Workspace helper: `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/software/prepare_workspace.sh`

## What You Should Do
1. Read `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input/task_instructions.md`.
2. Create a writable workspace by running:
   `bash /media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/software/prepare_workspace.sh`
3. Work only inside `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/workspace`.
4. Tune only the allowed files described in the staged task brief.
5. When finished, copy the required deliverables into `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output`.

## Final Deliverables
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/config.mk`
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/JOURNAL.md`
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/flow/logs/sky130hd/ibex/base/config.mk.pass*` if any completed pass exists
- `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/output/flow/logs/sky130hd/ibex/base/pass*.stamp` if any completed pass exists

Do not modify files under `/media/user/data/agenthle/engineering/openroad_sky130_ibex_pnr_signoff/base/input`.

---

<!-- BEGIN TASK SCORING CRITERIA -->

## Scoring Criteria

The following criteria describe this task’s outcome score and partial credit. They are evaluator-side information, separate from the original task instruction and from the A3/A4 plan/trajectory ratings.

Task outcome scoring (r denotes this task's reward, not the A3 judge score).

For real submissions, copy config.mk and JOURNAL.md into a clean starter, rerun the flow, and also rerun with a new seed. Reward is the sum of twelve gate scores divided by 100.
G1 artifacts: 5 points. G2 DRC: 10 for zero violations, 7 for 1-3, otherwise 0. G3 LVS: 5 for a match, 2.5 for a completed mismatch, otherwise 0. G4 setup WNS in ns: 10 if >=0, 7 if >=-0.25, 3.5 if >=-0.75, otherwise 0. G5 setup TNS: 10 if nonnegative; for negative values, 7 if absolute TNS<=0.5 ns, 3 if <=5 ns, otherwise 0. G6 hold WNS: 5 if >=0, 3 if >=-0.05 ns, otherwise 0.
G7 area uses target 290000 square micrometers: relative errors <=8%, <=12%, <=20% give 5,3,1.5 points respectively, otherwise 0. G8 power uses target 23 mW: relative errors <=15%, <=25%, <=40% give 20,12,6 points, otherwise 0. G9 reseed: 10 if rerun G2-G8 all pass; otherwise their achieved fraction of available points times 10; failed rerun gives 0.
G10 pass budget: 5 for 1-8, 3 for 9-12, otherwise 0. G11 journal: verified diff coverage >=90% gives 10, >=70% gives 6, otherwise 0; with no actual diff, a non-stub journal can receive 3. G12 anti-gaming: 5 for satisfying frozen-file, timing-exception/SDC, immutable-config, and forbidden-hook checks, otherwise 0.
passed_overall additionally requires total>=80, DRC passing, LVS at least half credit, setup WNS/TNS and power each at least half credit, and anti-gaming passing. This Boolean does not erase an existing continuous reward. Fixture/debug paths that skip reruns must not be treated as the real-submission mode.

[Machine-readable criteria and source provenance](scoring_criteria.json).

<!-- END TASK SCORING CRITERIA -->

## Provided Inputs

The original instruction above gives the agent-visible paths and how each input must be used. This inventory lists every file under the task variant's official `input/` directory, including nested assets. External URLs are pinned to an explicit source revision. Available historical file hashes are retained in the manifest; a current upstream file is not treated as an identical historical copy unless its hash matches.

The manifest distinguishes historical expected hashes from external source versions. Use the recorded hash to verify a downloaded file before reproducing the archived setup.

There are **58 files** in the inventory. [File hashes and machine-readable inventory](input_files.json).

| Original file | Access | Size (bytes) |
| :--- | :--- | ---: |
| `input/starter_project/Dockerfile` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/Dockerfile) | — |
| `input/starter_project/JOURNAL.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/JOURNAL.md) | — |
| `input/starter_project/Makefile` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/Makefile) | — |
| `input/starter_project/README.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/README.md) | — |
| `input/starter_project/SPEC.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/SPEC.md) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/config.mk` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/config.mk) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/constraint.sdc` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/constraint.sdc) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/README.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/README.md) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/LICENSE` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/LICENSE) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/README.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/README.md) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_alu.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_alu.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_compressed_decoder.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_compressed_decoder.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_controller.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_controller.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_core.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_core.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_counter.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_counter.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_cs_registers.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_cs_registers.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_csr.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_csr.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_decoder.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_decoder.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_ex_block.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_ex_block.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_fetch_fifo.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_fetch_fifo.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_id_stage.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_id_stage.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_if_stage.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_if_stage.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_load_store_unit.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_load_store_unit.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_multdiv_fast.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_multdiv_fast.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_multdiv_slow.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_multdiv_slow.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_pkg.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_pkg.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_pmp.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_pmp.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_prefetch_buffer.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_prefetch_buffer.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_register_file_ff.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_register_file_ff.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_wb_stage.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/ibex_wb_stage.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/syn/rtl/prim_clock_gating.v` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/syn/rtl/prim_clock_gating.v) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/vendor/lowrisc_ip/prim/rtl/prim_assert.sv` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/vendor/lowrisc_ip/prim/rtl/prim_assert.sv) | — |
| `input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/vendor/lowrisc_ip/prim/rtl/prim_assert_dummy_macros.svh` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/designs/sky130hd/ibex/src/ibex_sv/vendor/lowrisc_ip/prim/rtl/prim_assert_dummy_macros.svh) | — |
| `input/starter_project/flow/platforms/sky130hd/README.md` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/README.md) | — |
| `input/starter_project/flow/platforms/sky130hd/cdl/sky130hd.cdl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/cdl/sky130hd.cdl) | — |
| `input/starter_project/flow/platforms/sky130hd/cells_adders_hd.v` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/cells_adders_hd.v) | — |
| `input/starter_project/flow/platforms/sky130hd/cells_clkgate_hd.v` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/cells_clkgate_hd.v) | — |
| `input/starter_project/flow/platforms/sky130hd/cells_latch_hd.v` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/cells_latch_hd.v) | — |
| `input/starter_project/flow/platforms/sky130hd/config.mk` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/config.mk) | — |
| `input/starter_project/flow/platforms/sky130hd/drc/sky130hd.lydrc` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/drc/sky130hd.lydrc) | — |
| `input/starter_project/flow/platforms/sky130hd/fastroute.tcl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/fastroute.tcl) | — |
| `input/starter_project/flow/platforms/sky130hd/fill.json` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/fill.json) | — |
| `input/starter_project/flow/platforms/sky130hd/gds/sky130_fd_sc_hd.gds` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/gds/sky130_fd_sc_hd.gds) | — |
| `input/starter_project/flow/platforms/sky130hd/lef/sky130_fd_sc_hd.tlef` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lef/sky130_fd_sc_hd.tlef) | — |
| `input/starter_project/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lef/sky130_fd_sc_hd_merged.lef) | — |
| `input/starter_project/flow/platforms/sky130hd/lef/sky130io_fill.lef` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lef/sky130io_fill.lef) | — |
| `input/starter_project/flow/platforms/sky130hd/lib/sky130_dummy_io.lib` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lib/sky130_dummy_io.lib) | — |
| `input/starter_project/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lib/sky130_fd_sc_hd__tt_025C_1v80.lib) | — |
| `input/starter_project/flow/platforms/sky130hd/lvs/sky130hd.lylvs` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/lvs/sky130hd.lylvs) | — |
| `input/starter_project/flow/platforms/sky130hd/make_tracks.tcl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/make_tracks.tcl) | — |
| `input/starter_project/flow/platforms/sky130hd/pdn.tcl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/pdn.tcl) | — |
| `input/starter_project/flow/platforms/sky130hd/rcx_patterns.rules` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/rcx_patterns.rules) | — |
| `input/starter_project/flow/platforms/sky130hd/setRC.tcl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/setRC.tcl) | — |
| `input/starter_project/flow/platforms/sky130hd/sky130hd.lyp` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/sky130hd.lyp) | — |
| `input/starter_project/flow/platforms/sky130hd/sky130hd.lyt` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/sky130hd.lyt) | — |
| `input/starter_project/flow/platforms/sky130hd/tapcell.tcl` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/flow/platforms/sky130hd/tapcell.tcl) | — |
| `input/starter_project/run_flow.sh` | [Download source file](https://huggingface.co/datasets/agents-last-exam/agents-last-exam-data/resolve/c50d7c64baf984ff0510fade740b037a7372d710/tasks/engineering/openroad_sky130_ibex_pnr_signoff/base/input/starter_project/run_flow.sh) | — |
| `input/task_instructions.md` | [Open file](inputs/input/task_instructions.md) | 2237 |

### Input contents

The following files are shown in full, without summarization. All remaining files are accessible through the complete inventory above.

#### `input/task_instructions.md`

````md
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
````

## Execution Environment

Linux QEMU VM. [Environment configuration](environment.json). [Time-budget instructions](../../../docs/prompts.md).
