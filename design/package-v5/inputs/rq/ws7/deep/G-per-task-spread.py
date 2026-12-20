"""Per-task spread of the exposure-alone saving and the worked bill example (lead, 2026-12-20; offline, no model request).

Reads only existing held-out logs: ../../ws6/data/taskpasses.jsonl and calls.jsonl.
Run:  python3 -I G-per-task-spread.py   (writes G-per-task-spread.json next to this file)

Contrast: DeepSeek, exposure alone (arm pol_nocon; predictor request included in its bill) against the default (arm a1),
on the tasks both arms solved. The worked example is chosen by a rule stated before looking: the both-solved task whose
bill ratio is closest to the median (ties broken by task id). Bill = (prompt - cached) + 0.08 * cached + 4 * completion.
Status: the lead's analysis, not independently audited. Replaces the unsaved scratch scripts used for the 20 Dec deck.
"""
import collections
import json
import os
import statistics

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.normpath(os.path.join(HERE, '..', '..', 'ws6', 'data'))
ARMS = ('a1', 'pol_nocon')

tp = {}
for line in open(os.path.join(DATA, 'taskpasses.jsonl')):
    d = json.loads(line)
    if d['model'] == 'deepseek' and d['arm'] in ARMS:
        tp[(d['arm'], d['task'])] = d
both = sorted(t for (a, t) in tp if a == 'a1' and ('pol_nocon', t) in tp and tp[('a1', t)]['success'] and tp[('pol_nocon', t)]['success'])
ratio = {t: tp[('pol_nocon', t)]['bill'] / tp[('a1', t)]['bill'] for t in both}
v = sorted(ratio.values())
n = len(v)
bins = [0, 0.5, 0.7, 0.9, 1.0, 1.1, 1.3, 1.6, 2, 1e9]
hist = collections.Counter()
for x in v:
    for i in range(len(bins) - 1):
        if bins[i] <= x < bins[i + 1]:
            hist[i] += 1
med = statistics.median(v)
example = min(both, key=lambda t: (abs(ratio[t] - med), t))

ex = {}
for arm in ARMS:
    P = C = O = k = 0
    for line in open(os.path.join(DATA, 'calls.jsonl')):
        r = json.loads(line)
        if r['model'] == 'deepseek' and r['arm'] == arm and r['task'] == example:
            P += r['prompt']; C += r['cached']; O += r['completion']; k += 1
    ex[arm] = {'requests': k, 'prompt': P, 'cached': C, 'fresh': P - C, 'output': O,
               'bill_terms': [P - C, 0.08 * C, 4 * O], 'bill': P - C + 0.08 * C + 4 * O,
               'logged_taskpass_bill': tp[(arm, example)]['bill'], 'searches': tp[(arm, example)]['searches']}

out = {'n_both_solved': n,
       'pooled_ratio': sum(tp[('pol_nocon', t)]['bill'] for t in both) / sum(tp[('a1', t)]['bill'] for t in both),
       'quartiles': [v[n // 4], v[n // 2], v[3 * n // 4]], 'median': med,
       'share_cheaper': sum(x < 1 for x in v) / n,
       'histogram': [{'lo': bins[i], 'hi': bins[i + 1], 'tasks': hist[i]} for i in range(len(bins) - 1)],
       'example_task': example, 'example_ratio': ratio[example], 'example': ex}
json.dump(out, open(os.path.join(HERE, 'G-per-task-spread.json'), 'w'), indent=1)
print(json.dumps({k: out[k] for k in ('n_both_solved', 'pooled_ratio', 'quartiles', 'share_cheaper', 'example_task', 'example_ratio')}))
