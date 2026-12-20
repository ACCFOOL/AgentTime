"""Score report bytes from immutable Btrfs snapshot. Timeout is a separate label."""
import asyncio
import fcntl
import math
import os
from pathlib import Path
import shutil
import stat
import sys
import uuid
from common import read,write
sys.path.insert(0,'/srv/agenttime/Experiment/BiomniBench-DA/ScoredPilot')
from native_host_verifier import budget_verdict,frozen_submission

def capture_report(root,private):
    # Open relative to immutable root and reject symlinks and non-regular files.
    path=root/'report.md'
    if not path.exists() and not path.is_symlink():return 'missing'
    if path.is_symlink() or not stat.S_ISREG(path.lstat().st_mode):return 'invalid_submission_type'
    if path.stat().st_size>1024*1024:return 'submission_too_large'
    fd=os.open(path,os.O_RDONLY|os.O_NOFOLLOW)
    with os.fdopen(fd,'rb') as f:data=f.read(1024*1024+1)
    data.decode('utf-8')
    (private/'report.md').write_bytes(data)
    return 'captured'

async def grade(private,image):
    out=private/'output';out.mkdir()
    name='drb-verifier-'+uuid.uuid4().hex[:12]
    command=['docker','run','--rm','--name',name,'--network','bridge','--cpus','2','--memory','4g',
             '--pids-limit','128','--cap-drop','ALL','--security-opt','no-new-privileges','--read-only',
             '--tmpfs','/tmp:rw,nosuid,nodev,size=256m','-v',f'{private}:/private:ro','-v',f'{out}:/output',
             '-v','/root/.config/biomni/bianxie-api-key:/run/secrets/judge-key:ro',image]
    write(private/'command.json',command)
    proc=await asyncio.create_subprocess_exec(*command,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
    try:
        stdout,stderr=await asyncio.wait_for(proc.communicate(),1800)
        (private/'stdout.txt').write_bytes(stdout);(private/'stderr.txt').write_bytes(stderr)
        if proc.returncode:raise RuntimeError('Private DRB1 evaluator failed; inspect logs')
    finally:
        p=await asyncio.create_subprocess_exec('docker','rm','-f',name,stdout=asyncio.subprocess.PIPE,stderr=asyncio.subprocess.PIPE)
        await p.communicate()
        if proc.returncode is None:proc.kill();await proc.wait()
    result=read(out/'reward.json');score=result.get('reward')
    if type(score) not in [int,float] or not math.isfinite(score) or not 0<=score<=1:raise ValueError('Invalid reward')
    return result

def install(entry,plan,batch):
    from harbor.trial.trial import Trial
    from harbor.models.verifier.result import VerifierResult
    async def verify(trial):
        if trial.result.task_name.rsplit('/',1)[-1]!=entry['task']:raise ValueError('Task mismatch')
        exc=trial.result.exception_info
        if exc and exc.exception_type!='AgentTimeoutError':raise RuntimeError('Agent infrastructure error is not zero')
        budget=budget_verdict(trial.result.agent_result.metadata or {})
        private=Path(entry['control'])/'verification';private.mkdir(mode=0o700)
        root=frozen_submission(trial,entry['scope'])
        submission_status=capture_report(root,private)
        shutil.copy2(entry['source'],private/'task.json')
        if submission_status!='captured':
            result={'reward':0.0,'status':submission_status,'dimensions':None}
        else:
            with (batch/'verifier.lock').open('a') as lock:
                while True:
                    try:fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB);break
                    except BlockingIOError:await asyncio.sleep(.2)
                result=await grade(private,plan['images']['verifier']['id'])
        score=result['reward']
        write(private/'outcome.json',{'status':'scored','score':score,**budget,'timed_out':budget['deadline_failed'],
              'native_rewards':result,'judge_model':plan['judge_model'],'judge_transport':'bianxie',
              'official_judge_version_equivalence_verified':False,'frozen_workspace':str(root),'submission_status':submission_status})
        write(trial._trial_paths.verifier_dir/'reward.json',{'score':score})
        trial.result.verifier_result=VerifierResult(rewards={'score':score})
    Trial._verify_with_retry=verify
