"""Native Qwen Code CLI worker behind the model-only bridge and supervisor."""
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from channel_bridge import bridge_server
from dynamic_budget import dynamic_bridge

MODEL = 'qwen3.8-flash'

def run_cli(config, base_url):
    root = Path(config['bundle_root'])
    node = root / ('node/node.exe' if sys.platform == 'win32' else 'node/bin/node')
    state = Path(config['state'])
    state.mkdir(exist_ok=False)
    env = dict(os.environ)
    runtime_paths = config.get('runtime_paths', [])
    if runtime_paths:
        if not all(isinstance(p, str) and Path(p).is_absolute() and Path(p).is_dir() for p in runtime_paths):
            raise ValueError('Invalid task-local runtime PATH')
        env['PATH'] = os.pathsep.join(runtime_paths) + os.pathsep + env.get('PATH', '')
    env.update(QWEN_HOME=str(state / 'qwen-home'), OPENAI_API_KEY='host-gateway-no-secret',
               OPENAI_BASE_URL=base_url + '/v1', OPENAI_MODEL=MODEL,
               PATH=str(node.parent) + os.pathsep + env.get('PATH', ''))
    for key in ('HTTP_PROXY', 'HTTPS_PROXY', 'ALL_PROXY', 'http_proxy', 'https_proxy', 'all_proxy'):
        env.pop(key, None)
    command = [str(node), str(root / 'lib/cli-entry.js'), '--model', MODEL,
               '--output-format', 'stream-json', '--approval-mode', 'yolo',
               '--telemetry=false']
    prompt = Path(config['prompt']).read_text(encoding='utf-8')
    result = None
    with (state / 'native.jsonl').open('x', encoding='utf-8') as trace, (state / 'cli-stderr.txt').open('x', encoding='utf-8') as errors:
        process = subprocess.Popen(command, cwd=config['workspace'], env=env,
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=errors,
            text=True, encoding='utf-8', errors='replace')
        process.stdin.write(prompt)
        process.stdin.close()
        for line in process.stdout:
            trace.write(line)
            trace.flush()
            try:
                event = json.loads(line)
            except ValueError:
                continue
            if event.get('type') == 'result':
                result = event
        code = process.wait()
    completed = code == 0 and result is not None and result.get('is_error') is not True and result.get('subtype') == 'success'
    return {'finish_reason': 'completed' if completed else 'cli_error', 'exit_code': code,
            'final_response': result.get('result', '') if result else '', 'cli_result': result,
            'model': MODEL, 'agent_version': '0.24.5'}

def main(config_path):
    if sys.stdin.buffer.readline() != b'GO\n':
        raise RuntimeError('Supervisor gate not released')
    config = json.loads(config_path.read_text(encoding='utf-8'))
    dynamic = bool(config.get('dynamic_budget'))
    if dynamic:
        Path(config['dynamic_audit']).touch(exist_ok=False)
    factory = dynamic_bridge if dynamic else bridge_server
    bridge = factory(('127.0.0.1', 0),
        **({'notice_path': Path(config['dynamic_notice']), 'audit_path': Path(config['dynamic_audit'])} if dynamic else {}),
        **({'unix_path': config['unix_channel']} if config.get('unix_channel') else {'tcp_target': ('172.30.0.1', 17897)}))
    thread = threading.Thread(target=bridge.serve_forever, daemon=True)
    thread.start()
    try:
        result = run_cli(config, f'http://127.0.0.1:{bridge.server_address[1]}')
        with Path(config['result']).open('x', encoding='utf-8') as f:
            json.dump(result, f)
        return 0 if result['finish_reason'] == 'completed' else 1
    finally:
        bridge.shutdown()
        bridge.server_close()
        thread.join(timeout=5)

if __name__ == '__main__':
    raise SystemExit(main(Path(sys.argv[1])))
