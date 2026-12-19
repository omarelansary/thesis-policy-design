"""Sections 1-2: failure taxonomy and discordant pairs. python3 -I s1_taxonomy.py -> s1_taxonomy.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *

R = {}
# ---- 1. taxonomy by model, arm
tax = {}
for m in MODELS:
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        n = len(rr)
        cnt = collections.Counter(code(r) for r in rr)
        tab = {}
        for c, k in sorted(cnt.items(), key=lambda x: -x[1]):
            ci = mean_ci(rr, lambda r, c=c: 1.0 if code(r) == c else 0.0)
            tab[c] = {'n': k, 'rate': round(k / n, 3), 'ci': [ci['lo'], ci['hi']]}
        # flags across all task-passes
        fl = {}
        def flag(name, fn):
            ci = mean_ci(rr, lambda r: 1.0 if fn(r) else 0.0)
            fl[name] = {'n': sum(1 for r in rr if fn(r)), 'rate': ci['est'], 'ci': [ci['lo'], ci['hi']]}
        flag('identical_call_loop', lambda r: is_loop(feat(r)))
        flag('401_errors>=3', lambda r: n401(feat(r)) >= 3)
        flag('any_text_only_request', lambda r: feat(r)['req_text_only'] >= 1)
        flag('text_only>=4', lambda r: feat(r)['req_text_only'] >= 4)
        flag('all_error_steps>=5', lambda r: feat(r)['all_error_steps_ev'] >= 5)
        flag('tools__call_never_used', lambda r: feat(r)['wrapper_calls'] == 0)
        flag('place_order_attempted(events)', lambda r: feat(r)['po_calls_ev'] > 0)
        flag('place_order_error(events)', lambda r: feat(r)['po_err_ev'] > 0)
        flag('request_error(any)', lambda r: feat(r)['req_err'] > 0)
        # failure-code by flag: success rate given flag
        cond = {}
        for name, fn in [('identical_call_loop', lambda r: is_loop(feat(r))), ('401_errors>=3', lambda r: n401(feat(r)) >= 3),
                         ('all_error_steps>=5', lambda r: feat(r)['all_error_steps_ev'] >= 5), ('place_order_attempted', lambda r: feat(r)['po_calls_ev'] > 0)]:
            a1 = [r for r in rr if fn(r)]
            b1 = [r for r in rr if not fn(r)]
            cond[name] = {'with': [len(a1), round(sum(r['success'] for r in a1) / len(a1), 3) if a1 else None], 'without': [len(b1), round(sum(r['success'] for r in b1) / len(b1), 3) if b1 else None]}
        # partial credit of wrong tasks
        wr = [r for r in rr if code(r).startswith('wrong:')]
        pw = [partial_sub(r) for r in wr if partial_sub(r) is not None]
        tax[f'{m}/{a}'] = {'n': n, 'success': {'n': sum(r['success'] for r in rr), 'rate': round(sum(r['success'] for r in rr) / n, 3)}, 'codes': tab, 'flags': fl, 'success_given_flag': cond,
                           'wrong_partial_substantive_mean': round(sum(pw) / len(pw), 3) if pw else None, 'wrong_n_scored': len(pw)}
R['taxonomy'] = tax

# ---- 2. discordant pairs
def trans(m, a, b):
    keys, A, B = matched(D, m, a, b)
    M = collections.Counter()
    for k in keys:
        M[(code(A[k]), code(B[k]))] += 1
    disc = []
    for k in keys:
        x, y = A[k], B[k]
        if x['success'] != y['success']:
            f = META[k]
            disc.append({'task': k, 'scen': x['scen'], 'only': a if x['success'] else b, 'code_' + a: code(x), 'code_' + b: code(y), 'difficulty': f['difficulty'], 'num_apps': f['num_apps'],
                         'api_calls': f['num_api_calls'], 'requires_purchase': f['requires_purchase'], 'instr': f['instruction'][:90],
                         'partial_' + a: partial_sub(x), 'partial_' + b: partial_sub(y), 'steps_' + a: x['steps'], 'steps_' + b: y['steps']})
    oa = [d for d in disc if d['only'] == a]
    ob = [d for d in disc if d['only'] == b]
    scen_a = collections.Counter(d['scen'] for d in oa)
    scen_b = collections.Counter(d['scen'] for d in ob)
    # McNemar exact
    from math import comb
    n01, n10 = len(oa), len(ob)
    nn = n01 + n10
    kk = min(n01, n10)
    p = min(1.0, 2 * sum(comb(nn, i) for i in range(0, kk + 1)) / 2 ** nn) if nn else 1.0
    def mean_attr(L, k): return round(sum(d[k] for d in L) / len(L), 2) if L else None
    allk = [META[k] for k in keys]
    return {'a': a, 'b': b, 'n': len(keys), 'only_%s' % a: n01, 'only_%s' % b: n10, 'both': sum(1 for k in keys if A[k]['success'] and B[k]['success']), 'neither': sum(1 for k in keys if not A[k]['success'] and not B[k]['success']),
            'mcnemar_exact_p': round(p, 4),
            'acc_diff_%s_minus_%s' % (a, b): paired_ci(A, B, keys, lambda r: int(r['success'])),
            'transitions_code_%s_to_%s' % (a, b): {f'{x} -> {y}': v for (x, y), v in sorted(M.items(), key=lambda t: -t[1]) if x != y or x != 'success'},
            'only_a_by_code_in_b': dict(collections.Counter(d['code_' + b] for d in oa)), 'only_b_by_code_in_a': dict(collections.Counter(d['code_' + a] for d in ob)),
            'scenarios_with_discordance': {'only_a': len(scen_a), 'only_b': len(scen_b), 'max_per_scen_a': max(scen_a.values()) if scen_a else 0, 'max_per_scen_b': max(scen_b.values()) if scen_b else 0,
                                           'scenarios_total': len({META[k]['instruction'][:0] or k.split('_')[0] for k in keys})},
            'difficulty_mean': {'only_a': mean_attr(oa, 'difficulty'), 'only_b': mean_attr(ob, 'difficulty'), 'all_matched': round(sum(x['difficulty'] for x in allk) / len(allk), 2)},
            'num_apps_mean': {'only_a': mean_attr(oa, 'num_apps'), 'only_b': mean_attr(ob, 'num_apps'), 'all_matched': round(sum(x['num_apps'] for x in allk) / len(allk), 2)},
            'requires_purchase_share': {'only_a': round(sum(d['requires_purchase'] for d in oa) / len(oa), 2) if oa else None, 'only_b': round(sum(d['requires_purchase'] for d in ob) / len(ob), 2) if ob else None, 'all_matched': round(sum(x['requires_purchase'] for x in allk) / len(allk), 2)},
            'discordant': disc}


R['pairs'] = {}
for m, a, b in [('deepseek', 'pol', 'a1'), ('deepseek', 'pol', 'pol_nocon'), ('deepseek', 'pol_nocon', 'a1'), ('gptoss', 'pol', 'a1'), ('glm', 'pol', 'a1')]:
    R['pairs'][f'{m}:{a}_vs_{b}'] = trans(m, a, b)

json.dump(R, open(os.path.join(HERE, 's1_taxonomy.json'), 'w'), indent=1)

# ---- compact print
for k, v in tax.items():
    print(k, v['n'], 'succ', v['success']['rate'])
    print('   ', {c: (x['n'], x['rate']) for c, x in v['codes'].items()})
    print('    flags', {c: (x['n'], x['rate']) for c, x in v['flags'].items()})
for k, v in R['pairs'].items():
    print('\n', k, {kk: vv for kk, vv in v.items() if kk not in ('discordant',)})
