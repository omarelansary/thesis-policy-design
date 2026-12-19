"""Section 7: place_order. python3 -I s5_place_order.py -> s5_place_order.json"""
import sys, os, re; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lib import *
from extract_features import parse_env

R = {}
EV = {}


def po_events(r):
    """events for place_order calls of this task-pass: (route_of_call: 'direct' if the call name is place_order itself, 'via_tools__call' if wrapped)"""
    path = os.path.join(PKG, r['folder'], 'events.jsonl')
    if path not in EV:
        d = collections.defaultdict(list)
        for l in open(path):
            e = json.loads(l)
            d[e['task']].append(e)
        EV.clear(); EV[path] = d
    ev = EV[path][r['task']]
    out = []
    cl = [e for e in ev if e['type'] == 'call']
    for e in cl:
        if (e.get('inner') or e['name']) == 'amazon__place_order':
            out.append('direct' if e['name'] == 'amazon__place_order' else 'via_tools__call')
    return out


rows = sorted(ROWS, key=lambda r: r['folder'])
POD = {}
for r in rows:
    POD[(r['model'], r['arm'], r['task'])] = po_events(r)

# ---- 1. attempts by arm, by requirement
tab = {}
for m in MODELS:
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        cell = collections.defaultdict(lambda: [0, 0])
        for r in rr:
            req = META[r['task']]['requires_purchase']
            att = len(POD[(m, a, r['task'])]) > 0
            c = cell[('required' if req else 'not_required', 'attempted' if att else 'not_attempted')]
            c[0] += 1
            c[1] += r['success']
        direct = sum(1 for r in rr if 'direct' in POD[(m, a, r['task'])])
        wrapped = sum(1 for r in rr if 'via_tools__call' in POD[(m, a, r['task'])])
        att_tasks = sum(1 for r in rr if POD[(m, a, r['task'])])
        tab[f'{m}/{a}'] = {'n': len(rr), 'attempted_any_route': att_tasks, 'attempted_direct': direct, 'attempted_via_tools__call': wrapped, 'frozen_flag_place_order': sum(r['place_order'] for r in rr),
                           'cells(n,successes)': {f'{k[0]}|{k[1]}': v for k, v in sorted(cell.items())},
                           'success_rate': {f'{k[0]}|{k[1]}': round(v[1] / v[0], 3) for k, v in sorted(cell.items())}}
R['attempts'] = tab
R['tasks_requiring_purchase'] = {'n': sum(v['requires_purchase'] for v in META.values()), 'of': len(META)}

# ---- 2. declared set and predictor
dec = {}
for m in MODELS:
    for a in ARMS[m]:
        if a == 'a1': continue
        rr = list(D[(m, a)].values())
        has = lambda r: 'amazon__place_order' in (r['declared_names'] or [])
        seed = lambda r: 'amazon__place_order' in (r['seeds'] or [])
        cell = collections.Counter()
        for r in rr:
            cell[('req' if META[r['task']]['requires_purchase'] else 'notreq', 'declared' if has(r) else 'not_declared')] += 1
        att_given_decl = [r for r in rr if has(r)]
        att_given_not = [r for r in rr if not has(r)]
        dec[f'{m}/{a}'] = {'declared_by_requirement': {f'{k[0]}|{k[1]}': v for k, v in sorted(cell.items())},
                           'attempt_rate_when_declared': [len(att_given_decl), round(sum(1 for r in att_given_decl if POD[(m, a, r['task'])]) / max(1, len(att_given_decl)), 3)],
                           'attempt_rate_when_not_declared': [len(att_given_not), round(sum(1 for r in att_given_not if POD[(m, a, r['task'])]) / max(1, len(att_given_not)), 3)],
                           'seed_contains_place_order': sum(seed(r) for r in rr)}
R['declared_set'] = dec

# ---- 3. effect of attempting on success (within the requirement strata), per arm; paired contrast between arms on required tasks
eff = {}
for m in MODELS:
    for a in ARMS[m]:
        rr = list(D[(m, a)].values())
        for req in (True, False):
            s = [r for r in rr if META[r['task']]['requires_purchase'] == req]
            at = [r for r in s if POD[(m, a, r['task'])]]
            na = [r for r in s if not POD[(m, a, r['task'])]]
            e = {'n': len(s), 'attempted': [len(at), round(sum(r['success'] for r in at) / max(1, len(at)), 3)], 'not_attempted': [len(na), round(sum(r['success'] for r in na) / max(1, len(na)), 3)]}
            if at:
                e['place_order_errors_per_attempting_task'] = round(sum(feat(r)['po_err_ev'] for r in at) / len(at), 2)
                e['attempting_tasks_with_any_error'] = sum(feat(r)['po_err_ev'] > 0 for r in at)
                e['success_given_error'] = [sum(feat(r)['po_err_ev'] > 0 for r in at), sum(r['success'] for r in at if feat(r)['po_err_ev'] > 0)]
                e['success_given_no_error'] = [sum(feat(r)['po_err_ev'] == 0 for r in at), sum(r['success'] for r in at if feat(r)['po_err_ev'] == 0)]
            eff[f'{m}/{a}|{"required" if req else "not_required"}'] = e
R['effect_of_attempt'] = eff

# ---- 4. error messages of place_order calls
msgs = collections.defaultdict(collections.Counter)
for r in rows:
    if not POD[(r['model'], r['arm'], r['task'])]: continue
    bn = os.path.basename(r['folder'])
    env = parse_env(os.path.join(PKG, r['folder'], 'experiments', 'outputs', bn, 'tasks', r['task'], 'logs', 'environment_io.md'))
    for _, c, o in env or []:
        if 'amazon__place_order' in c and not c.startswith("print('[{"):
            if 'Execution failed' in o[:60]:
                m = re.search(r'"message":"([^"]{0,70})', o) or re.search(r'Exception: (.{0,70})', o)
                msgs[f"{r['model']}/{r['arm']}"][(m.group(1) if m else o[:60]).strip()] += 1
            else:
                msgs[f"{r['model']}/{r['arm']}"]['OK'] += 1
R['place_order_outcomes'] = {k: dict(v.most_common(8)) for k, v in msgs.items()}

# ---- 5. paired accuracy and bill by requirement and by true attempt (corrected E7)
def bill_ratio(m, a, b, ks):
    A, B = D[(m, a)], D[(m, b)]
    items = [(A[k]['scen'], A[k]['bill'], B[k]['bill']) for k in ks]
    return ratio_ci_sum(items)
e7 = {}
for m, a, b in [('deepseek', 'pol', 'a1'), ('deepseek', 'pol_nocon', 'a1'), ('gptoss', 'pol', 'a1'), ('glm', 'pol', 'a1')]:
    keys, A, B = matched(D, m, a, b)
    def att(arm, k): return len(POD[(m, arm, k)]) > 0
    sets = {'all_matched': keys,
            'excl_frozen_flag(place_order direct in either arm)': [k for k in keys if not (A[k]['place_order'] or B[k]['place_order'])],
            'excl_true_attempt_in_either_arm(events)': [k for k in keys if not (att(a, k) or att(b, k))],
            'excl_required_purchase_tasks(oracle)': [k for k in keys if not META[k]['requires_purchase']],
            'only_required_purchase_tasks(oracle)': [k for k in keys if META[k]['requires_purchase']],
            'excl_true_attempt_in_either_or_required': [k for k in keys if not (att(a, k) or att(b, k) or META[k]['requires_purchase'])]}
    e7[f'{m}:{a}/{b}'] = {nm: {'n': len(ks), 'bill_ratio': bill_ratio(m, a, b, ks), 'acc_diff': paired_ci(A, B, ks, lambda r: int(r['success']))} for nm, ks in sets.items() if len(ks) >= 20}
R['bill_and_accuracy_by_place_order_sets'] = e7

# ---- 6. instructions of tasks where the exposure arm attempted and the task does not require a purchase (DeepSeek pol)
sus = []
for k, r in D[('deepseek', 'pol')].items():
    if POD[('deepseek', 'pol', k)] and not META[k]['requires_purchase']:
        sus.append({'task': k, 'instr': META[k]['instruction'][:110], 'success': r['success'], 'a1_attempted': bool(POD.get(('deepseek', 'a1', k))), 'a1_success': D[('deepseek', 'a1')][k]['success'] if k in D[('deepseek', 'a1')] else None, 'code': code(r)})
R['deepseek_pol_attempts_on_tasks_not_requiring_purchase'] = {'n': len(sus), 'success': sum(s['success'] for s in sus), 'a1_also_attempted': sum(s['a1_attempted'] for s in sus), 'examples': sus[:12]}
# required tasks never attempted (what do they do?)
miss = [k for k, r in D[('deepseek', 'a1')].items() if META[k]['requires_purchase'] and not POD[('deepseek', 'a1', k)]]
R['deepseek_a1_required_but_not_attempted'] = {'n': len(miss), 'success': sum(D[('deepseek', 'a1')][k]['success'] for k in miss), 'codes': dict(collections.Counter(code(D[('deepseek', 'a1')][k]) for k in miss))}

json.dump(R, open(os.path.join(HERE, 's5_place_order.json'), 'w'), indent=1)
sq = lambda o: json.dumps(o, separators=(',', ':'))
print(sq(R['tasks_requiring_purchase']))
for k, v in R['attempts'].items(): print(k, sq(v))
for k, v in R['declared_set'].items(): print(k, sq(v))
for k, v in R['effect_of_attempt'].items(): print(k, sq(v))
print(sq(R['place_order_outcomes']))
for k, v in e7.items():
    print(k)
    for nm, x in v.items(): print('   ', nm, x['n'], x['bill_ratio'], (x['acc_diff']['est'], x['acc_diff']['lo'], x['acc_diff']['hi']))
print(sq(R['deepseek_pol_attempts_on_tasks_not_requiring_purchase'])[:1500]); print(sq(R['deepseek_a1_required_but_not_attempted']))
