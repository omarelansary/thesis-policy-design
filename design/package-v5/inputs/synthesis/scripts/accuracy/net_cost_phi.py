"""Net cost per task with a failure charge, on stored AppWorld cells (lead, 2026-12-06; stdlib only; no model request).
Estimand (derived in ACCURACY-STANDARD-JUSTIFICATION-2026-12-06.md): net cost of a task = bill + phi * b_ref * failure, with b_ref = the baseline's mean bill per task and
phi = what a failure costs the user in units of one baseline attempt. Policy X is preferred to baseline A at phi iff E[net_X] <= E[net_A], i.e. accuracy loss d <= (1 - A_ratio)/phi (A_ratio = pooled bill ratio).
Per cell (arm X against the study's A1, same tasks, mean over passes): A_ratio, accuracy difference, break-even phi* = (1 - A_ratio)/(-d) when both the bill falls and accuracy falls, and
the paired net-cost difference (X - A1) / b_ref at phi = 0, 1.2, 3, 10, 30 with a scenario-bootstrap interval. Reference prices as decompose.py."""
import csv, collections, random
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
PRICE = {'mm': (0.24, 0.048, 0.96), 'glm': (0.70, 0.13, 2.20), 'glm_scads': (0.70, 0.13, 2.20), 'ds_scads': (0.2, 0.02, 0.6)}
R = collections.defaultdict(dict)
for r in csv.DictReader(open(ROOT + 'd6/aw-vectors/aw-per-task-vectors.csv')):
    if r['id_kind'] != 'plain' or r['passed'] == '' or r['model'] not in PRICE: continue
    p = PRICE[r['model']]
    b = ((int(r['fresh_input'] or 0) + int(r['cache_write'] or 0)) * p[0] + int(r['cache_read'] or 0) * p[1] + int(r['output'] or 0) * p[2]) / 1e6
    R[(r['study'], r['model'], r['design'])].setdefault(r['task'], []).append((b, 1 - int(r['passed'])))
def avg(v): return (sum(x[0] for x in v) / len(v), sum(x[1] for x in v) / len(v))
def mean(x): x = list(x); return sum(x) / len(x)
rng = random.Random(2)
PHIS = (0, 1.2, 3, 10, 30)
print('cell | n | A_ratio | acc diff | phi* | net-cost difference (X - A1)/b_ref at phi = ' + ', '.join(map(str, PHIS)) + ' [scenario bootstrap 95%]')
for (st, mo, dz), tasks in sorted(R.items()):
    if dz in ('a1', 'k0') or (st, mo, 'a1') not in R: continue
    A = R[(st, mo, 'a1')]; ts = sorted(set(tasks) & set(A))
    if len(ts) < 30: continue
    cl = collections.defaultdict(list)
    for t in ts: cl[t.split('_')[0]].append(t)
    keys = sorted(cl)
    def stat(sel, phi):
        bx = [avg(tasks[t])[0] for t in sel]; fx = [avg(tasks[t])[1] for t in sel]; ba = [avg(A[t])[0] for t in sel]; fa = [avg(A[t])[1] for t in sel]
        bref = mean(ba)
        return (mean(bx) - mean(ba) + phi * bref * (mean(fx) - mean(fa))) / bref
    bx = [avg(tasks[t])[0] for t in ts]; ba = [avg(A[t])[0] for t in ts]; fx = [avg(tasks[t])[1] for t in ts]; fa = [avg(A[t])[1] for t in ts]
    Ar = sum(bx) / sum(ba); d = -(mean(fx) - mean(fa))
    phistar = (1 - Ar) / (-d) if (Ar < 1 and d < 0) else None
    cells = []
    for phi in PHIS:
        pt = stat(ts, phi); bs = []
        for _ in range(1000):
            sel = [t for k in (rng.choice(keys) for _ in keys) for t in cl[k]]; bs.append(stat(sel, phi))
        bs.sort(); cells.append(f"{pt:+.2f} [{bs[25]:+.2f},{bs[974]:+.2f}]")
    print(f"{st[:8]:8s} {mo[:9]:9s} {dz:5s} | {len(ts)} | {Ar:.2f} | {d:+.3f} | {('%.1f' % phistar) if phistar else '-':>5s} | " + '  '.join(cells))
