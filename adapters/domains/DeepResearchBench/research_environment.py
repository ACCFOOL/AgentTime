"""Model-only Agent plus a read-only research gateway; private terminal capture."""
import asyncio
import json
from pathlib import Path
import subprocess
import time
from common import docker, write
from task3_full46_environment import Full46ArtifactEnvironment

class ResearchEnvironment(Full46ArtifactEnvironment):
    def __init__(self,*args,research_image,research_policy,**kwargs):
        super().__init__(*args,**kwargs)
        self._image=research_image
        self._policy=Path(research_policy)
        self._name='drb-research-'+self._scope
        self._started=False
        self._paused=False

    async def start(self,force_build):
        await super().start(force_build)
        ids=await self._run_docker_compose_command(['ps','-q','main'])
        info=json.loads(docker('inspect',(ids.stdout or '').strip()))[0]
        networks=list(info['NetworkSettings']['Networks'])
        if len(networks)!=1 or not json.loads(docker('network','inspect',networks[0]))[0]['Internal']:
            raise ValueError('Agent must have exactly one internal network')
        state=self._live/'research-state';state.mkdir();state.chmod(0o777)
        try:
            self._started=True
            await asyncio.to_thread(docker,'create','--name',self._name,'--network',networks[0],'--network-alias','world',
                '--cpus','1','--memory','2g','--pids-limit','128','--cap-drop','ALL','--security-opt','no-new-privileges',
                '--sysctl','net.ipv4.ip_forward=0','--read-only','--tmpfs','/tmp:rw,nosuid,nodev,size=256m',
                '-v',f'{state}:/state','-v',f'{self._policy}:/policy.json:ro',self._image)
            await asyncio.to_thread(docker,'network','connect','bridge',self._name)
            await asyncio.to_thread(docker,'start',self._name)
            probe='''import asyncio,json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
async def run():
 async with streamablehttp_client("http://localhost:8000/mcp") as (r,w,_):
  async with ClientSession(r,w) as s:
   await s.initialize(); names={t.name for t in (await s.list_tools()).tools}
   assert names=={"search","read_url"};print(json.dumps({"tools":sorted(names)}))
asyncio.run(run())
'''
            for _ in range(40):
                r=await asyncio.to_thread(subprocess.run,['docker','exec',self._name,'python','-c',probe],capture_output=True,text=True)
                if r.returncode==0:break
                if not json.loads(docker('inspect',self._name))[0]['State']['Running']:raise RuntimeError('Research gateway exited')
                await asyncio.sleep(1)
            else:raise TimeoutError('Research MCP readiness')
            write(self._control/'world-mcp-ready.json',json.loads(r.stdout))
            world=json.loads(docker('inspect',self._name))[0]
            if set(world['NetworkSettings']['Networks'])!={networks[0],'bridge'}:raise ValueError('Gateway network mismatch')
            write(self._control/'world-runtime.json',{'container_id':world['Id'],'state':str(state),'agent_network':networks[0],
                  'retrieval_network':'bridge','tools':['search','read_url'],'ip_forward':False,'rubric_exposed':False})
        except BaseException:
            await self._remove_world();raise

    def capture_passive_artifact_snapshot(self,**kwargs):
        if kwargs.get('label','').startswith('submission') and not self._paused:
            docker('pause',self._name);self._paused=True
            write(self._control/'world-terminal.json',{'paused_at_unix':time.time(),'resumed':False})
        return super().capture_passive_artifact_snapshot(**kwargs)

    async def _remove_world(self):
        if self._started:
            r=await asyncio.to_thread(subprocess.run,['docker','logs',self._name],capture_output=True)
            (self._control/'world-container.log').write_bytes(r.stdout+r.stderr)
            await asyncio.to_thread(docker,'rm','-f',self._name)
            if docker('ps','-aq','--filter','name=^/'+self._name+'$'):raise RuntimeError('Research gateway cleanup incomplete')
            self._started=False
        write(self._control/'world-cleanup.json',{'removed':True,'container':self._name})

    async def stop(self,delete):
        try:await self._remove_world()
        finally:await super().stop(delete)
