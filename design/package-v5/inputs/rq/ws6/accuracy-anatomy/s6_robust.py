"""Robustness: scenario-level sign-flip permutation tests, leave-one-scenario-out, trimming vs a null, regression-to-the-mean benchmark,
noise floor between near-identical arms, two-part (finish x correct) decomposition. python3 -I s6_robust.py -> s6_robust.json"""
import sys, os, random; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = {}
C = [('deepseek', 'pol', 'a1'), ('deepseek', 'pol', 'pol_nocon'), ('deepseek', 'pol_nocon', 'a1'), ('gptoss', 'pol', 'a1'), ('glm', 'pol', 'a1')]


def scen_nets(m, a, b):
    keys, A, B = matched(D, m, a, b)
    sc = collections.defaultdict(lambda: [0, 0])
    for k in keys:
        sc[A[k]['scen']][0] += int(A[k]['success']) - int(B[k]['success'])
        sc[A[k]['scen']][1] += 1
    return keys, A, B, sc


rnd = random.Random(20261219)
out = {}
for m, a, b in C:
    keys, A, B, sc = scen_nets(m, a, b)
    n = len(keys)
    nets = [(s, v[0], v[1]) for s, v in sc.items()]
    obs = sum(x[1] for x in nets) / n
    # sign-flip permutation at scenario level (the unit of resampling in the frozen analysis)
    N = 50000
    ge = 0
    for _ in range(N):
        t = sum(x[1] * (1 if rnd.random() < .5 else -1) for x in nets) / n
        if abs(t) >= abs(obs) - 1e-12: ge += 1
    p = (ge + 1) / (N + 1)
    # leave-one-scenario-out range
    tot = sum(x[1] for x in nets)
    loo = [(tot - x[1]) / (n - x[2]) for x in nets]
    # trimming: drop the k scenarios with the largest net benefit; compare to the same trimming under the sign-flip null
    res = {}
    for k in (3, 5, 10):
        top = sorted(nets, key=lambda x: -x[1])[:k]
        dropped = set(s for s, _, _ in top)
        rest = [x for x in nets if x[0] not in dropped]
        tr = sum(x[1] for x in rest) / sum(x[2] for x in rest)
        nulls = []
        for _ in range(3000):
            fl = [(s, v * (1 if rnd.random() < .5 else -1), c) for s, v, c in nets]
            tp = sorted(fl, key=lambda x: -x[1])[:k]
            ds = set(s for s, _, _ in tp)
            rr = [x for x in fl if x[0] not in ds]
            nulls.append(sum(x[1] for x in rr) / sum(x[2] for x in rr))
        nulls.sort()
        res[f'drop_top{k}'] = {'diff': round(tr, 4), 'null_median': round(nulls[len(nulls) // 2], 4), 'null_95%': [round(nulls[75], 4), round(nulls[2925], 4)], 'above_null_95%_upper': tr > nulls[2925]}
    pos = sum(1 for x in nets if x[1] > 0); neg = sum(1 for x in nets if x[1] < 0)
    # scenario-level sign test
    from math import comb
    nn = pos + neg; kk = min(pos, neg)
    psign = min(1.0, 2 * sum(comb(nn, i) for i in range(kk + 1)) / 2 ** nn)
    out[f'{m}:{a}-{b}'] = {'n': n, 'G': len(nets), 'diff': round(obs, 4), 'perm_p_two_sided': round(p, 4), 'scenario_sign_test_p': round(psign, 4), 'scenarios_pos_neg_zero': [pos, neg, len(nets) - pos - neg],
                           'loo_min_max': [round(min(loo), 4), round(max(loo), 4)], 'trim_vs_null': res,
                           'max_abs_scenario_net': max(abs(x[1]) for x in nets)}
R['permutation_loo_trim'] = out

# ---- regression-to-the-mean benchmark: success of an independent redraw among tasks that capped / failed in the reference arm
rtm = {}
def redraw(m, ref, other, cond, nm):
    keys, A, B = matched(D, m, ref, other)
    ks = [k for k in keys if cond(A[k])]
    rtm[f'{m}: {nm} in {ref} -> success in {other}'] = [len(ks), sum(B[k]['success'] for k in ks), round(sum(B[k]['success'] for k in ks) / max(1, len(ks)), 3)]
redraw('deepseek', 'a1', 'pol', lambda r: r['klass'] == 'capped', 'capped')
redraw('deepseek', 'a1', 'pol_nocon', lambda r: r['klass'] == 'capped', 'capped')
redraw('deepseek', 'pol_nocon', 'pol', lambda r: r['klass'] == 'capped', 'capped')
redraw('deepseek', 'pol_nocon', 'a1', lambda r: r['klass'] == 'capped', 'capped')
redraw('deepseek', 'pol', 'pol_nocon', lambda r: r['klass'] == 'policy_stop', 'policy-stopped')
redraw('deepseek', 'pol', 'a1', lambda r: r['klass'] == 'policy_stop', 'policy-stopped')
redraw('deepseek', 'pol_nocon', 'pol', lambda r: not r['success'], 'failed')
redraw('deepseek', 'pol', 'pol_nocon', lambda r: not r['success'], 'failed')
redraw('deepseek', 'a1', 'pol', lambda r: not r['success'], 'failed')
redraw('deepseek', 'pol', 'a1', lambda r: not r['success'], 'failed')
redraw('deepseek', 'a1', 'pol', lambda r: r['success'], 'success')
redraw('deepseek', 'pol', 'a1', lambda r: r['success'], 'success')
redraw('deepseek', 'pol_nocon', 'pol', lambda r: r['success'], 'success')
redraw('gptoss', 'a1', 'pol', lambda r: r['klass'] == 'capped', 'capped')
redraw('gptoss', 'a1', 'pol', lambda r: not r['success'], 'failed')
redraw('gptoss', 'pol', 'a1', lambda r: not r['success'], 'failed')
redraw('gptoss', 'a1', 'pol', lambda r: r['success'], 'success')
redraw('gptoss', 'pol', 'a1', lambda r: r['success'], 'success')
redraw('glm', 'a1', 'pol', lambda r: r['klass'] == 'capped', 'capped')
redraw('glm', 'pol', 'a1', lambda r: r['klass'] == 'capped', 'capped')
redraw('glm', 'a1', 'pol', lambda r: r['success'], 'success')
redraw('glm', 'pol', 'a1', lambda r: r['success'], 'success')
R['redraw_success_rates'] = rtm

# ---- noise floor: discordance between arms and between near-identical configurations
nf = {}
for m, a, b in C + [('gptoss', 'pol_forcectl', 'pol'), ('glm', 'pol_forcectl', 'pol'), ('deepseek', 'pol_noexp', 'a1')]:
    keys, A, B = matched(D, m, a, b)
    disc = sum(A[k]['success'] != B[k]['success'] for k in keys)
    ns = [k for k in keys if A[k]['klass'] != 'policy_stop' and B[k]['klass'] != 'policy_stop']
    nf[f'{m}:{a}-{b}'] = {'n': len(keys), 'discordant': disc, 'rate': round(disc / len(keys), 3), 'only_a': sum(A[k]['success'] and not B[k]['success'] for k in keys), 'only_b': sum(B[k]['success'] and not A[k]['success'] for k in keys),
                          'n_neither_stopped': len(ns), 'discordant_neither_stopped': sum(A[k]['success'] != B[k]['success'] for k in ns)}
# trajectory reproducibility between pol and pol_nocon on DeepSeek
S, N = D[('deepseek', 'pol')], D[('deepseek', 'pol_nocon')]
ks = sorted(set(S) & set(N))
sd = [k for k in ks if S[k]['declared_names'] == N[k]['declared_names']]
nf['deepseek_pol_vs_nocon_reproducibility'] = {'pairs': len(ks), 'same_declared_set': len(sd), 'same_steps_all': sum(S[k]['steps'] == N[k]['steps'] for k in ks), 'same_steps_given_same_declared_set': sum(S[k]['steps'] == N[k]['steps'] for k in sd),
                                               'same_success_all': sum(S[k]['success'] == N[k]['success'] for k in ks), 'same_success_given_same_declared_set': sum(S[k]['success'] == N[k]['success'] for k in sd)}
R['noise_floor'] = nf

# ---- two-part decomposition: finished (completed_called) and correct given finished
tp = {}
for m in MODELS:
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        fin = [r for r in rr if r['klass'] == 'completed']
        tp[f'{m}/{a}'] = {'n': len(rr), 'finished_share': mean_ci(rr, lambda r: 1.0 if r['klass'] == 'completed' else 0.0), 'correct_given_finished': [len(fin), round(sum(r['success'] for r in fin) / len(fin), 3)],
                          'success': round(sum(r['success'] for r in rr) / len(rr), 3)}
R['two_part'] = tp

# ---- DeepSeek: the +0.029 as a sum over a1 code of net conversions
json.dump(R, open(os.path.join(HERE, 's6_robust.json'), 'w'), indent=1)
sq = lambda o: json.dumps(o, separators=(',', ':'))
for k, v in R['permutation_loo_trim'].items(): print(k, sq(v))
for k, v in R['redraw_success_rates'].items(): print(k, v)
for k, v in R['noise_floor'].items(): print(k, sq(v))
for k, v in R['two_part'].items(): print(k, v['finished_share']['est'], v['correct_given_finished'])
