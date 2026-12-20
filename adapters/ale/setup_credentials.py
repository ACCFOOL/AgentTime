"""Local terminal input only; real API key is never passed to task guests."""
import getpass
import json
import os
from pathlib import Path
import re
import stat

PRIVATE = Path('/srv/agenttime/Experiment/Environments/Caches/qwen-adaptation-20260925/private')
MODEL = 'qwen3.8-max-0902'

def load_config(path):
    if any(p.is_symlink() for p in (path, *path.parents)):
        raise ValueError('Unsafe credential path')
    info = path.stat()
    if not stat.S_ISREG(info.st_mode) or info.st_uid != os.getuid() or stat.S_IMODE(info.st_mode) != 0o600 or info.st_nlink != 1:
        raise ValueError('Credential file requires private ownership and mode 600')
    if stat.S_IMODE(path.parent.stat().st_mode) != 0o700:
        raise ValueError('Credential directory requires mode 700')
    data = json.loads(path.read_text())
    if set(data) != {'api_key', 'host', 'model'} or data['model'] != MODEL:
        raise ValueError('Wrong model/credential format')
    if not (data['host'] == 'dashscope.aliyuncs.com' or re.fullmatch(r'llm-[a-z0-9-]+\.cn-beijing\.maas\.aliyuncs\.com', data['host'])):
        raise ValueError('China mainland Beijing endpoint required')
    key = data['api_key']
    if not isinstance(key, str) or not key or len(key) > 8192 or any(not c.isascii() or not c.isprintable() or c.isspace() for c in key):
        raise ValueError('Invalid credential format')
    return data

def load_key(path):
    return load_config(path)['api_key']

if __name__ == '__main__':
    os.umask(0o077)
    PRIVATE.mkdir(mode=0o700, exist_ok=True)
    path = PRIVATE / 'credentials.json'
    if path.exists():
        raise SystemExit('Credential file already exists; not overwritten.')
    host = input('北京 API Host（回车使用 dashscope.aliyuncs.com；可填业务空间专属域名）：').strip() or 'dashscope.aliyuncs.com'
    if not (host == 'dashscope.aliyuncs.com' or re.fullmatch(r'llm-[a-z0-9-]+\.cn-beijing\.maas\.aliyuncs\.com', host)):
        raise SystemExit('Unsupported host; no credential saved.')
    key = getpass.getpass('粘贴中国内地百炼 API Key（不回显）：').strip()
    if not key or any(not c.isascii() or not c.isprintable() or c.isspace() for c in key):
        raise SystemExit('Invalid key; no credential saved.')
    with path.open('x') as f:
        json.dump({'api_key': key, 'host': host, 'model': MODEL}, f)
    load_config(path)
    print('已保存至 ' + str(path) + '，权限600；未调用API。')
