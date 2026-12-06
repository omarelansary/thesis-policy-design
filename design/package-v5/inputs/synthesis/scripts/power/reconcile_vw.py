"""Reconcile the run-to-run variance convention for the stand-in H on DeepSeek (R3's 0.027 against the challenger's 0.061). Lead, 2026-12-06; stdlib only; no model request.
Binary success y in {0,1}. Per task t: arm A (stored A1, passes 1,2), arm X (A0's H, passes 1,2). D_p = y_X,p - y_A,p.
Model: y_arm,p,t ~ Bernoulli(q_arm,t); persistent task-by-arm effect delta_t = q_X,t - q_A,t; Vp = Var_t(delta_t); within-arm run variances wA, wX = E_t[q(1-q)].
  E[Var(D_p)] = Vp + wA + wX (independent arms and runs);  E[Cov(D_1, D_2)] = Vp.
Estimators: wA-hat = 0.5 * mean_t (y_A,1 - y_A,2)^2 (unbiased for E[q(1-q)]); same for X; Vp-hat = Cov(D_1, D_2).
Two readings of 'Vw': (a) Var(D_1) - Vp-hat (empirical, 'what is left of the single-run variance of the difference'); (b) wA-hat + wX-hat (the model's within-arm noise).
They agree in expectation. If they differ, the report says why (sampling error of 57 tasks, or a violated assumption)."""
import csv, collections, random, math
VEC = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv'
PART = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/synthesis/scripts/power/partial.csv'
def mean(x): x = list(x); return sum(x) / len(x)
def cov(x, y): x = list(x); y = list(y); mx, my = mean(x), mean(y); return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (len(x) - 1)
S = collections.defaultdict(dict)
for r in csv.DictReader(open(VEC)):
    if r['id_kind'] == 'plain' and r['passed'] != '':
        S[(r['study'], r['model'], r['design'], int(r['pass']))][r['task']] = int(r['passed'])
for r in csv.DictReader(open(PART)):
    S[(r['study'], r['model'], r['design'], int(r['pass']))][r['task']] = int(r['success'])
def comps(A, X, ts):
    wA = 0.5 * mean((A[0][t] - A[1][t]) ** 2 for t in ts); wX = 0.5 * mean((X[0][t] - X[1][t]) ** 2 for t in ts)
    D = [[X[p][t] - A[p][t] for t in ts] for p in (0, 1)]
    Vp = cov(D[0], D[1]); v1 = (cov(D[0], D[0]) + cov(D[1], D[1])) / 2
    return wA, wX, Vp, v1
cases = [('DeepSeek H (A0) vs stored A1', 'deepseek', 'ds_scads', 'a0', 'h'), ('DeepSeek PS vs A1', 'deepseek', 'ds_scads', 'deepseek', 'ps'), ('DeepSeek CA vs A1', 'deepseek', 'ds_scads', 'deepseek', 'ca')]
print('cell | n | wA wX | wA+wX | Vp-hat | Var(D_1) | Var(D_1)-Vp (reading a) | wA+wX (reading b) | a - b')
res = {}
for lab, stA, mo, stX, X in cases:
    A = [S[(stA, mo, 'a1', p)] for p in (1, 2)]; Xp = [S[(stX, mo, X, p)] for p in (1, 2)]
    ts = sorted(set(A[0]) & set(A[1]) & set(Xp[0]) & set(Xp[1]))
    wA, wX, Vp, v1 = comps(A, Xp, ts)
    print(f"{lab:30s} n={len(ts)} | {wA:.4f} {wX:.4f} | {wA+wX:.4f} | {Vp:.4f} | {v1:.4f} | {v1-Vp:.4f} | {wA+wX:.4f} | {v1-Vp-wA-wX:+.4f}")
    res[lab] = (A, Xp, ts)
# is the gap (a - b) larger than 57-task sampling error?  Bootstrap tasks (scenario clusters) for a - b.
rng = random.Random(0)
for lab, (A, Xp, ts) in res.items():
    cl = collections.defaultdict(list)
    for t in ts: cl[t.split('_')[0]].append(t)
    keys = sorted(cl); gaps = []
    for _ in range(2000):
        s = [t for k in (rng.choice(keys) for _ in keys) for t in cl[k]]
        wA, wX, Vp, v1 = comps(A, Xp, s); gaps.append(v1 - Vp - wA - wX)
    gaps.sort()
    print(f"{lab:30s} gap a-b scenario-bootstrap mean {mean(gaps):+.4f}, 2.5% {gaps[50]:+.4f}, 97.5% {gaps[1949]:+.4f}; share of resamples with gap < 0: {sum(g<0 for g in gaps)/len(gaps):.2f}")
# what the stand-in's numbers imply: persistent share and the tasks for margin 0.05 at k = 1, 2, 3 under each reading (normal approximation, power .8, one-sided .025, z = 1.96+0.8416)
z = 1.959964 + 0.841621
A, Xp, ts = res['DeepSeek H (A0) vs stored A1']; wA, wX, Vp, v1 = comps(A, Xp, ts)
for name, vw in (('reading a (empirical residual)', v1 - Vp), ('reading b (wA+wX)', wA + wX)):
    out = []
    for k in (1, 2, 3, 10 ** 9):
        # delta-hat var for N tasks with k runs per arm: Vp/N + vw/(N k); non-inferiority at margin m with true difference 0
        for m in (0.05, 0.075, 0.10):
            N = (z ** 2) * (Vp + vw / k) / (m ** 2); out.append(f"k={'inf' if k>1e6 else k} m={m}: {math.ceil(N)}")
    print(name, f"Vp={Vp:.4f} Vw={vw:.4f} |", '; '.join(out))
