"""Run the unmodified official grader against the immutable world submission."""
import asyncio
import fcntl
import json
import math
import shutil
import sys
import uuid
from pathlib import Path

from common import BASE, HERE, STORE, read, write
from apex_environment import pack_state

sys.path.insert(0, '/srv/agenttime/Experiment/BiomniBench-DA/ScoredPilot')
from native_host_verifier import budget_verdict, frozen_submission


async def native_grade(entry, private, image):
    logs = private / 'output'; logs.mkdir()
    name = 'apex-verifier-' + uuid.uuid4().hex[:12]
    args = ['docker', 'run', '--rm', '--name', name, '--network', 'bridge', '--cpus', '2', '--memory', '4g',
            '--pids-limit', '256', '--cap-drop', 'ALL', '--security-opt', 'no-new-privileges',
            '-v', f'{entry["source"]}/tests:/tests:ro',
            '-v', f'{private / "agent"}:/logs/agent:ro', '-v', f'{private / "world"}:/logs/world:ro',
            '-v', f'{logs}:/logs/verifier', '-v', f'{HERE / "judge_entry.py"}:/judge_entry.py:ro',
            '-v', '/root/.config/biomni/bianxie-api-key:/run/secrets/judge-key:ro',
            image, 'python3', '/judge_entry.py']
    write(private / 'command.json', args)
    p = await asyncio.create_subprocess_exec(*args, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        stdout, stderr = await asyncio.wait_for(p.communicate(), timeout=1800)
        (private / 'stdout.txt').write_bytes(stdout); (private / 'stderr.txt').write_bytes(stderr)
        if p.returncode:
            raise RuntimeError('Official grader failed; inspect private logs')
    finally:
        cleanup = await asyncio.create_subprocess_exec('docker', 'rm', '-f', name, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
        await cleanup.communicate()
        if p.returncode is None:
            p.kill(); await p.wait()
    result = read(logs / 'reward.json')
    score = result.get('reward')
    if isinstance(score, bool) or not isinstance(score, (float, int)) or not math.isfinite(score) or not 0 <= score <= 1:
        raise ValueError('Invalid native score')
    return result


def install(entry, plan, batch):
    from harbor.trial.trial import Trial
    from harbor.models.verifier.result import VerifierResult

    async def verify(trial):
        if trial.result.task_name.rsplit('/', 1)[-1] != entry['task']:
            raise ValueError('Wrong task for private grader')
        exc = trial.result.exception_info
        if exc and exc.exception_type != 'AgentTimeoutError':
            raise RuntimeError('Agent infrastructure error is not a zero score')
        budget = budget_verdict(trial.result.agent_result.metadata or {})
        control = Path(entry['control']); private = control / 'verification'; private.mkdir(mode=0o700)
        frozen = frozen_submission(trial, entry['scope']).parent.parent
        (private / 'agent').mkdir(); (private / 'world').mkdir()
        shutil.copy2(trial._trial_paths.agent_dir / 'trajectory.json', private / 'agent/trajectory.json')
        if entry['needs_snapshot']:
            shutil.copy2(control / 'world/initial_snapshot.tar.gz', private / 'world/initial_snapshot.tar.gz')
            await asyncio.to_thread(pack_state, frozen / 'world-state', private / 'world/final_snapshot.tar.gz')
        with (batch / 'verifier.lock').open('a') as lock:
            while True:
                try:
                    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB); break
                except BlockingIOError: await asyncio.sleep(0.2)
            result = await native_grade(entry, private, plan['images']['verifier']['id'])
        score = result['reward']
        outcome = {'status': 'scored', 'score': score, **budget, 'timed_out': budget['deadline_failed'],
                   'judge_model': plan['judge_model'], 'official_judge_version_equivalence_verified': False,
                   'native_rewards': result, 'frozen_world_state': str(frozen / 'world-state')}
        write(private / 'outcome.json', outcome)
        write(trial._trial_paths.verifier_dir / 'reward.json', {'score': score})
        trial.result.verifier_result = VerifierResult(rewards={'score': score})
    Trial._verify_with_retry = verify
