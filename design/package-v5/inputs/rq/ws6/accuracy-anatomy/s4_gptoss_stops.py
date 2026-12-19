"""Sections 5 and 6: where gpt-oss's gain comes from; forced control; DeepSeek policy stops with twin counterfactuals and a step/budget replay.
python3 -I s4_gptoss_stops.py -> s4_gptoss_stops.json"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
import statistics

R = {}
CALLS = collections.defaultdict(list)
for c in load_calls():
    CALLS[(c['model'], c['arm'], c['task'])].append(c)

# ============ 5. gpt-oss
A = D[('gptoss', 'a1')]
P = D[('gptoss', 'pol')]
keys = sorted(set(A) & set(P))
g = {}
# a1 code -> pol success rate; pol code -> a1 success rate
def cross(X, Y, nx, ny):
    t = collections.defaultdict(lambda: [0, 0])
    for k in keys:
        c = code(X[k]) if code(X[k]) != 'success' else 'success'
        t[c][0] += 1
        t[c][1] += Y[k]['success']
    return {c: {'n': v[0], f'{ny}_success': v[1], 'rate': round(v[1] / v[0], 3)} for c, v in sorted(t.items(), key=lambda x: -x[1][0])}
g['a1_code_to_pol_success'] = cross(A, P, 'a1', 'pol')
g['pol_code_to_a1_success'] = cross(P, A, 'pol', 'a1')
# friction: tasks where a1 hit 'not a direct tool' errors
def fr(r, kind): return feat(r)['env_err_kinds'].get(kind, 0)
fric = {}
for nm, fn in [('a1_not_direct_tool_errors>0', lambda k: fr(A[k], 'not_direct_tool') > 0), ('a1_wrapper_errors>0', lambda k: fr(A[k], 'wrapper_error') > 0), ('a1_text_only>=1', lambda k: feat(A[k])['req_text_only'] >= 1),
               ('a1_all_error_steps>=5', lambda k: feat(A[k])['all_error_steps_ev'] >= 5), ('a1_capped', lambda k: A[k]['klass'] == 'capped'), ('a1_http_4xx_errors>=3', lambda k: sum(v for kk, v in feat(A[k])['env_err_kinds'].items() if kk.startswith('http_')) >= 3)]:
    for val in (True, False):
        ks = [k for k in keys if fn(k) == val]
        fric[f'{nm}={val}'] = {'n': len(ks), 'a1': round(sum(A[k]['success'] for k in ks) / len(ks), 3), 'pol': round(sum(P[k]['success'] for k in ks) / len(ks), 3), 'diff': paired_ci(P, A, ks, lambda r: int(r['success']))}
g['by_a1_trajectory_flag'] = fric
# error profile per task: a1 vs pol
prof = {}
for nm, X in (('a1', A), ('pol', P)):
    ff = [feat(X[k]) for k in keys]
    c = collections.Counter()
    for f in ff:
        for kk, v in f['env_err_kinds'].items(): c[kk] += v
    prof[nm] = {'mean_requests': round(statistics.mean(f['req_n'] for f in ff), 1), 'errors_per_task': {kk: round(v / len(ff), 2) for kk, v in c.items()}, 'mean_env_err_n': round(statistics.mean(f['env_err_n'] for f in ff), 2),
                'text_only_requests_per_task': round(statistics.mean(f['req_text_only'] for f in ff), 2), 'tasks_never_calling_complete_task': sum(f['complete_calls'] == 0 for f in ff),
                'mean_steps': round(statistics.mean(X[k]['steps'] for k in keys), 1)}
g['error_profile'] = prof
# text-only: what happens after a text-only request (task success by number of text-only requests)
to = collections.defaultdict(list)
for k in keys:
    to[min(feat(A[k])['req_text_only'], 3)].append(A[k]['success'])
g['a1_success_by_text_only_requests'] = {kk: [len(v), round(sum(v) / len(v), 3)] for kk, v in sorted(to.items())}
to = collections.defaultdict(list)
for k in keys:
    to[min(feat(P[k])['req_text_only'], 3)].append(P[k]['success'])
g['pol_success_by_text_only_requests'] = {kk: [len(v), round(sum(v) / len(v), 3)] for kk, v in sorted(to.items())}
# completed without calling complete_task?
g['complete_task_called_share'] = {'a1': round(sum(feat(A[k])['complete_calls'] > 0 for k in keys) / len(keys), 3), 'pol': round(sum(feat(P[k])['complete_calls'] > 0 for k in keys) / len(keys), 3)}
# success when complete_task called
for nm, X in (('a1', A), ('pol', P)):
    ks = [k for k in keys if feat(X[k])['complete_calls'] > 0]
    g[f'{nm}_success_given_complete_called'] = [len(ks), round(sum(X[k]['success'] for k in ks) / len(ks), 3)]
# difficulty strata already in s2; additional split: wrapper use in pol
g['pol_by_wrapper_use'] = {nm: [sum(1 for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val), round(sum(P[k]['success'] for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val) / max(1, sum(1 for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val)), 3)] for nm, val in (('used_tools__call', True), ('never', False))}
# a1 on the same tasks by whether pol used the wrapper
g['a1_on_tasks_by_pol_wrapper_use'] = {nm: [sum(1 for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val), round(sum(A[k]['success'] for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val) / max(1, sum(1 for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val)), 3)] for nm, val in (('pol_used_tools__call', True), ('pol_never', False))}
g['paired_diff_by_pol_wrapper_use'] = {nm: paired_ci(P, A, [k for k in keys if (feat(P[k])['wrapper_calls'] > 0) == val], lambda r: int(r['success'])) for nm, val in (('pol_used_tools__call', True), ('pol_never', False))}
# leave-scenarios-out: top scenarios driving the gain
sc = collections.defaultdict(int)
for k in keys: sc[A[k]['scen']] += int(P[k]['success']) - int(A[k]['success'])
srt = sorted(sc.items(), key=lambda x: -x[1])
tot = sum(sc.values())
g['scenario_concentration'] = {'total_net_gain_tasks': tot, 'top5_scenarios_net': [v for _, v in srt[:5]], 'scenarios_positive': sum(1 for v in sc.values() if v > 0), 'scenarios_negative': sum(1 for v in sc.values() if v < 0), 'scenarios_zero': sum(1 for v in sc.values() if v == 0),
                            'diff_dropping_top5_scenarios': paired_ci(P, A, [k for k in keys if A[k]['scen'] not in {s for s, _ in srt[:5]}], lambda r: int(r['success']))}
# forced control
F = D[('gptoss', 'pol_forcectl')]
fk = sorted(set(F) & set(P))
stops = []
for k in fk:
    if F[k]['klass'] == 'policy_stop':
        stops.append({'task': k, 'rule': F[k]['policy_stop']['reason'].split(':')[0], 'step': F[k]['policy_stop']['step'], 'pol_twin_success': P[k]['success'], 'pol_twin_steps': P[k]['steps'], 'pol_twin_code': code(P[k]),
                      'a1_twin_success': A[k]['success'] if k in A else None, 'bill_forcectl': round(F[k]['bill']), 'bill_pol_twin': round(P[k]['bill']), 'difficulty': META[k]['difficulty']})
g['forcectl'] = {'n_matched': len(fk), 'stopped': len(stops), 'stops': stops, 'stops_where_pol_twin_succeeded': sum(s['pol_twin_success'] for s in stops),
                 'forcectl_success_on_non_stopped': [sum(1 for k in fk if F[k]['klass'] != 'policy_stop'), sum(F[k]['success'] for k in fk if F[k]['klass'] != 'policy_stop')],
                 'pol_success_on_same_non_stopped': sum(P[k]['success'] for k in fk if F[k]['klass'] != 'policy_stop'),
                 'forcectl_vs_pol': paired_ci(F, P, fk, lambda r: int(r['success'])),
                 'excluding_stopped_tasks': paired_ci(F, P, [k for k in fk if F[k]['klass'] != 'policy_stop'], lambda r: int(r['success']))}
# GLM forcectl
GF = D[('glm', 'pol_forcectl')]
GP = D[('glm', 'pol')]
gk = sorted(set(GF) & set(GP))
gstops = [{'task': k, 'rule': GF[k]['policy_stop']['reason'].split(':')[0], 'pol_twin_success': GP[k]['success'], 'pol_twin_code': code(GP[k]), 'loop': is_loop(feat(GF[k]))} for k in gk if GF[k]['klass'] == 'policy_stop']
g['glm_forcectl'] = {'n_matched': len(gk), 'stops': gstops, 'forcectl_vs_pol': paired_ci(GF, GP, gk, lambda r: int(r['success']))}
R['gptoss'] = g

# ============ 6. DeepSeek stops
S = D[('deepseek', 'pol')]
N = D[('deepseek', 'pol_nocon')]
A1 = D[('deepseek', 'a1')]
stopped = [k for k in S if S[k]['klass'] == 'policy_stop']
d = {'n_stopped_pol': len(stopped), 'stopped_matched_with_a1': sum(k in A1 for k in stopped), 'stopped_matched_with_nocon': sum(k in N for k in stopped), 'stopped_matched_with_both': sum(k in A1 and k in N for k in stopped)}
d['rule_counts'] = dict(collections.Counter(S[k]['policy_stop']['reason'].split(':')[0] for k in stopped))
tw = {}
for nm, T in (('a1', A1), ('pol_nocon', N)):
    ks = [k for k in stopped if k in T]
    byrule = {}
    for rule in sorted({S[k]['policy_stop']['reason'].split(':')[0] for k in ks}):
        kr = [k for k in ks if S[k]['policy_stop']['reason'].split(':')[0] == rule]
        byrule[rule] = {'n': len(kr), 'twin_success': sum(T[k]['success'] for k in kr), 'twin_capped': sum(T[k]['klass'] == 'capped' for k in kr),
                        'twin_completed_wrong': sum(T[k]['klass'] == 'completed' and not T[k]['success'] for k in kr)}
    saved = sum(T[k]['bill'] - S[k]['bill'] for k in ks)
    tot_T = sum(T[k]['bill'] for k in T if k in S)
    tot_T_matched = sum(T[k]['bill'] for k in set(T) & set(S))
    succ = sum(T[k]['success'] for k in ks)
    # twin successes by whether the twin's own steps exceeded 44 (could never be reached by the stop)
    late = sum(1 for k in ks if T[k]['success'] and T[k]['steps'] > 44)
    tw[nm] = {'n': len(ks), 'twin_success': succ, 'precision_of_stop(share_twin_failed)': round(1 - succ / len(ks), 3), 'twin_capped': sum(T[k]['klass'] == 'capped' for k in ks), 'twin_completed_wrong': sum(T[k]['klass'] == 'completed' and not T[k]['success'] for k in ks),
              'by_rule': byrule, 'bill_twin_on_stopped': round(sum(T[k]['bill'] for k in ks)), 'bill_pol_on_stopped': round(sum(S[k]['bill'] for k in ks)), 'bill_saved': round(saved),
              'bill_saved_share_of_matched_total_twin_bill': round(saved / tot_T_matched, 4), 'successes_lost_per_100k_saved': round(succ / (saved / 1e5), 3) if saved > 0 else None,
              'twin_successes_with_steps_gt_44': late, 'median_twin_steps_success': statistics.median(T[k]['steps'] for k in ks if T[k]['success']) if succ else None,
              'median_twin_steps_failed': statistics.median(T[k]['steps'] for k in ks if not T[k]['success']) if succ < len(ks) else None,
              'twin_success_given_difficulty': {dd: [sum(1 for k in ks if META[k]['difficulty'] == dd), sum(T[k]['success'] for k in ks if META[k]['difficulty'] == dd)] for dd in (1, 2, 3)}}
    # bootstrap of net accuracy effect of stops: success(pol) - success(twin) on stopped tasks relative to matched total handled elsewhere
d['twin_counterfactuals'] = tw
# per-stopped-task table (for the report)
d['stopped_tasks'] = [{'task': k, 'rule': S[k]['policy_stop']['reason'].split(':')[0], 'stop_step': S[k]['policy_stop']['step'], 'a1_success': A1[k]['success'] if k in A1 else None, 'a1_code': code(A1[k]) if k in A1 else None,
                       'a1_steps': A1[k]['steps'] if k in A1 else None, 'nocon_success': N[k]['success'] if k in N else None, 'nocon_code': code(N[k]) if k in N else None, 'nocon_steps': N[k]['steps'] if k in N else None,
                       'bill_pol': round(S[k]['bill']), 'bill_a1': round(A1[k]['bill']) if k in A1 else None, 'bill_nocon': round(N[k]['bill']) if k in N else None, 'difficulty': META[k]['difficulty'], 'purchase': META[k]['requires_purchase']} for k in sorted(stopped)]
# what distinguishes stopped tasks: pre-stop features at the stop point
d['stopped_features'] = {'median_declared_n': statistics.median(S[k]['declared'] for k in stopped), 'median_all_declared_n': statistics.median(S[k]['declared'] for k in S), 'mean_difficulty': round(statistics.mean(META[k]['difficulty'] for k in stopped), 2),
                         'mean_difficulty_all': round(statistics.mean(META[k]['difficulty'] for k in S), 2), 'mean_api_calls': round(statistics.mean(META[k]['num_api_calls'] for k in stopped), 1), 'mean_api_calls_all': round(statistics.mean(META[k]['num_api_calls'] for k in S), 1),
                         'share_401_ge3': round(sum(n401(feat(S[k])) >= 3 for k in stopped) / len(stopped), 3), 'share_401_ge3_all': round(sum(n401(feat(S[k])) >= 3 for k in S) / len(S), 3)}
# is pol's accuracy edge over a1 outside the stops?
mk = sorted(set(S) & set(A1))
ns = [k for k in mk if S[k]['klass'] != 'policy_stop']
d['pol_vs_a1_excluding_stopped_tasks'] = paired_ci(S, A1, ns, lambda r: int(r['success']))
d['pol_vs_a1_on_stopped_tasks'] = paired_ci(S, A1, [k for k in mk if S[k]['klass'] == 'policy_stop'], lambda r: int(r['success']))
d['pol_vs_a1_decomposition'] = {'diff_total': paired_ci(S, A1, mk, lambda r: int(r['success']))['est'], 'contribution_stopped': round(sum(int(S[k]['success']) - int(A1[k]['success']) for k in mk if S[k]['klass'] == 'policy_stop') / len(mk), 4),
                                'contribution_not_stopped': round(sum(int(S[k]['success']) - int(A1[k]['success']) for k in ns) / len(mk), 4)}
d['a1_capped_but_pol_not_stopped'] = sum(1 for k in mk if A1[k]['klass'] == 'capped' and S[k]['klass'] != 'policy_stop')
d['a1_capped_and_pol_success'] = sum(1 for k in mk if A1[k]['klass'] == 'capped' and S[k]['success'])
d['a1_capped_total'] = sum(1 for k in mk if A1[k]['klass'] == 'capped')

# ---- deployable replay of step-limit and budget rules on arms without control (nocon, a1): successes lost vs bill saved
def agent_requests(model, arm, task):
    cs = [c for c in CALLS[(model, arm, task)] if c['n_tools'] != 0 or arm in ('a1',)]
    return sorted(cs, key=lambda c: c['i'])
def replay(model, arm, T, Ls, Bs):
    # per task: list of per-request reference bills (ok requests), success
    per = {}
    for k, r in T.items():
        cs = [c for c in agent_requests(model, arm, k) if c['status'] == 'ok']
        per[k] = ([req_bill(c) for c in cs], r['success'], r['bill'])
    tot = sum(v[2] for v in per.values())
    out = {'n': len(per), 'total_bill': round(tot), 'successes': sum(v[1] for v in per.values()), 'step_limit': {}, 'budget': {}}
    for L in Ls:
        lost = 0; saved = 0.0; reached = 0
        for bl, s, b in per.values():
            if len(bl) > L:
                saved += sum(bl[L:])
                lost += s
                reached += 1
        out['step_limit'][L] = {'runs_reaching_limit': reached, 'precision_failed_among_reaching': round(1 - lost / reached, 3) if reached else None, 'successes_lost': lost, 'bill_saved': round(saved), 'saved_share': round(saved / tot, 4), 'lost_per_100k': round(lost / (saved / 1e5), 3) if saved else None}
    for B in Bs:
        lost = 0; saved = 0.0; reached = 0
        for bl, s, b in per.values():
            cum = 0.0; stop = None
            for j, x in enumerate(bl):
                cum += x
                if cum >= B and j < len(bl) - 1:
                    stop = j + 1; break
            if stop is not None:
                saved += sum(bl[stop:]); lost += s; reached += 1
        out['budget'][B] = {'runs_reaching_limit': reached, 'precision_failed_among_reaching': round(1 - lost / reached, 3) if reached else None, 'successes_lost': lost, 'bill_saved': round(saved), 'saved_share': round(saved / tot, 4), 'lost_per_100k': round(lost / (saved / 1e5), 3) if saved else None}
    return out
Ls = [20, 24, 28, 32, 36, 40, 44, 48]
Bs = [200000, 300000, 400000, 500000, 600000, 800000]
d['replay'] = {}
for model, arm in (('deepseek', 'a1'), ('deepseek', 'pol_nocon'), ('gptoss', 'a1'), ('gptoss', 'pol'), ('glm', 'pol')):
    d['replay'][f'{model}/{arm}'] = replay(model, arm, D[(model, arm)], Ls, Bs)
# reference: successes' request-count distribution
for model, arm in (('deepseek', 'a1'), ('deepseek', 'pol_nocon'), ('gptoss', 'a1'), ('gptoss', 'pol')):
    T = D[(model, arm)]
    sr = sorted(len([c for c in agent_requests(model, arm, k) if c['status'] == 'ok']) for k, r in T.items() if r['success'])
    fr_ = sorted(len([c for c in agent_requests(model, arm, k) if c['status'] == 'ok']) for k, r in T.items() if not r['success'])
    d.setdefault('request_count_quantiles', {})[f'{model}/{arm}'] = {'successes': [sr[int(p * (len(sr) - 1))] for p in (0, .5, .75, .9, .95, 1)], 'failures': [fr_[int(p * (len(fr_) - 1))] for p in (0, .5, .75, .9, .95, 1)]}
R['deepseek_stops'] = d
json.dump(R, open(os.path.join(HERE, 's4_gptoss_stops.json'), 'w'), indent=1)
def squash(o): return json.dumps(o, separators=(',', ':'))
print(squash({k: v for k, v in g.items() if k not in ('a1_code_to_pol_success', 'pol_code_to_a1_success')})[:6000])
print(squash(g['a1_code_to_pol_success'])); print(squash(g['pol_code_to_a1_success']))
print(squash({k: v for k, v in d.items() if k not in ('stopped_tasks', 'replay')})[:7000])
print(squash(d['replay']))
