"""Offline, hash-bound Qwen Code installation inside one disposable guest."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tarfile
import zipfile

HASHES = {
    'qwen-code-linux-x64.tar.gz': '61490a0fe061d9fd539f238ef2b6a133ea203eeb1682f65b21b6af2c1c428869',
    'qwen-code-win-x64.zip': '584d18a1968084c52832485f7ae0378a829d614f7abb8cecc7986b461e5ca25d',
}

def install(bundle, target):
    assert not bundle.is_symlink() and bundle.name in HASHES
    with bundle.open('rb') as f:
        assert hashlib.file_digest(f, 'sha256').hexdigest() == HASHES[bundle.name]
    target.parent.mkdir(parents=True, exist_ok=True)
    target.mkdir(exist_ok=False)
    if bundle.suffix == '.zip':
        with zipfile.ZipFile(bundle) as archive:
            for name in archive.namelist():
                assert not Path(name).is_absolute() and '..' not in Path(name).parts and '\\' not in name
                if sys.platform == 'win32' and len(str(target / name)) >= 248:
                    raise ValueError('Runtime target exceeds conservative Windows path limit')
            archive.extractall(target)
    else:
        with tarfile.open(bundle) as archive:
            archive.extractall(target, filter='data')
    root = target / 'qwen-code'
    node = root / ('node/node.exe' if sys.platform == 'win32' else 'node/bin/node')
    import os
    env = dict(os.environ, QWEN_HOME=str(target / 'version-check-state'))
    result = subprocess.run([str(node), str(root / 'lib/cli-entry.js'), '--version'],
                            env=env, capture_output=True, text=True, timeout=60, check=True)
    assert result.stdout.strip() == '0.24.5', result.stdout
    return {'version': '0.24.5', 'node': str(node), 'offline_install': True,
            'runtime_root': str(target), 'bundle_sha256': HASHES[bundle.name]}

if __name__ == '__main__':
    print(json.dumps(install(Path(sys.argv[1]), Path(sys.argv[2]))))
