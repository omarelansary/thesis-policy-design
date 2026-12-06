import json, sys
sys.path.insert(0, '/tmp/claude-1000/s/323883559803/scratchpad/estimand')
from lib import *

def csv_cells():
    D = load_csv(); cells = []
    studies = sorted({(k[0], k[1]) for k in D})
    for s, m in studies:
        ys = [D[(s, m, 'a1', p)] for p in (1, 2) if (s, m, 'a1', p) in D]
        arms = sorted({k[2] for k in D if k[0] == s and k[1] == m and k[2] != 'a1'})
        for a in arms:
            xs = [D[(s, m, a, p)] for p in (1, 2) if (s, m, a, p) in D]
            tasks = set.intersection(*[set(d) for d in xs + ys])
            scen = {t: xs[0][t]['scen'] for t in tasks}
            cells.append(make_cell(f'{s}/{m}/{a}-vs-a1', xs, ys, tasks, scen))
    return cells

def a0_cells():
    J = json.load(open(SCR + 'a0_pertask.json'))
    def arm(a, p, patch=None):
        d = {t: dict(bill=r['bill'], req=r['req'], passed=r['passed'], capped=r['term'] in CAPPED) for t, r in J[f'{a}|{p}'].items()}
        if patch: d[patch['task']] = dict(bill=patch['bill'], req=patch['req'], passed=False, capped=True)
        return d
    fa = J['_first_attempts'][0]
    patch = dict(task=fa['task'], bill=fa['bill'], req=fa['requests'])
    out = []
    def mk(label, X, Y):
        tasks = set.intersection(*[set(d) for d in X + Y]); scen = {t: t.split('_')[0] for t in tasks}
        return make_cell(label, X, Y, tasks, scen)
    A1 = [arm('a1', 1), arm('a1', 2)]
    out.append(mk('A0/ds/H-vs-A1 (re-roll; co-headline 1)', [arm('h', 1), arm('h', 2)], A1))
    out.append(mk('A0/ds/H-vs-A1 (first attempt counted; co-headline 2)', [arm('h', 1, patch), arm('h', 2)], A1))
    out.append(mk('A0/ds/H-vs-PS', [arm('h', 1), arm('h', 2)], [arm('ps', 1), arm('ps', 2)]))
    out.append(mk('A0/ds/H-vs-CA', [arm('h', 1), arm('h', 2)], [arm('ca', 1), arm('ca', 2)]))
    out.append(mk('A0/ds/H-vs-K0(pass1)', [arm('h', 1)], [arm('k0', 1)]))
    return out
