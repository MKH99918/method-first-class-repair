"""Run python audit.py PATH_TO_CONTROLLED_TDD to audit the two frozen experiments.
Python 3.10+, standard library. Offline, no model calls or test execution.
Writes derived per-task diagnostics next to this script. Does not export code/test text.
"""
import ast
import collections
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

source = Path(sys.argv[1])
target = Path(__file__).resolve().parent
rows = []

def read(key, group, suffix):
    f = source / f"{key}_group{group}{suffix}.json"
    return json.loads(f.read_text(encoding="utf8"))

def sha(text):
    return hashlib.sha256(text.encode("utf8")).hexdigest()

def method_diff(before, after, class_name):
    def get_methods(code):
        try:
            tree = ast.parse(code)
        except SyntaxError:
            return None
        matches = [c for c in tree.body if isinstance(c, ast.ClassDef) and c.name == class_name]
        if len(matches) != 1:
            return None
        methods = [m for m in matches[0].body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
        mapped = {m.name: ast.dump(m, include_attributes=False) for m in methods}
        if len(mapped) != len(methods):
            return None
        return mapped
    old, new = get_methods(before), get_methods(after)
    if old is None or new is None:
        return ''
    return sum(old.get(n) != new.get(n) for n in old.keys() | new.keys())

for tag in ('local', 'qwen38'):
    code = {g: read(tag,g, '_drafts' if g=='A' else '') for g in 'ABDEF'}
    score = {g: read(tag,g,'_private_scored') for g in 'ABDEF'}
    ids = set(code['A'])
    assert len(ids) == 100
    assert all(set(items)==ids for items in [*score.values(),*code.values()])
    for tid in sorted(ids,key=lambda s:int(s.split('_')[-1])):
        a = code['A'][tid]
        assert sha(a['draft_code']) == a['draft_sha256']
        out = dict(model=tag, task_id=tid, initial_failing_methods=len(a['public_fail_methods']),
                   draft_public_status=a['public_status'], draft_sha256=a['draft_sha256'])
        for g in 'ABDEF':
            r, s = code[g][tid], score[g][tid]
            assert a['draft_sha256'] == r['draft_sha256'] == s['draft_sha256']
            assert sha(r['final_code']) == r['final_sha256'] == s['final_sha256']
            assert r['total_tokens'] == s['total_tokens']
            usage = r['token_usage']
            assert usage[:len(a['token_usage'])] == a['token_usage']
            assert sum(t['total_tokens'] for t in usage) == r['total_tokens']
            calls = usage[len(a['token_usage']):]
            out[g+'_private'] = int(s['private_passed'])
            out[g+'_public'] = int(r['public_passed'])
            out[g+'_total_tokens'] = r['total_tokens']
            if g == 'A':
                continue
            out[g+'_repair_tokens'] = r['repair_tokens']
            assert r['repair_tokens'] == r['total_tokens'] - a['total_tokens']
            out[g+'_rounds'] = r['repair_rounds']
            out[g+'_fallback_calls'] = r['fallbacks']
            out[g+'_code_length'] = sum(t['finish_reason']=='length' and t['phase']=='generate_function_code' for t in calls)
            out[g+'_representation_length'] = sum(t['finish_reason']=='length' and t['phase']!='generate_function_code' for t in calls)
            out[g+'_representation_calls'] = sum(t['phase']!='generate_function_code' for t in calls)
            out[g+'_final_changed'] = int(r['final_sha256'] != a['draft_sha256'])
            if g in 'BD':
                out[g+'_changed_method_asts'] = method_diff(a['draft_code'],r['final_code'],a['class_name'])
        rows.append(out)
    block = [r for r in rows if r['model']==tag]
    print(tag, 'verified',len(block),'drafts and all five arms')
    for g in 'ABDEF':
        print(g, 'private, tokens', sum(r[g+'_private'] for r in block),sum(r[g+'_total_tokens'] for r in block))
    for g in 'BD':
        new = [r for r in block if not r['A_private'] and r[g+'_private']]
        print(g,'new passes by changed method count',dict(collections.Counter(r[g+'_changed_method_asts'] for r in new)))
    for g in 'EF':
        print(g,'representation length events, calls, tasks',sum(r[g+'_representation_length'] for r in block),
              sum(r[g+'_representation_calls'] for r in block),sum(r[g+'_representation_length']>0 for r in block))
    for name,subset in [('all',block),('1 or 2', [r for r in block if r['initial_failing_methods'] in (1,2)]),
                        ('D length', [r for r in block if r['D_code_length']]),
                        ('no D length', [r for r in block if not r['D_code_length']])]:
        win = sum(r['D_private']>r['B_private'] for r in subset)
        loss = sum(r['D_private']<r['B_private'] for r in subset)
        p = min(1,2*sum(math.comb(win+loss,k) for k in range(min(win,loss)+1))/2**(win+loss))
        print(name,len(subset),'D/B wins',win,loss,'p',p,'D fewer tokens',sum(r['D_total_tokens']<r['B_total_tokens'] for r in subset),
              'savings',sum(r['B_total_tokens']-r['D_total_tokens'] for r in subset))
    print('B-only with D length',[r['task_id'] for r in block if r['B_private']>r['D_private'] and r['D_code_length']])
with (target/'study1_audit.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]))
    w.writeheader()
    w.writerows(rows)

