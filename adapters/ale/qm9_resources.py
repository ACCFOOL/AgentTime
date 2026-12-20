"""Process-local QM9 memory recovery; no edits to frozen profiles or manifests."""
import copy
from pathlib import Path
import sys
from types import MappingProxyType

TASK = 'physical_sciences/qm9_mmff94_forcefield_survey_1'
PROFILE = 'qwen-qm9-10g-v1'
MEMORY_MB = 10240
SOURCE = Path('/srv/agenttime/Experiment/Environments/Caches/deepseek-compact-memory-p5-20260924/code')


def install():
    sys.path.insert(0, str(SOURCE))
    import compact_resources
    assert compact_resources.PROFILE == 'compact-6g-10g-v1'
    previous = dict(compact_resources.MEMORY_MB)
    assert previous[TASK] == 6144
    compact_resources.MEMORY_MB = MappingProxyType({**previous, TASK: MEMORY_MB})
    compact_resources.PROFILE = PROFILE
    compact_resources.install()
    return {'profile': PROFILE, 'changed_task': TASK, 'old_memory_mb': 6144,
            'new_memory_mb': MEMORY_MB, 'other_task_resources_changed': False}


def patched_row(source):
    if source['task_id'] != TASK:
        raise ValueError('This recovery accepts QM9 only')
    row = copy.deepcopy(source)
    env = row['trial_config']['environment']
    if env['override_memory_mb'] != 6144 or env['kwargs']['resource_profile'] != 'compact-6g-10g-v1':
        raise ValueError('Unexpected source memory profile')
    env['override_memory_mb'] = MEMORY_MB
    env['kwargs']['effective_resources']['memory_mb'] = MEMORY_MB
    env['kwargs']['resource_profile'] = PROFILE
    # Record-level values, if present, must agree with effective config.
    if 'memory_mb' in row:
        row['memory_mb'] = MEMORY_MB
    return row
