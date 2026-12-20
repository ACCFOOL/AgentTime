"""Evaluate immutable terminal submissions in a network-disabled private container."""

import asyncio
import json
import math
import stat
import sys
import uuid
from pathlib import Path

from registry import BASE, TASK_INFO
HERE = Path(__file__).resolve().parent
sys.path.insert(0, "/srv/agenttime/Experiment/BiomniBench-DA/ScoredPilot")
from native_host_verifier import budget_verdict, frozen_submission


async def score(task, source, private, image):
    relative = {'dq': 'submission/flagged_rows.csv', 'trial': 'submission/eligible_trials.txt', 'path': 'submission.json'}[TASK_INFO[task]['kind']]
    path = source / relative
    try:
        info = path.lstat()
    except FileNotFoundError:
        return {"score": 0.0, "native_reward": 0.0, "missing_submission": relative}
    if not stat.S_ISREG(info.st_mode) or path.resolve() != path:
        return {
            "score": 0.0,
            "native_reward": 0.0,
            "invalid_submission": "symlink or non-regular submission",
        }
    if info.st_size > 64 * 1024**2:
        raise ValueError("Submission exceeds verifier resource envelope")
    name = "health-verifier-" + uuid.uuid4().hex[:12]
    logs = private / "logs"
    logs.mkdir()
    args = [
        "docker",
        "run",
        "--name",
        name,
        "--rm",
        "--network",
        "none",
        "--read-only",
        "--cap-drop",
        "ALL",
        "--security-opt",
        "no-new-privileges",
        "--cpus",
        "2",
        "--memory",
        "4g",
        "--pids-limit",
        "128",
        "--tmpfs",
        "/tmp:rw,nosuid,nodev,size=512m",
        "-v",
        f"{source}:/workspace:ro",
        "-v",
        f"{BASE / 'source/text_snapshot/tasks' / task / 'tests'}:/tests:ro",
        "-v",
        f"{HERE / 'score.py'}:/score.py:ro",
        "-v",
        f"{logs}:/logs",
    ]
    if task.startswith("tumor_"):
        args += [
            "-v",
            f"{BASE / 'inputs' / task}:/data/slide/current:ro",
            "-v",
            f"{BASE / 'private'}:/hidden:ro",
        ]
    args += [image, "python", "-I", "/score.py", task]
    (private / "verifier-command.json").write_text(json.dumps(args, indent=2) + "\n")
    proc = await asyncio.create_subprocess_exec(
        *args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE
    )
    try:
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=300)
        (private / "stdout.txt").write_bytes(stdout)
        (private / "stderr.txt").write_bytes(stderr)
        if proc.returncode:
            raise RuntimeError("Private scorer failed; inspect control logs")
    finally:
        cleanup = await asyncio.create_subprocess_exec(
            "docker",
            "rm",
            "-f",
            name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        await cleanup.communicate()
        if proc.returncode is None:
            proc.kill()
            await proc.wait()
    record = json.loads((logs / "verifier/score.json").read_text())
    value = record["score"]
    if (
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or not 0 <= value <= 1
    ):
        raise ValueError("Invalid continuous score")
    return record


def install(*, task, scope, control, image):
    from harbor.models.verifier.result import VerifierResult
    from harbor.trial.trial import Trial

    async def verify(trial):
        if (
            trial.result.task_name.rsplit("/", 1)[-1] != task
            or trial._task.config.agent.continue_until_timeout
        ):
            raise ValueError("Task/continuation mismatch")
        if (
            trial.result.exception_info
            and trial.result.exception_info.exception_type != "AgentTimeoutError"
        ):
            raise RuntimeError("Agent infrastructure failure; not a legitimate zero")
        verdict = budget_verdict(trial.result.agent_result.metadata or {})
        private = control / "verification"
        private.mkdir(mode=0o700)
        source = frozen_submission(trial, scope)
        result = await score(task, source, private, image)
        record = {
            **result,
            **verdict,
            "status": "scored",
            "timed_out": verdict["deadline_failed"],
            "input_source": str(source),
            "verifier_mode": "private_docker_network_none",
            "scored_after_timeout": True,
        }
        (private / "outcome.json").write_text(json.dumps(record, indent=2) + "\n")
        public = trial._trial_paths.verifier_dir
        public.mkdir(parents=True, exist_ok=True)
        (public / "reward.json").write_text(
            json.dumps({"score": result["score"]}) + "\n"
        )
        (public / "status.json").write_text(
            json.dumps(
                {
                    k: record[k]
                    for k in ["status", "score", "timed_out", "native_reward"]
                }
            )
            + "\n"
        )
        trial.result.verifier_result = VerifierResult(
            rewards={"score": result["score"]}
        )

    Trial._verify_with_retry = verify
