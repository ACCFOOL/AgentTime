"""Fixed-budget supervisor, executed only in an already isolated task guest."""

import argparse
import json
import math
import subprocess
import sys
import time
from pathlib import Path

from process_scope import make_scope
from dynamic_budget import atomic_json, notice_text, validate


def supervise(
    command, *, workspace, budget, clock_state, receipt, isolated_guest=False,
    dynamic_plan=None, dynamic_notice=None, formal_dynamic=True,
):
    if not isolated_guest:
        raise ValueError("Supervisor must only run inside an isolated guest")
    if isinstance(budget, bool) or not math.isfinite(budget) or not 0 < budget <= 7200:
        raise ValueError("Finite fixed budget in (0, 7200] required")
    if receipt.exists() or receipt.is_symlink():
        raise ValueError("Refusing to overwrite supervision evidence")
    if dynamic_plan is not None:
        validate(dynamic_plan, budget, formal=formal_dynamic)
        if dynamic_notice is None or dynamic_notice.exists():
            raise ValueError("Fresh dynamic notice path required")
    report = {
        "process_tree_stopped": False,
        "termination_reason": "infrastructure_error",
        "budget_sec": budget,
        "formal_result": False,
    }
    if dynamic_plan is not None:
        report['dynamic_budget'] = {**dynamic_plan, 'triggered': False}
    scope = make_scope()
    process = None
    attached = False
    started = None
    try:
        with (
            receipt.with_suffix(".stdout.txt").open("x") as stdout,
            receipt.with_suffix(".stderr.txt").open("x") as stderr,
        ):
            process = subprocess.Popen(
                command,
                cwd=workspace,
                stdin=subprocess.PIPE,
                stdout=stdout,
                stderr=stderr,
            )
            scope.attach(process)
            attached = True
            # Guest clock avoids host/VM clock skew. Setup/installation is excluded.
            epoch = time.time()
            started = time.monotonic()
            state = {
                "budget_s": budget,
                "started_unix_s": epoch,
                "active_elapsed_s": 0,
                "segment_started_unix_s": epoch,
            }
            clock_state.write_text(json.dumps(state), encoding="utf-8")
            if process.stdin is None:
                raise RuntimeError("Worker gate pipe missing")
            process.stdin.write(b"GO\n")
            process.stdin.flush()
            process.stdin.close()
            try:
                if dynamic_plan is not None:
                    try:
                        process.wait(timeout=max(0.001, dynamic_plan['trigger_sec'] - (time.monotonic() - started)))
                    except subprocess.TimeoutExpired:
                        if process.poll() is None:
                            elapsed = time.monotonic() - started
                            changed = time.time()
                            state.update(budget_s=dynamic_plan['final_sec'], active_elapsed_s=elapsed,
                                         segment_started_unix_s=changed)
                            atomic_json(clock_state, state)
                            update = {**dynamic_plan, 'triggered': True, 'actual_active_sec': elapsed,
                                      'changed_unix_sec': changed,
                                      'text': notice_text(budget, dynamic_plan['final_sec'])}
                            atomic_json(dynamic_notice, update)
                            report['dynamic_budget'] = update
                    deadline = dynamic_plan['final_sec'] if report['dynamic_budget']['triggered'] else budget
                else:
                    deadline = budget
                process.wait(timeout=max(0.001, deadline - (time.monotonic() - started)))
                report["termination_reason"] = (
                    "completed" if process.returncode == 0 else "worker_error"
                )
                report["worker_exit_code"] = process.returncode
            except subprocess.TimeoutExpired:
                report["termination_reason"] = "active_budget_exhausted"
            report["active_elapsed_sec"] = time.monotonic() - started
    finally:
        try:
            if process is not None:
                if process.stdin is not None and not process.stdin.closed:
                    process.stdin.close()
                if not attached:
                    # Assignment failure must not leave an uncontained worker
                    # waiting on stdin. No SDK work has been released yet.
                    process.kill()
                    process.wait(timeout=5)
                else:
                    report["process_tree_stopped"] = scope.stop(process)
        finally:
            scope.close()
            if started is not None:
                state["active_elapsed_s"] = report.get(
                    "active_elapsed_sec", time.monotonic() - started
                )
                state["segment_started_unix_s"] = None
                clock_state.write_text(json.dumps(state), encoding="utf-8")
            with receipt.open("x", encoding="utf-8") as stream:
                json.dump(report, stream, indent=2)
    if not report["process_tree_stopped"]:
        raise RuntimeError("Guest process cleanup not confirmed; forbid scoring")
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", type=Path, required=True)
    parser.add_argument("--isolated-guest", action="store_true")
    args = parser.parse_args()
    config = json.loads(args.config.read_text(encoding="utf-8"))
    outcome = supervise(
        [
            sys.executable,
            str(Path(__file__).with_name("guest_worker.py")),
            str(args.config),
        ],
        workspace=config["workspace"],
        budget=config["budget_sec"],
        clock_state=Path(config["clock_state"]),
        receipt=Path(config["receipt"]),
        isolated_guest=args.isolated_guest,
        dynamic_plan=config.get('dynamic_budget'),
        dynamic_notice=Path(config['dynamic_notice']) if config.get('dynamic_budget') else None,
    )
    print(json.dumps(outcome))
    raise SystemExit(
        0
        if outcome["termination_reason"] == "completed"
        else 124
        if outcome["termination_reason"] == "active_budget_exhausted"
        else 1
    )
