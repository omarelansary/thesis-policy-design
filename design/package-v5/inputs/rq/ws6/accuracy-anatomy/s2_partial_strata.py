"""Sections 3 and 8 plus unscored-cell sensitivity. python3 -I s2_partial_strata.py -> s2_partial_strata.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = {}
CONTRASTS = [('deepseek', 'pol', 'a1'), ('deepseek', 'pol', 'pol_nocon'), ('deepseek', 'pol_nocon', 'a1'), ('gptoss', 'pol', 'a1'), ('glm', 'pol', 'a1'),
             ('deepseek', 'pol_noexp', 'a1'), ('gptoss', 'pol_forcectl', 'pol'), ('glm', 'pol_forcectl', 'pol')]

# ---- unscored cells (no evaluation.json in the run folder; frozen loader counts them as failures)
uns = {}
for m in MODELS:
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        u = [r for r in rr if r['tests_passed'] is None]
        uns[f'{m}/{a}'] = {'n_arm': len(rr), 'unscored': len(u), 'unscored_completed_called': sum(r['klass'] == 'completed' for r in u),
                           'unscored_capped_or_stopped': sum(r['klass'] != 'completed' for r in u)}
R['unscored_cells'] = uns

# ---- 3. partial credit vs binary, plus unscored sensitivity
pc = {}
for m, a, b in CONTRASTS:
    keys, A, B = matched(D, m, a, b)
    out = {'n_matched': len(keys)}
    out['binary_frozen'] = paired_ci(A, B, keys, lambda r: int(r['success']))
    sc = [k for k in keys if A[k]['tests_passed'] is not None and B[k]['tests_passed'] is not None]
    out['n_both_scored'] = len(sc)
    out['binary_scored_only'] = paired_ci(A, B, sc, lambda r: int(r['success']))
    # unscored counted as success (upper bound for the arm that holds them): diff if every unscored cell were a success
    up = lambda r: 1 if (r['success'] or r['tests_passed'] is None and r['klass'] == 'completed') else 0
    out['binary_unscored_completed_as_success'] = paired_ci(A, B, keys, up)
    out['partial_all_tests'] = paired_ci(A, B, sc, lambda r: partial_all(r))
    out['partial_substantive_tests'] = paired_ci(A, B, sc, lambda r: partial_sub(r) if partial_sub(r) is not None else 0.0)
    # z-statistics (est / bootstrap sd) and the correlation of the paired differences
    def z(x): return round(x['est'] / x['sd'], 2) if x and x['sd'] else None
    out['z_binary_scored'] = z(out['binary_scored_only'])
    out['z_partial_all'] = z(out['partial_all_tests'])
    out['z_partial_substantive'] = z(out['partial_substantive_tests'])
    # correlation between binary diff and partial diff across pairs
    xs = [int(A[k]['success']) - int(B[k]['success']) for k in sc]
    ys = [(partial_sub(A[k]) or 0) - (partial_sub(B[k]) or 0) for k in sc]
    mx, my = sum(xs) / len(xs), sum(ys) / len(ys)
    cov = sum((x - mx) * (y - my) for x, y in zip(xs, ys))
    out['corr_binary_vs_partial_diff'] = round(cov / math.sqrt(sum((x - mx) ** 2 for x in xs) * sum((y - my) ** 2 for y in ys)), 3)
    # partial credit among failures only (are failures nearer to correct in one arm?)
    fa = [r for k, r in A.items() if k in B and not r['success'] and partial_sub(r) is not None]
    fb = [r for k, r in B.items() if k in A and not r['success'] and partial_sub(r) is not None]
    out['partial_substantive_among_failures'] = {a: [len(fa), round(sum(partial_sub(r) for r in fa) / len(fa), 3)] if fa else None, b: [len(fb), round(sum(partial_sub(r) for r in fb) / len(fb), 3)] if fb else None}
    # failures with partial >= 0.5 ("near misses")
    out['near_miss_share_of_failures(partial>=0.5)'] = {a: round(sum(partial_sub(r) >= 0.5 for r in fa) / len(fa), 3) if fa else None, b: round(sum(partial_sub(r) >= 0.5 for r in fb) / len(fb), 3) if fb else None}
    # no-op-pass share among tests: dilution
    pc[f'{m}:{a}-{b}'] = out
R['partial_credit'] = pc

# ---- 8. accuracy by strata
def strat(name, fn, bins):
    res = {}
    for m in MODELS:
        for a in ARMS[m]:
            rr = list(D[(m, a)].values())
            res[f'{m}/{a}'] = {}
            for bn, pred in bins:
                s = [r for r in rr if pred(fn(r))]
                if s:
                    ci = mean_ci(s, lambda r: int(r['success']))
                    res[f'{m}/{a}'][bn] = [len(s), ci['est'], ci['lo'], ci['hi']]
    return res
def diffs(fn, bins):
    res = {}
    for m, a, b in CONTRASTS[:5]:
        keys, A, B = matched(D, m, a, b)
        res[f'{m}:{a}-{b}'] = {}
        for bn, pred in bins:
            ks = [k for k in keys if pred(fn(A[k]))]
            if ks:
                ci = paired_ci(A, B, ks, lambda r: int(r['success']))
                res[f'{m}:{a}-{b}'][bn] = [ci['n'], ci['est'], ci['lo'], ci['hi']]
    return res
DB = [('d1', lambda x: x == 1), ('d2', lambda x: x == 2), ('d3', lambda x: x == 3)]
AB = [('1app', lambda x: x == 1), ('2apps', lambda x: x == 2), ('3+apps', lambda x: x >= 3)]
CB = [('api<=10', lambda x: x <= 10), ('11-20', lambda x: 11 <= x <= 20), ('21-35', lambda x: 21 <= x <= 35), ('>35', lambda x: x > 35)]
PB = [('purchase', lambda x: x), ('no_purchase', lambda x: not x)]
R['strata'] = {}
for nm, fn, bins in [('gt_difficulty', lambda r: r['gt_difficulty'], DB), ('gt_num_apps', lambda r: r['gt_num_apps'], AB), ('gt_num_api_calls', lambda r: r['gt_num_api_calls'], CB),
                     ('requires_purchase', lambda r: META[r['task']]['requires_purchase'], PB)]:
    R['strata'][nm] = {'accuracy': strat(nm, fn, bins), 'paired_diff': diffs(fn, bins)}
# distribution of api_calls quantiles
v = sorted(META[t]['num_api_calls'] for t in META)
R['api_calls_quantiles'] = [v[int(p * (len(v) - 1))] for p in (0, .25, .5, .75, 1)]

# ---- a pre/post network-switch check on accuracy by arm
def post(r): return (r.get('first_ts') or '') > CUT
sw = {}
for m in ('deepseek', 'gptoss'):
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        pre = [r for r in rr if not post(r)]
        po = [r for r in rr if post(r)]
        sw[f'{m}/{a}'] = {'pre': [len(pre), round(sum(r['success'] for r in pre) / max(1, len(pre)), 3)], 'post': [len(po), round(sum(r['success'] for r in po) / max(1, len(po)), 3)]}
R['network_switch_accuracy'] = sw
# paired diffs restricted to pre- and post-switch (pair classified by the later of the two start times)
swp = {}
for m, a, b in CONTRASTS[:4]:
    keys, A, B = matched(D, m, a, b)
    if m == 'glm': continue
    pre = [k for k in keys if not post(A[k]) and not post(B[k])]
    po = [k for k in keys if post(A[k]) or post(B[k])]
    swp[f'{m}:{a}-{b}'] = {'pre': paired_ci(A, B, pre, lambda r: int(r['success'])), 'post': paired_ci(A, B, po, lambda r: int(r['success']))}
R['network_switch_paired'] = swp

json.dump(R, open(os.path.join(HERE, 's2_partial_strata.json'), 'w'), indent=1)
print(json.dumps(R['unscored_cells'], indent=0)[:1500])
for k, v in pc.items():
    print(k, {kk: vv for kk, vv in v.items()})
print(R['api_calls_quantiles'])
for nm in R['strata']:
    print(nm)
    for k, v in R['strata'][nm]['accuracy'].items(): print('  acc', k, {bn: (x[0], x[1]) for bn, x in v.items()})
    for k, v in R['strata'][nm]['paired_diff'].items(): print('  diff', k, {bn: (x[0], x[1], x[2], x[3]) for bn, x in v.items()})
print(sw); print(swp)
