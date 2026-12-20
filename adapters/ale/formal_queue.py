"""Fresh Qwen four-setting queue; isolated workers and immutable input snapshots."""
import argparse
import asyncio
import copy
from contextlib import ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import time

ROOT = Path('/srv/agenttime')
CACHE = ROOT / 'Experiment/Environments/Caches'
ADAPT = CACHE / 'qwen-adaptation-20260925'
OLD = CACHE / 'qwen38flash-resume-p5-v2-20260925'
OLD_OUTPUT = ROOT / 'Results/ALE/Logs/qwen38flash-resume-p5-v2-20260925'
PREDECESSOR = CACHE / 'qwen38flash-plan-four-20261014'
BASE = CACHE / 'qwen38flash-plan-remaining-offline-20261014'
OUTPUT = ROOT / 'Results/ALE/Logs/qwen38flash-plan-remaining-offline-20261014'
RUNNER = CACHE / 'relay-capacity-fix-20260923/run.sh'
CODE = Path(__file__).resolve().parent
sys.path.insert(0, str(CODE))
from qm9_resources import install, TASK as QM9, patched_row
install()
from compact_resources import MEMORY_MB, PROFILE
sys.path.insert(0, str(CODE))
from qwen_trial import QwenTrial, treated_config
from setup_credentials import PRIVATE, load_config
from prompt_contract import append_simple_fixed, append_simple_dynamic
from harbor.models.trial.config import TrialConfig
from harbor.models.task.task import Task
from Experiment.ALE.HarborMigration import budget_queue as q
from additional_queue import Admission

SETTINGS = {1800: '30min', 7200: '2hour', 3600: 'decrease'}
q.BUDGET_BARRIERS = tuple(SETTINGS)
MAX_PARALLEL = 5
EXTRA_HEADROOM_MB = 4096

def sha(path):
    if path.is_symlink() or not path.is_file():
        raise RuntimeError('Missing or unsafe frozen input: ' + str(path))
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read(path):
    return json.loads(path.read_text())

def write(path, value):
    q._atomic_write_json(path, value)

def record(row, index=0):
    return q._validate_record(row, index=index, manifest_dir=BASE, production=False,
        host_capacity=q.HostCapacity.current(), queue_profile=PROFILE)

def make_trial(row):
    config = TrialConfig.model_validate(row['trial_config'])
    if row['budget_sec'] == 3600 and config.agent.import_path:
        # The frozen historical decrease config names a Codex-only wrapper.
        # Validate against its fixed-budget predecessor, then let Qwen own the
        # dynamic clock. Never import short_runtime: it patches Codex globally.
        expected = {'short_runtime:LinuxDynamic', 'short_runtime:WindowsDynamic'}
        if config.agent.import_path not in expected:
            raise RuntimeError('Unexpected historical dynamic wrapper')
        baseline = read(CACHE / 'codex-short-prompt-2hour-20260924/manifest.json')['trials']
        fixed = next(x for x in baseline if x['task_id'] == row['task_id'])
        config.agent.import_path = fixed['trial_config']['agent']['import_path']
        if config.agent.import_path != 'gated_runtime:GatedVmAgent':
            raise RuntimeError('Unexpected fixed-budget predecessor')
    key = q._record_key(row['task_id'], row['budget_sec'])
    return QwenTrial(config, output=OUTPUT / 'trials', trial_name=key,
        channels=BASE / 'channels', budget=row['budget_sec'],
        dynamic_budget=row['budget_sec'] == 3600, quota_stop_file=BASE / 'quota-stop.json')

def prepare():
    if BASE.exists() or OUTPUT.exists():
        raise RuntimeError('Refusing existing queue or result directory')
    load_config(PRIVATE / 'credentials.json')
    previous_plan = read(PREDECESSOR / 'plan.json')
    previous_status = read(PREDECESSOR / 'status.json')
    assert previous_status['event'] == 'awaiting_10min_review' and not previous_status['running']
    assert len(previous_status['completed']) == 12 and len(previous_status['pending']) == 36
    assert all(x['budget'] == 600 and x['fatal'] is False for x in previous_status['completed'])
    assert not Path('/proc', str(previous_status['pid'])).exists(), 'Previous scheduler still exists'
    for name, expected in previous_plan['input_hashes'].items():
        assert sha(Path(name)) == expected, 'Historical input changed: ' + name
    # Only previously pending settings; completed runs and source inputs stay untouched.
    inventory = ROOT / 'Experiment/ALE/ALE_TASK_EXECUTION.md'
    selected = set(re.findall(r'`([a-z_]+/[a-z0-9_]+)`', inventory.read_text()))
    assert selected == set(MEMORY_MB) and len(selected) == 12
    rows, hashes = [], {str(inventory):sha(inventory), str(RUNNER):sha(RUNNER)}
    for path in (PREDECESSOR / 'plan.json', PREDECESSOR / 'status.json'):
        hashes[str(path)] = sha(path)
    for budget, setting in SETTINGS.items():
        source = CACHE / f'codex-short-prompt-{setting}-20260924/manifest.json'
        hashes[str(source)] = sha(source)
        source_rows = read(source)['trials']
        assert len(source_rows) == 12 and {r['task_id'] for r in source_rows} == selected
        for source_row in source_rows:
            row = patched_row(source_row) if source_row['task_id'] == QM9 else copy.deepcopy(source_row)
            # Profile identifier covers the whole mapping; only QM9's numeric
            # memory limit differs from the original compact source manifest.
            assert row['resource_profile'] == 'compact-6g-10g-v1'
            row['resource_profile'] = PROFILE
            env = row['trial_config']['environment']
            if env.get('import_path'):
                env['kwargs']['resource_profile'] = PROFILE
            r = record(row)
            prior = next(x for x in previous_status['pending'] if x['key'] == r.key)
            assert row == read(Path(prior['config'])), 'Unexpected task configuration change'
            assert r.budget_sec == budget and r.memory_mb == MEMORY_MB[r.task_id]
            assert r.trial_config.verifier.disable == (r.task_id == 'visual_media/uv_reproduction')
            rows.append(row)
    BASE.mkdir(mode=0o700)
    OUTPUT.mkdir(mode=0o700)
    for folder in ('state', 'workers', 'configs', 'prompt-previews'):
        (BASE / folder).mkdir(mode=0o700)
    (BASE / 'state/owner.lock').touch(mode=0o600)
    items = []
    for row in rows:
        r = record(row)
        trial = make_trial(row)  # Construction only; no environment/API starts.
        config_path = BASE / 'configs' / (r.key + '.json')
        write(config_path, row)
        config_path.chmod(0o400)
        hashes[str(config_path)] = sha(config_path)
        task = Task(r.trial_config.task.path)
        prompt = (append_simple_dynamic if r.budget_sec == 3600 else append_simple_fixed)(task.instruction, r.budget_sec)
        preview = BASE / 'prompt-previews' / (r.key + '.txt')
        preview.write_text(prompt)
        hashes[str(preview)] = sha(preview)
        effective, _ = treated_config(r.trial_config, output=OUTPUT / 'trials', trial_name=r.key,
            task=task, budget=r.budget_sec, dynamic_budget=r.budget_sec == 3600)
        effective_path = BASE / 'configs' / (r.key + '.effective.json')
        write(effective_path, effective.model_dump(mode='json'))
        effective_path.chmod(0o400)
        hashes[str(effective_path)] = sha(effective_path)
        for path in task.task_dir.rglob('*'):
            if path.is_file() and '__pycache__' not in path.parts:
                hashes[str(path)] = sha(path)
        items.append({'key':r.key, 'task_id':r.task_id, 'budget':r.budget_sec, 'setting':SETTINGS[r.budget_sec],
            'cpus':r.cpus, 'memory_mb':r.memory_mb, 'reserved_memory_mb':r.reserved_memory_mb,
            'config':str(config_path)})
    for module in tuple(sys.modules.values()):
        name = getattr(module, '__file__', None)
        if name:
            path = Path(name)
            if path.is_relative_to(ROOT) and path.suffix == '.py' and path.is_file():
                hashes[str(path)] = sha(path)
    for path in CODE.glob('*.py'):
        hashes[str(path)] = sha(path)
    plan = {'items':items, 'input_hashes':hashes, 'max_parallel':MAX_PARALLEL,
        'dispatch_priority':list(SETTINGS.values()), 'setting_completion_barrier':False,
        'extra_headroom_mb':EXTRA_HEADROOM_MB, 'model':'qwen3.8-flash', 'agent':'Qwen Code 0.24.5',
        'dynamic_budget':{'initial_sec':3600, 'trigger_sec':1800, 'final_sec':2700},
        'uv_scoring_deferred':True, 'original_results_modified':False,
        'prompt_version':'simple-plan-20261014', 'fresh_rerun':True,
        'archive_destination':str(ROOT/'Results/Qwen(Plan)/ALE'),
        'launch_requires_explicit_approval':True,
        'initial_launch_budget_gate':None,
        'predecessor_queue':str(PREDECESSOR),
        'predecessor_plan_sha256':sha(PREDECESSOR/'plan.json'),
        'change':'Gateway offline denial notice only; same model, prompt, tasks, and resources',
        'resource_change':None, 'concurrency_change':None,
        'dynamic_source_normalization':'historical Codex wrapper -> fixed predecessor for source validation; Qwen owns dynamic enforcement'}
    write(BASE / 'plan.json', plan)
    (BASE / 'plan.json').chmod(0o400)
    write(OUTPUT / 'provenance.json', {'plan':str(BASE / 'plan.json'), 'plan_sha256':sha(BASE / 'plan.json'),
        'model':plan['model'], 'agent':plan['agent'], 'source_manifests':'unchanged historical configs; fresh Qwen treatment',
        'settings':plan['dispatch_priority'], 'trials':len(items), 'original_results_modified':False,
        'prompt_version':plan['prompt_version'], 'fresh_rerun':True,
        'archive_destination':plan['archive_destination'], 'resource_change':None,
        'concurrency_change':plan['concurrency_change']})
    write(BASE / 'status.json', {'event':'prepared', 'pending':items, 'running':[], 'completed':[]})
    print(json.dumps({'prepared':str(BASE), 'trials':len(items), 'max_parallel':MAX_PARALLEL}))

def verify():
    plan = read(BASE / 'plan.json')
    assert len(plan['items']) == len({x['key'] for x in plan['items']}) == 36
    assert sha(BASE / 'plan.json') == read(OUTPUT / 'provenance.json')['plan_sha256']
    for name, expected in plan['input_hashes'].items():
        if sha(Path(name)) != expected:
            raise RuntimeError('Frozen input changed: ' + name)
    return plan

async def worker(key):
    plan = verify()
    item = next(x for x in plan['items'] if x['key'] == key)
    row = read(Path(item['config']))
    r = record(row)
    if q._load_outcome(BASE / 'state', r) is not None:
        raise RuntimeError('Refusing already started trial')
    execution = await q._execute_once(r, r.trial_config, state_dir=BASE / 'state', trial_factory=lambda _:make_trial(row))
    fatal = execution.fatal
    result_path = OUTPUT / 'trials' / key / 'result.json'
    result = read(result_path) if result_path.exists() else {}
    error = result.get('exception_info') or {}
    # An infrastructure/CLI failure must not cascade across all later settings.
    # An exhausted working budget still proceeds to official grading normally.
    if execution.status == 'task_failed' and error.get('exception_type') != 'AgentTimeoutError':
        fatal = True
    write(BASE / 'workers' / (key + '.receipt.json'), {'key':key, 'status':execution.status, 'fatal':fatal,
        'error_type':error.get('exception_type')})
    return 2 if fatal else 0

class FourAdmission(Admission):
    def can_admit(self, r, available):
        return (super().can_admit(r, available - EXTRA_HEADROOM_MB) and
            self.reserved_memory_mb + r.reserved_memory_mb <= self.capacity.memory_total_mb - q.HOST_RESERVE_MB - EXTRA_HEADROOM_MB)

def eligible(pending):
    # User approved all remaining settings after the 10min review.
    if not pending:
        return []
    first = next(b for b in SETTINGS if any(x['budget'] == b for x in pending))
    return [x for x in pending if x['budget'] == first]

def publish(event, pending, running, done, **extra):
    write(BASE / 'status.json', {'event':event, 'at':time.time(), 'pid':os.getpid(), 'max_parallel':MAX_PARALLEL,
        'pending':pending, 'running':[dict(item, worker_pid=p.pid) for p,item in running.items()], 'completed':done,
        'dispatch_priority':list(SETTINGS.values()), 'setting_completion_barrier':False, **extra})

async def run():
    with ExitStack() as locks:
        guard = locks.enter_context((ADAPT / 'single-run.lock').open('a'))
        fcntl.flock(guard, fcntl.LOCK_EX | fcntl.LOCK_NB)
        for path in sorted(CACHE.glob('*/state/owner.lock')):
            fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
            locks.callback(os.close, fd)
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)
        plan = verify()
        load_config(PRIVATE / 'credentials.json')
        if subprocess.check_output(['docker','ps','-q'], text=True).strip():
            raise RuntimeError('Existing running containers; no launch')
        if list((BASE / 'workers').glob('*.dispatch.json')) or list((BASE / 'state').glob('outcome-*.json')):
            raise RuntimeError('Already dispatched queue; explicit recovery required')
        records = {x['key']:record(read(Path(x['config']))) for x in plan['items']}
        ledger = FourAdmission(q.HostCapacity.current())
        pending, running, done = list(plan['items']), {}, []
        blocked = False
        try:
            while pending or running:
                if pending and not running and not eligible(pending):
                    publish('awaiting_10min_review',pending,running,done)
                    return
                blocked = blocked or (BASE / 'stop-admission.json').exists() or (BASE / 'quota-stop.json').exists()
                for process,item in list(running.items()):
                    rc = process.poll()
                    if rc is None:
                        continue
                    path = BASE / 'workers' / (item['key'] + '.receipt.json')
                    receipt = read(path) if path.exists() else {'fatal':True, 'status':'worker_missing_receipt'}
                    blocked = blocked or rc != 0 or receipt.get('fatal') is not False
                    done.append(dict(item, **receipt, exit_code=rc))
                    ledger.release(records[item['key']])
                    del running[process]
                while not blocked and pending and len(running) < MAX_PARALLEL:
                    item = next((x for x in eligible(pending) if ledger.can_admit(records[x['key']], q.mem_available_mb()-256)), None)
                    if item is None:
                        break
                    verify()
                    with (BASE / 'workers' / (item['key'] + '.dispatch.json')).open('x') as f:
                        json.dump({'item':item, 'at':time.time()},f)
                    with (BASE / 'workers' / (item['key'] + '.log')).open('xb') as log:
                        process = subprocess.Popen(['bash',str(RUNNER),str(CODE / 'formal_queue.py'),'worker','--key',item['key']],
                            cwd=ROOT,stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,close_fds=True)
                    ledger.acquire(records[item['key']])
                    pending.remove(item)
                    running[process] = item
                publish('draining' if blocked else 'running',pending,running,done)
                if blocked and not running:
                    break
                await asyncio.sleep(5)
        finally:
            # Never tear down a running trial or a different experiment's resources.
            for process in running:
                await asyncio.to_thread(process.wait)
        publish('paused' if pending else 'finished',pending,running,done)

def check():
    plan = verify()
    assert [x['budget'] for x in eligible(plan['items'])] == [1800] * 12
    for item in plan['items']:
        row = read(Path(item['config']))
        r = record(row)
        c, _ = treated_config(r.trial_config, output=OUTPUT/'trials', trial_name=r.key, task=Task(r.trial_config.task.path),
            budget=r.budget_sec, dynamic_budget=r.budget_sec==3600)
        assert c.model_dump(mode='json') == read(BASE/'configs'/(r.key+'.effective.json'))
        assert c.agent.model_name == 'qwen/qwen3.8-flash'
        assert c.agent.kwargs['time_budget_prompt_version'].startswith('simple-plan-')
        prompt = (BASE/'prompt-previews'/(r.key+'.txt')).read_text()
        assert prompt.count('Before starting the task, create a plan based on your time budget, specifying how much time you will allocate to each subtask.') == 1
        assert '<TEST_SUBMISSION>' not in prompt and '<FINAL_SUBMISSION>' not in prompt
    assert not FourAdmission(q.HostCapacity.current()).can_admit(record(read(Path(plan['items'][0]['config']))),0)
    print(json.dumps({'passed':True,'trials':36,'max_parallel':5,'model_calls':0,'initial_budget_gate':None,
        'scope':'configuration and prompt checks only; no live API, guest startup, or scoring validation'}))

def launch():
    verify()
    approval = read(BASE/'launch-approved.json')
    assert approval.get('plan_sha256') == sha(BASE/'plan.json') and approval.get('approved') is True
    with (BASE/'launch.json').open('x') as receipt, (BASE/'scheduler.log').open('xb') as log:
        p = subprocess.Popen(['bash',str(RUNNER),str(CODE/'formal_queue.py'),'run'],cwd=ROOT,
            stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT,start_new_session=True,close_fds=True)
        json.dump({'pid':p.pid,'at':time.time(),'plan_sha256':sha(BASE/'plan.json')},receipt)
    print(json.dumps({'launched_pid':p.pid,'queue':str(BASE)}))

if __name__ == '__main__':
    os.umask(0o077)
    p = argparse.ArgumentParser()
    p.add_argument('command',choices=['prepare','check','launch','run','worker'])
    p.add_argument('--key')
    args = p.parse_args()
    if args.command == 'worker':
        sys.exit(asyncio.run(worker(args.key)))
    elif args.command == 'run':
        try:
            asyncio.run(run())
        except BaseException as exc:
            write(BASE/'failure.json',{'error_type':type(exc).__name__,'detail':str(exc),'at':time.time()})
            raise
    else:
        {'prepare':prepare,'check':check,'launch':launch}[args.command]()
