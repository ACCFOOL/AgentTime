"""One private world per Codex trial, on that trial's internal model network."""
import asyncio
import json
import shutil
import subprocess
import tarfile
import time
from pathlib import Path

from common import docker, write
from task3_full46_environment import Full46ArtifactEnvironment


def pack_state(state, target):
    with tarfile.open(target, 'w:gz', compresslevel=1) as tar:
        for folder, arcname in [('filesystem', 'filesystem'), ('apps_data', '.apps_data')]:
            for path in (state / folder).rglob('*'):
                if path.is_file():
                    tar.add(path, arcname=f'{arcname}/{path.relative_to(state / folder)}', recursive=False)


class ApexEnvironment(Full46ArtifactEnvironment):
    def __init__(self, *args, apex_world, apex_task, apex_world_image, **kwargs):
        super().__init__(*args, **kwargs)
        self._apex_world = Path(apex_world)
        self._apex_task = Path(apex_task)
        self._world_image = apex_world_image
        self._world_name = 'apex-world-' + self._scope
        self._world_started = False
        self._world_paused = False
        self._world_state = self._live / 'world-state'

    async def start(self, force_build):
        await super().start(force_build)
        ids = await self._run_docker_compose_command(['ps', '-q', 'main'])
        main = (ids.stdout or '').strip()
        info = json.loads(docker('inspect', main))[0]
        networks = list(info['NetworkSettings']['Networks'])
        if len(networks) != 1 or not json.loads(docker('network', 'inspect', networks[0]))[0]['Internal']:
            raise ValueError('Agent must have exactly one internal network')
        self._world_state.mkdir()
        for name in ('filesystem', 'apps_data', 'logs'):
            (self._world_state / name).mkdir()
        args = ['run', '-d', '--name', self._world_name, '--network', networks[0], '--network-alias', 'world',
                '--cpus', '2', '--memory', '4g', '--pids-limit', '512', '--cap-drop', 'ALL',
                '--security-opt', 'no-new-privileges', '-e', 'PORT=8000', '-e', 'WORLD_CAPTURE_INITIAL_SNAPSHOT=1',
                '-v', f'{self._apex_world}:/world:ro',
                '-v', f'{self._apex_task / "environment/task_files"}:/task_files:ro',
                '-v', f'{self._world_state / "filesystem"}:/filesystem',
                '-v', f'{self._world_state / "apps_data"}:/.apps_data',
                '-v', f'{self._world_state / "logs"}:/logs/world', self._world_image]
        try:
            self._world_started = True
            await asyncio.to_thread(docker, *args)
            for _ in range(150):
                r = await asyncio.to_thread(subprocess.run, ['docker', 'exec', self._world_name, 'python3', '-c',
                    'from pathlib import Path; import socket; assert Path("/logs/world/.initial_snapshot_done").exists(); socket.create_connection(("127.0.0.1",8000),2).close()'], capture_output=True)
                if r.returncode == 0: break
                state = json.loads(docker('inspect', self._world_name))[0]['State']
                if not state['Running']:
                    raise RuntimeError('World exited; inspect world boot log')
                await asyncio.sleep(2)
            else:
                raise TimeoutError('World startup timed out')
            probe = '''import asyncio,json
from mcp import ClientSession
from mcp.client.streamable_http import streamablehttp_client
async def main():
 async with streamablehttp_client("http://127.0.0.1:8000/mcp") as (r,w,_):
  async with ClientSession(r,w) as s:
   await s.initialize(); result=await s.list_tools()
   names={t.name for t in result.tools}
   assert {"filesystem_server_get_directory_tree","code_execution_server_code_exec","docs_server_docs"} <= names
   print(json.dumps({"tool_count":len(names),"tools":sorted(names)}))
asyncio.run(main())
'''
            ready = json.loads(await asyncio.to_thread(docker, 'exec', self._world_name, 'python', '-c', probe, timeout=180))
            write(self._control / 'world-mcp-ready.json', ready)
            overlay = self._apex_task / 'environment/task_files/filesystem'
            private = self._control / 'world'; private.mkdir()
            # The initial snapshot includes the per-task public overlay.
            shutil.copy2(self._world_state / 'logs/initial_snapshot.tar.gz', private / 'initial_snapshot.tar.gz')
            world_info = json.loads(docker('inspect', self._world_name))[0]
            if list(world_info['NetworkSettings']['Networks']) != networks:
                raise ValueError('World network mismatch')
            write(self._control / 'world-runtime.json', {'container_name': self._world_name, 'container_id': world_info['Id'],
                  'image': world_info['Image'], 'network': networks[0], 'network_internal': True,
                  'state': str(self._world_state), 'input_overlay': str(overlay), 'initial_snapshot': str(private / 'initial_snapshot.tar.gz')})
        except BaseException:
            await self._remove_world()
            raise

    def capture_passive_artifact_snapshot(self, **kwargs):
        if kwargs.get('label', '').startswith('submission') and not self._world_paused:
            docker('pause', self._world_name)
            self._world_paused = True
            write(self._control / 'world-terminal.json', {'paused_at_unix': time.time(), 'resumed': False})
        return super().capture_passive_artifact_snapshot(**kwargs)

    async def _remove_world(self):
        if not self._world_started: return
        logs = await asyncio.to_thread(subprocess.run, ['docker', 'logs', self._world_name], capture_output=True)
        (self._control / 'world-container.log').write_bytes(logs.stdout + logs.stderr)
        await asyncio.to_thread(docker, 'rm', '-f', self._world_name)
        self._world_started = False
        remaining = docker('ps', '-aq', '--filter', 'name=^/' + self._world_name + '$')
        if remaining: raise RuntimeError('World cleanup incomplete')
        write(self._control / 'world-cleanup.json', {'removed': True, 'container': self._world_name})

    async def stop(self, delete):
        try:
            await self._remove_world()
        finally:
            await super().stop(delete)
