# estimand analysis library (stdlib only). Reads committed CSV + scratch a0_pertask.json
import csv, json, math, random, statistics as st, collections
REPO = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
SCR = '/tmp/claude-1000/s/323883559803/scratchpad/estimand/'
PR = {'mm': (0.24, 0.048, 0.96), 'glm': (0.70, 0.13, 2.20), 'glm_scads': (0.70, 0.13, 2.20), 'ds_scads': (0.2, 0.02, 0.6)}
CAPPED = ('step_cap', 'task_cap', 'refused_400')

def bill(row, model):
    i, c, o = PR[model]
    return (int(row['fresh_input']) * i + int(row['cache_write']) * i + int(row['cache_read']) * c + int(row['output']) * o) / 1e6

def load_csv():
    D = collections.defaultdict(dict)
    for x in csv.DictReader(open(REPO + 'd6/aw-vectors/aw-per-task-vectors.csv')):
        D[(x['study'], x['model'], x['design'], int(x['pass']))][x['task']] = dict(
            bill=bill(x, x['model']), req=int(x['requests_ok']), passed=(None if x['passed'] == '' else x['passed'] == '1'),
            capped=x['terminated'] in CAPPED, scen=x['scenario'])
    return D

def make_cell(label, X, Y, tasks, scen):
    """X, Y: list of per-pass dicts task->rec. Per-task values are means over the passes each side has (the studies' convention)."""
    ts = sorted(t for t in tasks)
    m = lambda L, t, k: sum(d[t][k] for d in L) / len(L)
    num = {t: m(X, t, 'bill') for t in ts}; den = {t: m(Y, t, 'bill') for t in ts}
    rx = {t: m(X, t, 'req') for t in ts}; ry = {t: m(Y, t, 'req') for t in ts}
    cap = {t: any(d[t]['capped'] for d in X + Y) for t in ts}
    pas = {t: (None if any(d[t]['passed'] is None for d in X + Y) else (m(X, t, 'passed'), m(Y, t, 'passed'))) for t in ts}
    return dict(label=label, tasks=ts, num=num, den=den, rx=rx, ry=ry, cap=cap, scen={t: scen[t] for t in ts}, nx=len(X), ny=len(Y))

def stats(c, ts):
    """Five statistics + pooled-rate. ts: list of task ids."""
    num = [c['num'][t] for t in ts]; den = [c['den'][t] for t in ts]
    A = sum(num) / sum(den)
    rr = [n / d for n, d in zip(num, den) if n > 0 and d > 0]
    MR = sum(rr) / len(rr)
    MdR = st.median(rr)
    GM = math.exp(sum(math.log(r) for r in rr) / len(rr))
    # per-task rate = bill per successful request (turn := request); session-mean rate ratio and pooled rate ratio
    rx = [n / c['rx'][t] for n, t in zip(num, ts) if c['rx'][t] > 0]
    ry = [d / c['ry'][t] for d, t in zip(den, ts) if c['ry'][t] > 0]
    RM = (sum(rx) / len(rx)) / (sum(ry) / len(ry))
    RP = (sum(num) / sum(c['rx'][t] for t in ts)) / (sum(den) / sum(c['ry'][t] for t in ts))
    return dict(A=A, MR=MR, MdR=MdR, GM=GM, RM=RM, RP=RP)

NAMES = ('A', 'MR', 'MdR', 'GM', 'RM', 'RP')
FIVE = ('A', 'MR', 'MdR', 'GM', 'RM')
FOUR = ('A', 'MR', 'MdR', 'GM')

def clusters(c, ts):
    cl = collections.defaultdict(list)
    for t in ts: cl[c['scen'][t]].append(t)
    return cl

def boot(c, B=2000, seed=0, ts=None):
    ts = ts or c['tasks']
    cl = clusters(c, ts); keys = sorted(cl)
    rng = random.Random(seed)
    res = {k: [] for k in NAMES}; disagree = 0; dis4 = 0
    for _ in range(B):
        s = [t for k in (rng.choice(keys) for _ in keys) for t in cl[k]]
        S = stats(c_resample(c, s), list(range(len(s))))
        for k in NAMES: res[k].append(S[k])
        sg = {(S[k] > 1) for k in FIVE}
        if len(sg) > 1: disagree += 1
        if len({(S[k] > 1) for k in FOUR}) > 1: dis4 += 1
    out = {}
    for k in NAMES:
        v = sorted(res[k]); out[k] = (v[int(0.025 * B)], v[int(0.975 * B) - 1])
    return out, (disagree / B, dis4 / B), res

def c_resample(c, s):
    """cell whose tasks are the resampled list s (duplicates allowed), re-indexed 0..n-1"""
    return dict(num={i: c['num'][t] for i, t in enumerate(s)}, den={i: c['den'][t] for i, t in enumerate(s)},
                rx={i: c['rx'][t] for i, t in enumerate(s)}, ry={i: c['ry'][t] for i, t in enumerate(s)})

def loo(c, by='task'):
    ts = c['tasks']; base = stats(c, ts)
    groups = collections.defaultdict(list)
    for t in ts: groups[t if by == 'task' else c['scen'][t]].append(t)
    out = {k: dict(min=(1e9, None), max=(-1e9, None)) for k in NAMES}
    for g, mem in groups.items():
        rest = [t for t in ts if t not in mem]
        if len(rest) < 3: continue
        S = stats(c, rest)
        for k in NAMES:
            if S[k] < out[k]['min'][0]: out[k]['min'] = (S[k], g)
            if S[k] > out[k]['max'][0]: out[k]['max'] = (S[k], g)
    return base, out

def topk(c, which, ks=(1, 3, 5)):
    v = sorted(c[which].values(), reverse=True); tot = sum(v)
    return {k: sum(v[:k]) / tot for k in ks}
