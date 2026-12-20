#!/usr/bin/env python3
"""Check published comparison values against the original selected trajectories.

Run from any directory: python scripts/verify_budget_change_cases.py
No network requests or model calls. This checks evidence fidelity, not task quality.
"""
from pathlib import Path
from decimal import Decimal
import hashlib
import json
import re

ROOT=Path(__file__).resolve().parents[1]/'case_studies/budget_change'
SLUGS=['submit-completed-stage','search-and-checkpoint','deliver-then-refine']
ADDITIONAL_SLUGS=['sudoku-partial-recovery','openroad-preserve-verified-pass',
                  'qm9-resume-computation','audit-final-regression']

def strings(x):
    if isinstance(x,dict):
        for v in x.values(): yield from strings(v)
    elif isinstance(x,list):
        for v in x: yield from strings(v)
    elif isinstance(x,str):
        yield x
        try: y=json.loads(x)
        except ValueError: return
        if not isinstance(y,str): yield from strings(y)

def verify(slug):
    p=ROOT/slug;comparison=json.loads((p/'plan_comparison.json').read_text())
    raw=(p/'trajectory.jsonl').read_bytes();lines=raw.splitlines()
    assert hashlib.sha256(raw).hexdigest()==comparison['source_sha256']
    chain=json.loads((p/'tool_chain.json').read_text());calls={c['id']:c for c in chain['calls']}
    for quote in [comparison['original_plan']]+comparison['revisions']:
        payload=json.loads(lines[quote['source_line']-1])['payload']
        text='\n'.join(c.get('text','')for c in payload['content'])if payload['type']=='message'else payload['arguments']
        assert text==quote['text'],(slug,'quote',quote['source_line'])
    points=comparison['clock_checkpoints']
    for point in points:
        call=calls[point['call']]
        # Read each return directly from the unchanged native JSONL.
        returns=[json.loads(lines[r['source_line']-1])['payload'] for r in call['returns']]
        assert all(r['call_id']==call['call_id'] for r in returns)
        matches=[]
        for text in strings(returns):
            for m in re.finditer(r'\{[^{}\n]*"budget_s"[^{}\n]*\}',text):
                value=json.loads(m[0])
                if all(value.get(k)==point[k]for k in ['elapsed_s','remaining_s']):matches.append(value)
        assert matches and all(v['budget_s']==2700 for v in matches),(slug,point['call'])
    for delta,a,b in zip(comparison['derived_intervals'],points,points[1:]):
        expected=Decimal(str(a['remaining_s']))-Decimal(str(b['remaining_s']))
        assert Decimal(str(delta['charged_seconds']))==expected
        assert (delta['from_call'],delta['to_call'])==(a['call'],b['call'])
    before=sum(c['order']<chain['notice']['order']for c in calls.values())
    assert comparison['calls_before_notice']==before
    assert comparison['calls_after_notice']==len(calls)-before
    print(f'{slug}: source hash, exact quotations, {len(points)} clock checkpoints and derived intervals verified')

def verify_additional(slug):
    p=ROOT/slug
    raw=(p/'trajectory.jsonl').read_bytes()
    records=[json.loads(line) for line in raw.splitlines()]
    manifest=json.loads((p/'trajectory_manifest.json').read_text())
    comparison=json.loads((p/'plan_comparison.json').read_text())
    chain=json.loads((p/'tool_chain.json').read_text())
    assert hashlib.sha256(raw).hexdigest()==manifest['source_sha256']==comparison['source_sha256']
    assert len(records)==manifest['records']==len(manifest['line_to_page'])
    for quote in comparison['original_and_revision_quotes']:
        assert quote['text'] in list(strings(records[quote['line']-1]))
    for call in chain['calls']:
        assert call['call_id'] in list(strings(records[call['source_line']-1]))
        returns=[records[r['source_line']-1] for r in call['returns']]
        assert all(call['call_id'] in list(strings(r)) for r in returns)
        for clock in call['clocks']:
            found=[]
            for text in strings(returns):
                for match in re.finditer(r'\{[^{}\n]*"budget_s"[^{}\n]*\}',text):
                    if json.loads(match[0])==clock:found.append(clock)
            assert found,(slug,call['id'],'clock does not match original return')
    assert len(chain['calls'])==manifest['top_level_calls']
    assert sum(len(c['returns']) for c in chain['calls'])==manifest['matched_returns']
    print(f'{slug}: original hash, {len(records)} records, exact quotations and all call/return/clock references verified')

if __name__=='__main__':
    for slug in SLUGS: verify(slug)
    for slug in ADDITIONAL_SLUGS: verify_additional(slug)
