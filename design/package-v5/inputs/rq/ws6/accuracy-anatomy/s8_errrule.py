"""Replay of the 'all-error requests' rule (threshold T requests in which every tool call failed) on arms without control. python3 -I s8_errrule.py -> s8_errrule.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
CALLS = collections.defaultdict(list)
for c in load_calls(): CALLS[(c['model'], c['arm'], c['task'])].append(c)
EV = {}
def all_error_steps(r):
    p = os.path.join(PKG, r['folder'], 'events.jsonl')
    if p not in EV:
        d = collections.defaultdict(list)
        for l in open(p):
            e = json.loads(l)
            if e['type'] == 'result': d[e['task']].append(e)
        EV.clear(); EV[p] = d
    bystep = collections.defaultdict(list)
    for e in EV[p][r['task']]: bystep[e['step']].append(bool(e.get('error')))
    return sorted(s for s, v in bystep.items() if v and all(v))
R = {}
for m, a in [('gptoss', 'a1'), ('gptoss', 'pol'), ('deepseek', 'a1'), ('deepseek', 'pol_nocon'), ('glm', 'pol')]:
    T = D[(m, a)]
    tot = sum(r['bill'] for r in T.values())
    pre = {}
    for k, r in T.items():
        cs = sorted([c for c in CALLS[(m, a, k)] if c['status'] == 'ok' and (c['n_tools'] != 0 or a == 'a1')], key=lambda c: c['i'])
        pre[k] = (all_error_steps(r), [req_bill(c) for c in cs])
    out = {}
    for th in (8, 10, 12, 15, 20):
        fired = lost = 0; saved = 0.0
        for k, (aes, bl) in pre.items():
            if len(aes) >= th:
                s = aes[th - 1]            # step of the th-th all-error request; step s <-> agent request s-1
                fired += 1; lost += T[k]['success']
                saved += sum(bl[s - 1:])
        out[th] = {'fired': fired, 'successes_lost': lost, 'precision_failed': round(1 - lost / fired, 3) if fired else None, 'saved_share_of_arm_bill': round(saved / tot, 4)}
    R[f'{m}/{a}'] = out
json.dump(R, open(os.path.join(HERE, 's8_errrule.json'), 'w'), indent=1)
for k, v in R.items(): print(k, json.dumps(v, separators=(',', ':')))
