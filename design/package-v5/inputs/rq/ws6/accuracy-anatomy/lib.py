import json, os, sys, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

ROWS = load()
D = by_arm(ROWS)
FEAT = {(f['model'], f['arm'], f['task']): f for f in map(json.loads, open(os.path.join(HERE, 'features.jsonl')))}
META = json.load(open(os.path.join(HERE, 'task_meta.json')))
CUT = '2026-12-18T08:41:00Z'   # network switch (DeepSeek and gpt-oss after this time)


def feat(r):
    return FEAT[(r['model'], r['arm'], r['task'])]


def is_loop(f):
    """identical-call loop signature: >= 8 identical consecutive calls, or >= 40% of calls repeat an earlier identical call"""
    return f['env_max_consec_dup'] >= 8 or f['env_dup_frac'] >= 0.4


def n401(f):
    return f['env_err_kinds'].get('http_401', 0)


def err_frac(f):
    return f['env_err_n'] / max(1, f['env_real_n'])


def failed_kinds(r):
    """which test types failed (answer / state / other)"""
    ks = set()
    for t in r['tests_failed'] or []:
        q = t['requirement']
        ks.add('answer' if q.startswith('assert answers match') else 'state' if q.startswith('assert model changes match') else 'other')
    return ks


def partial_all(r):
    if r['tests_passed'] is None:
        return None
    n = len(r['tests_passed']) + len(r['tests_failed'])
    return len(r['tests_passed']) / n if n else None


def partial_sub(r):
    """fraction of 'substantive' tests passed: tests that a no-op agent would fail (label no_op_fail)"""
    if r['tests_passed'] is None:
        return None
    ps = sum(1 for t in r['tests_passed'] if t['label'] == 'no_op_fail')
    fs = sum(1 for t in r['tests_failed'] if t['label'] == 'no_op_fail')
    return ps / (ps + fs) if ps + fs else None


def code(r):
    f = feat(r)
    if r['success']:
        return 'success'
    if r['klass'] == 'policy_stop':
        return 'policy_stop:' + r['policy_stop']['reason'].split(':')[0]
    if r['refused_400'] or r['exception']:
        return 'context_refusal_or_exception'
    if r['terminated'] == 'step_cap':
        if is_loop(f):
            return 'cap:identical_call_loop'
        if err_frac(f) >= 0.3:
            return 'cap:error_heavy'
        return 'cap:other'
    if r['terminated'] == 'ended_without_complete':
        return 'ended_without_complete'
    if r['tests_passed'] is None:
        return 'completed_unscored'
    ks = failed_kinds(r)
    return 'wrong:' + ('answer' if 'answer' in ks else 'state' if 'state' in ks else 'other_assert')


def after_cut(r):
    ts = feat(r) and r.get('first_ts')
    return bool(ts and ts > CUT and r['model'] in ('deepseek', 'gptoss'))


MODELS = ['deepseek', 'gptoss', 'glm']
ARMS = {'deepseek': ['a1', 'pol_nocon', 'pol', 'pol_noexp'], 'gptoss': ['a1', 'pol', 'pol_forcectl'], 'glm': ['a1', 'pol', 'pol_forcectl']}


def req_bill(c, r=0.08, w=4.0):
    return (c['prompt'] - c['cached']) + r * c['cached'] + w * c['completion']
