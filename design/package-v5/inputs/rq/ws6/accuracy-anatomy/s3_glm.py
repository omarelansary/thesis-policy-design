"""Section 4: GLM mechanism. python3 -I s3_glm.py -> s3_glm.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import statistics

R = {}
CALLS = collections.defaultdict(list)
for c in load_calls():
    CALLS[(c['model'], c['arm'], c['task'])].append(c)

A = D[('glm', 'a1')]
P = D[('glm', 'pol')]
keys = sorted(set(A) & set(P))
wr = lambda r: feat(r)['wrapper_calls'] > 0


def summ(rs):
    if not rs:
        return None
    ff = [feat(r) for r in rs]
    ci = mean_ci(rs, lambda r: int(r['success']))
    return {'n': len(rs), 'success': ci['est'], 'ci': [ci['lo'], ci['hi']], 'capped': round(sum(r['klass'] == 'capped' for r in rs) / len(rs), 3),
            'median_steps': statistics.median(r['steps'] for r in rs), 'median_login_calls': statistics.median(f['login_calls'] for f in ff),
            'median_search_calls': statistics.median(f['n_search_calls'] for f in ff), 'mean_bill': round(statistics.mean(r['bill'] for r in rs)),
            'mean_prompt_per_request': round(statistics.mean(f['req_mean_prompt'] for f in ff if f['req_mean_prompt']))}


R['a1_by_wrapper_use'] = {'used_tools__call': summ([r for r in A.values() if wr(r)]), 'never_used': summ([r for r in A.values() if not wr(r)])}
R['pol_by_wrapper_use'] = {'used_tools__call': summ([r for r in P.values() if wr(r)]), 'never_used': summ([r for r in P.values() if not wr(r)])}
# search then loop: do no-wrapper tasks search?
nw = [r for r in A.values() if not wr(r)]
R['a1_never_used_wrapper'] = {'share_with_at_least_one_search': round(sum(feat(r)['n_search_calls'] > 0 for r in nw) / len(nw), 3),
                              'loop_signature_share': round(sum(is_loop(feat(r)) for r in nw) / len(nw), 3), 'capped_share': round(sum(r['klass'] == 'capped' for r in nw) / len(nw), 3),
                              'top_repeated_call_is_login': round(sum('__login(' in (feat(r)['env_top_dup_code'] or '') for r in nw) / len(nw), 3),
                              'success': sum(r['success'] for r in nw)}
# request-level: tool-array size, prompt size, finish reasons
req = {}
for arm in ('a1', 'pol'):
    cs = [c for k, v in CALLS.items() if k[0] == 'glm' and k[1] == arm for c in v]
    ok = [c for c in cs if c['status'] == 'ok']
    req[arm] = {'requests': len(cs), 'error_requests': len(cs) - len(ok), 'n_tools_mean': round(statistics.mean(c['n_tools'] for c in ok), 1),
                'n_tools_min_max': [min(c['n_tools'] for c in ok), max(c['n_tools'] for c in ok)], 'prompt_mean': round(statistics.mean(c['prompt'] for c in ok)),
                'prompt_median': statistics.median(c['prompt'] for c in ok), 'cached_share': round(sum(c['cached'] for c in ok) / sum(c['prompt'] for c in ok), 3),
                'finish': dict(collections.Counter(c['finish'] for c in ok)), 'completion_mean': round(statistics.mean(c['completion'] for c in ok), 1),
                'reasoning_mean': round(statistics.mean(c['reasoning'] or 0 for c in ok), 1)}
# request-level in loop vs non-loop a1 tasks
for nm, sel in [('a1_loop_tasks', lambda r: is_loop(feat(r))), ('a1_nonloop_tasks', lambda r: not is_loop(feat(r)))]:
    rs = [r for r in A.values() if sel(r)]
    ok = [c for r in rs for c in CALLS[('glm', 'a1', r['task'])] if c['status'] == 'ok']
    req[nm] = {'tasks': len(rs), 'requests': len(ok), 'prompt_mean': round(statistics.mean(c['prompt'] for c in ok)), 'completion_mean': round(statistics.mean(c['completion'] for c in ok), 1),
               'finish': dict(collections.Counter(c['finish'] for c in ok)), 'req_error_rate': round(sum(1 for r in rs for c in CALLS[('glm', 'a1', r['task'])] if c['status'] != 'ok') / (len(ok) + sum(1 for r in rs for c in CALLS[('glm', 'a1', r['task'])] if c['status'] != 'ok')), 3)}
R['requests'] = req
# bill burned in loops (a1)
tot = sum(r['bill'] for r in A.values())
lp = sum(r['bill'] for r in A.values() if r['klass'] == 'capped')
R['a1_bill_share_in_capped_tasks'] = round(lp / tot, 3)
R['pol_bill_share_in_capped_tasks'] = round(sum(r['bill'] for r in P.values() if r['klass'] == 'capped') / sum(r['bill'] for r in P.values()), 3)

# ---- decomposition of the +0.427
nwk = [k for k in keys if not wr(A[k])]
wk = [k for k in keys if wr(A[k])]
dec = {'a1_never_used_wrapper': {'n': len(nwk), 'share': round(len(nwk) / len(keys), 3), 'a1_success': round(sum(A[k]['success'] for k in nwk) / len(nwk), 3), 'pol_success': mean_ci([P[k] for k in nwk], lambda r: int(r['success'])),
                                  'paired_diff': paired_ci(P, A, nwk, lambda r: int(r['success']))},
       'a1_used_wrapper': {'n': len(wk), 'share': round(len(wk) / len(keys), 3), 'a1_success': round(sum(A[k]['success'] for k in wk) / len(wk), 3), 'pol_success': mean_ci([P[k] for k in wk], lambda r: int(r['success'])),
                           'paired_diff': paired_ci(P, A, wk, lambda r: int(r['success']))}}
dec['contribution_to_total_diff'] = {'from_never_used': round(len(nwk) / len(keys) * dec['a1_never_used_wrapper']['paired_diff']['est'], 4), 'from_used': round(len(wk) / len(keys) * dec['a1_used_wrapper']['paired_diff']['est'], 4)}
# a1 capped (any) vs not
ck = [k for k in keys if A[k]['klass'] == 'capped']
uk = [k for k in keys if A[k]['klass'] != 'capped']
dec['a1_capped'] = {'n': len(ck), 'pol_success': mean_ci([P[k] for k in ck], lambda r: int(r['success'])), 'paired_diff': paired_ci(P, A, ck, lambda r: int(r['success']))}
dec['a1_not_capped'] = {'n': len(uk), 'a1_success': mean_ci([A[k] for k in uk], lambda r: int(r['success'])), 'pol_success': mean_ci([P[k] for k in uk], lambda r: int(r['success'])), 'paired_diff': paired_ci(P, A, uk, lambda r: int(r['success']))}
# pol success on the tasks A1 did not cap vs tasks A1 capped (is the capped set harder?)
dec['difficulty_of_capped_vs_not'] = {'mean_difficulty_a1_capped': round(statistics.mean(META[k]['difficulty'] for k in ck), 2), 'mean_difficulty_a1_not_capped': round(statistics.mean(META[k]['difficulty'] for k in uk), 2),
                                      'mean_apps_a1_capped': round(statistics.mean(META[k]['num_apps'] for k in ck), 2), 'mean_apps_a1_not_capped': round(statistics.mean(META[k]['num_apps'] for k in uk), 2),
                                      'mean_api_calls_a1_capped': round(statistics.mean(META[k]['num_api_calls'] for k in ck), 1), 'mean_api_calls_a1_not_capped': round(statistics.mean(META[k]['num_api_calls'] for k in uk), 1)}
# standardised: pol success on a1-capped, restricted to difficulty-matched? report by difficulty
dec['pol_success_on_a1_capped_by_difficulty'] = {d: [sum(1 for k in ck if META[k]['difficulty'] == d), round(sum(P[k]['success'] for k in ck if META[k]['difficulty'] == d) / max(1, sum(1 for k in ck if META[k]['difficulty'] == d)), 3)] for d in (1, 2, 3)}
dec['pol_success_on_a1_not_capped_by_difficulty'] = {d: [sum(1 for k in uk if META[k]['difficulty'] == d), round(sum(P[k]['success'] for k in uk if META[k]['difficulty'] == d) / max(1, sum(1 for k in uk if META[k]['difficulty'] == d)), 3)] for d in (1, 2, 3)}
R['decomposition'] = dec
# subtasks that use no search in a1 (8 tasks) etc: how a1-capped relates to number of apps in task
g = collections.defaultdict(list)
for k in keys:
    g[min(META[k]['num_apps'], 3)].append(wr(A[k]))
R['wrapper_use_share_by_apps'] = {kk: [len(v), round(sum(v) / len(v), 3)] for kk, v in sorted(g.items())}
g = collections.defaultdict(list)
for k in keys:
    g[META[k]['difficulty']].append(wr(A[k]))
R['wrapper_use_share_by_difficulty'] = {kk: [len(v), round(sum(v) / len(v), 3)] for kk, v in sorted(g.items())}
# scenario overdispersion of wrapper use (3 variants)
sc = collections.defaultdict(list)
for k in keys:
    sc[A[k]['scen']].append(wr(A[k]))
cnt = collections.Counter(sum(v) for v in sc.values() if len(v) == 3)
pbar = sum(sum(v) for v in sc.values()) / sum(len(v) for v in sc.values())
R['wrapper_use_variants_per_scenario'] = {'observed(0..3 of 3)': [cnt.get(i, 0) for i in range(4)], 'binomial_expected': [round(139 * x, 1) for x in [(1 - pbar) ** 3, 3 * pbar * (1 - pbar) ** 2, 3 * pbar ** 2 * (1 - pbar), pbar ** 3]], 'p_use': round(pbar, 3)}
# does wrapper use depend on timing (clock hour of the task start)?
hrs = collections.defaultdict(list)
for r in A.values():
    hrs[(r['first_ts'] or '')[:10]].append(wr(r))
R['wrapper_use_by_day'] = {d: [len(v), round(sum(v) / len(v), 2)] for d, v in sorted(hrs.items())}
# pol arm residual caps
cap = [r for r in P.values() if r['klass'] == 'capped']
R['pol_capped'] = {'n': len(cap), 'used_wrapper': sum(wr(r) for r in cap), 'loop_signature': sum(is_loop(feat(r)) for r in cap), 'median_declared_n': statistics.median(r['declared'] for r in cap),
                   'declared_n_median_all_pol': statistics.median(r['declared'] for r in P.values()), 'median_searches': statistics.median(feat(r)['n_search_calls'] for r in cap)}
# pol loop tasks (loop signature, any outcome)
lp = [r for r in P.values() if is_loop(feat(r))]
R['pol_loop_signature_tasks'] = {'n': len(lp), 'success': sum(r['success'] for r in lp), 'used_wrapper': sum(wr(r) for r in lp)}
# pol failures that are not loops: what are they
R['pol_wrong_by_code'] = dict(collections.Counter(code(r) for r in P.values() if not r['success']))
# conditional comparison: pol tasks where a1 would not loop vs a1 success on a1-not-capped

# ---- timing / block heterogeneity (a1 loop rate varies over the run) and the development-run replicate
import re
def cidx(r): return int(re.search(r'-p1-c(\d+)', r['folder']).group(1))
blocks = collections.defaultdict(list)
for k in keys:
    blocks[(cidx(A[k]) - 1) // 20].append(k)
R['by_scenario_block_of_20'] = {}
for b, ks in sorted(blocks.items()):
    R['by_scenario_block_of_20'][f'c{b*20+1}-c{b*20+20}'] = {'n': len(ks), 'a1_start': min(A[k]['first_ts'] for k in ks)[:13], 'a1_never_used_wrapper': round(sum(not wr(A[k]) for k in ks) / len(ks), 2),
        'a1_cap': round(sum(A[k]['klass'] == 'capped' for k in ks) / len(ks), 2), 'a1_success': round(sum(A[k]['success'] for k in ks) / len(ks), 2), 'pol_success': round(sum(P[k]['success'] for k in ks) / len(ks), 2),
        'diff': paired_ci(P, A, ks, lambda r: int(r['success']))}
# development (train) runs, same arms, 10 other scenarios, run 2026-12-13 20:00-22:00Z
TR = os.path.join(PKG, 'inputs', 'pilot', 'local', 'runs-rq-train')
dev = {}
for arm in ('a1', 'pol'):
    tot = collections.Counter()
    import glob
    for d in sorted(glob.glob(os.path.join(TR, f'scgl-c1-{arm}-p1-c*'))):
        try: st = json.load(open(d + '/stats.json'))['tasks']
        except Exception: continue
        try: ev = json.load(open(d + '/evaluation.json'))['individual']
        except Exception: ev = {}
        used = collections.defaultdict(bool)
        try:
            for l in open(d + '/events.jsonl'):
                e = json.loads(l)
                if e['type'] == 'call' and e['name'] == 'tools__call': used[e['task']] = True
        except Exception: pass
        for t, rec in st.items():
            tot['n'] += 1; tot['succ'] += bool(ev.get(t, {}).get('success')); tot['cap'] += str(rec.get('terminated')) == 'step_cap'; tot['used'] += used[t]
    dev[arm] = dict(tot)
R['development_glm_replicate'] = dev

json.dump(R, open(os.path.join(HERE, 's3_glm.json'), 'w'), indent=1)
print(json.dumps({k: R[k] for k in ('by_scenario_block_of_20','development_glm_replicate')}))
