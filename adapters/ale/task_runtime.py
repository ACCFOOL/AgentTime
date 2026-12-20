"""Guest-only offline runtime repair. No host/image edits, installs or scorer changes."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROBOT = 'robotics_blender_tabletop_reconstruction'
QM9 = 'qm9_mmff94_forcefield_survey_1'
HUMAN = 'human_mesh_animation_reproduction'
CHARACTER = 'blender_character_reconstruction_from_multiview_01'


def execute(args, timeout=45):
    proc = subprocess.run(args, capture_output=True, text=True, encoding='utf-8', errors='replace', timeout=timeout)
    return {'returncode': proc.returncode, 'stdout': proc.stdout[-5000:], 'stderr': proc.stderr[-1500:]}


def prepare(workspace):
    work = Path(workspace)
    if not work.is_absolute() or not work.is_dir():
        raise ValueError('Existing absolute task workspace required')
    task = work.parent.name if work.name == 'base' else work.name
    report = {'task': task, 'passed': False, 'runtime_paths': [], 'changes': [], 'probes': {},
              'network_used': False, 'scorer_changed': False, 'scope': 'disposable-agent-guest-only'}
    try:
        if os.name == 'nt' and task in (QM9, HUMAN):
            imports = 'rdkit,numpy,pandas,matplotlib' if task == QM9 else 'cv2,numpy'
            candidates = [Path(r'C:\Users\User\AppData\Local\Programs\Python\Python312\python.exe'),
                          Path(r'C:\Program Files\Python312\python.exe')]
            for candidate in candidates:
                if not candidate.is_file():
                    continue
                result = execute([str(candidate), '-c', 'import '+imports+'; import sys; print(sys.executable)'])
                report['probes'][str(candidate)] = result
                if result['returncode'] == 0:
                    report['runtime_paths'] = [str(candidate.parent), str(candidate.parent / 'Scripts')]
                    report['runtime_paths'] = [p for p in report['runtime_paths'] if Path(p).is_dir()]
                    report['changes'].append('Agent process PATH selects preinstalled task Python; no global PATH edit')
                    break
            if not report['runtime_paths']:
                raise RuntimeError('No preinstalled Python with required '+imports)
        if os.name == 'nt' and task in (ROBOT, HUMAN, CHARACTER):
            candidates = [Path(r'C:\Softwares\Blender-5.0.1\blender.exe'),
                          Path(r'C:\Program Files\Blender Foundation\Blender 5.0\blender.exe')]
            blender = None
            for candidate in candidates:
                if not candidate.is_file():
                    continue
                result = execute([str(candidate), '--version'])
                report['probes'][str(candidate)] = result
                if result['returncode'] == 0 and 'Blender 5.0.1' in result['stdout']:
                    blender = candidate
                    break
            if blender is None:
                raise RuntimeError('Required preinstalled Blender 5.0.1 not found')
            report['blender'] = str(blender)
            # Create/validate only a synthetic scene, never task submission files.
            result = execute([str(blender), '--background', '--factory-startup', '--python-expr',
                              "import bpy; assert bpy.app.version[:3] == (5,0,1); print('BLENDER_RUNTIME_OK')"], timeout=90)
            report['probes']['blender_headless'] = result
            if result['returncode'] or 'BLENDER_RUNTIME_OK' not in result['stdout']:
                raise RuntimeError('Blender headless startup failed')
            if task == ROBOT:
                launcher = work / 'software' / 'run_blender_portable.ps1'
                previous = launcher.read_text(encoding='utf-8-sig')
                if 'download_blender_portable.ps1' not in previous:
                    raise RuntimeError('Unexpected Robotics launcher; refuse overwrite')
                backup = launcher.with_name('run_blender_portable.pre-repair.ps1')
                with backup.open('x', encoding='utf-8') as stream:
                    stream.write(previous)
                replacement = "$ErrorActionPreference='Stop'\n& '" + str(blender).replace("'", "''") + "' @args\nexit $LASTEXITCODE\n"
                launcher.write_text(replacement, encoding='utf-8-sig')
                result = execute([r'C:\Windows\System32\WindowsPowerShell\v1.0\powershell.exe',
                                  '-NoProfile', '-NonInteractive', '-ExecutionPolicy', 'Bypass', '-File', str(launcher), '--version'])
                report['probes']['task_launcher'] = result
                if result['returncode'] or 'Blender 5.0.1' not in result['stdout']:
                    raise RuntimeError('Repaired task launcher failed')
                report['changes'].append('Task launcher uses existing Blender 5.0.1 without network; original backed up in guest')
        report['passed'] = True
    except Exception as exc:
        report.update(error_type=type(exc).__name__, error=str(exc))
    return report


if __name__ == '__main__':
    print(json.dumps(prepare(sys.argv[1])))
