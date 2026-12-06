"""Which variance estimate matches the quantity the experimental design needs? (lead, 2026-12-06; stdlib only; no model request)
The design's estimator: Dhat = mean over N sampled tasks of (Xbar_k - Abar_k), k runs per arm, tasks drawn in scenario clusters.
Var(Dhat) = (Vp_c + Vw_c/k) / N, where Vp_c is the cluster-aware persistent variance of the task contrast and Vw_c the cluster-aware within-arm run variance of the contrast (wA + wX when runs are independent).
Estimated here DIRECTLY from cluster-robust variances of the observed per-pass contrasts (two passes per arm), no cross-arm independence assumed:
  V1 = mean_p N*Var_cl(mean D_p)   (k = 1: persistent + within);   C = N*Cov_cl(mean D_1, mean D_2) (persistent only);   Vw_c = V1 - C;  Vp_c = C.
  Also V2 = N*Var_cl(mean of passes) = Vp_c + Vw_c/2 (k = 2, observed directly) as a consistency check.
Compared with the iid-task readings of reconcile_vw.py: (a) Var(D_1) - Vp-hat, (b) wA-hat + wX-hat.
Also reports: pass-mean shifts (drift) and the within-arm wA for A1 per cell. Cells: every arm with two passes against its study's A1."""
import csv, collections, math, random
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
VEC = ROOT + 'd6/aw-vectors/aw-per-task-vectors.csv'; PART = ROOT + 'synthesis/scripts/power/partial.csv'
S = collections.defaultdict(dict)
for r in csv.DictReader(open(VEC)):
    if r['id_kind'] == 'plain' and r['passed'] != '':
        S[(r['study'], r['model'], r['design'], int(r['pass']))][r['task']] = int(r['passed'])
for r in csv.DictReader(open(PART)):
    S[(r['study'], r['model'], r['design'], int(r['pass']))][r['task']] = int(r['success'])
def mean(x): x = list(x); return sum(x) / len(x)
def cl_stats(ts, d1, d2):
    """cluster-robust N*Var(mean d1), N*Var(mean d2), N*Cov, N*Var(mean (d1+d2)/2); also iid versions"""
    N = len(ts); cl = collections.defaultdict(list)
    for i, t in enumerate(ts): cl[t.split('_')[0]].append(i)
    m1, m2 = mean(d1), mean(d2)
    s1 = [sum(d1[i] - m1 for i in v) for v in cl.values()]; s2 = [sum(d2[i] - m2 for i in v) for v in cl.values()]
    G = len(cl); adj = G / (G - 1)
    v1 = adj * sum(a * a for a in s1) / N; v2 = adj * sum(a * a for a in s2) / N; c = adj * sum(a * b for a, b in zip(s1, s2)) / N
    v12 = adj * sum(((a + b) / 2) ** 2 for a, b in zip(s1, s2)) / N
    iv1 = sum((x - m1) ** 2 for x in d1) / (N - 1); iv2 = sum((x - m2) ** 2 for x in d2) / (N - 1)
    ic = sum((x - m1) * (y - m2) for x, y in zip(d1, d2)) / (N - 1)
    return (v1 + v2) / 2, c, v12, (iv1 + iv2) / 2, ic
studies = sorted({(k[0], k[1]) for k in S})
cells = []
for (st, mo) in studies:
    for dz in sorted({k[2] for k in S if k[0] == st and k[1] == mo}):
        if dz in ('a1',): continue
        if all((st, mo, dz, p) in S and (st, mo, 'a1', p) in S for p in (1, 2)): cells.append((st, mo, dz, st))
# A0 (stand-in H, DeepSeek): X from study 'a0', baseline from study 'deepseek'
if all(('a0', 'ds_scads', 'h', p) in S for p in (1, 2)): cells.append(('deepseek', 'ds_scads', 'h', 'a0'))
print('cell | n G | pass means A1 (p1,p2) / X (p1,p2) | wA | Cluster-aware: V1  C(=Vp_c)  Vw_c=V1-C  V2obs  V2pred=C+Vw_c/2 | iid: V1_iid  Vp-hat  reading a  reading b')
rows = []
for st, mo, dz, stx in cells:
    A = [S[(st, mo, 'a1', p)] for p in (1, 2)]; X = [S[(stx, mo, dz, p)] for p in (1, 2)]
    ts = sorted(set(A[0]) & set(A[1]) & set(X[0]) & set(X[1]))
    D = [[X[p][t] - A[p][t] for t in ts] for p in (0, 1)]
    v1, c, v12, iv1, ic = cl_stats(ts, D[0], D[1])
    wA = 0.5 * mean((A[0][t] - A[1][t]) ** 2 for t in ts); wX = 0.5 * mean((X[0][t] - X[1][t]) ** 2 for t in ts)
    G = len({t.split('_')[0] for t in ts})
    print(f"{st[:8]:8s} {mo[:9]:9s} {dz:3s} | {len(ts)} {G} | {mean(A[0][t] for t in ts):.2f},{mean(A[1][t] for t in ts):.2f} / {mean(X[0][t] for t in ts):.2f},{mean(X[1][t] for t in ts):.2f} | {wA:.3f} | {v1:.3f} {c:.3f} {v1-c:.3f} {v12:.3f} {c+(v1-c)/2:.3f} | {iv1:.3f} {ic:.3f} {iv1-ic:.3f} {wA+wX:.3f}")
    rows.append((st, mo, dz, len(ts), G, v1, c, v12, iv1, ic, wA, wX))
# pooled over cells (task-weighted): the stable estimate
tot = sum(r[3] for r in rows)
P = lambda i: sum(r[i] * r[3] for r in rows) / tot
pv1, pc, pv12, piv1, pic, pwA, pwX = P(5), P(6), P(7), P(8), P(9), P(10), P(11)
print(f"\nPOOLED over {len(rows)} cells ({tot} task-cells): cluster-aware V1 {pv1:.3f}, Vp_c {pc:.3f}, Vw_c {pv1-pc:.3f}, V2obs {pv12:.3f}, V2pred {pc+(pv1-pc)/2:.3f} | iid V1 {piv1:.3f} Vp {pic:.3f} reading a {piv1-pic:.3f} reading b {pwA+pwX:.3f}")
print("(cells overlap in tasks and models; pooled values are descriptive, not independent)")
# bootstrap (scenario clusters) for the A0 cell: the quantity the design needs and the tasks needed
z = 1.959964 + 0.841621
def tasks_needed(vp, vw, k, m): return math.ceil(z * z * (vp + vw / k) / (m * m))
st, mo, dz, stx = [c for c in cells if c[3] == 'a0'][0]
A = [S[(st, mo, 'a1', p)] for p in (1, 2)]; X = [S[(stx, mo, dz, p)] for p in (1, 2)]
ts = sorted(set(A[0]) & set(A[1]) & set(X[0]) & set(X[1]))
cl = collections.defaultdict(list)
for t in ts: cl[t.split('_')[0]].append(t)
keys = sorted(cl); rng = random.Random(0); out = []
for _ in range(2000):
    s = [t for k in (rng.choice(keys) for _ in keys) for t in cl[k]]
    D = [[X[p][t] - A[p][t] for t in s] for p in (0, 1)]
    v1, c, v12, iv1, ic = cl_stats(s, D[0], D[1]); out.append((c, v1 - c))
def q(vs, p): vs = sorted(vs); return vs[int(p * (len(vs) - 1))]
print("\nA0 cell, scenario bootstrap of the DESIGN quantities: Vp_c %.3f (2.5%% %.3f, 97.5%% %.3f); Vw_c %.3f (2.5%% %.3f, 97.5%% %.3f)" % (
    mean(o[0] for o in out), q([o[0] for o in out], .025), q([o[0] for o in out], .975), mean(o[1] for o in out), q([o[1] for o in out], .025), q([o[1] for o in out], .975)))
D = [[X[p][t] - A[p][t] for t in ts] for p in (0, 1)]; v1, c, v12, iv1, ic = cl_stats(ts, D[0], D[1])
for name, vp, vw in (('A0 cell cluster-aware', c, v1 - c), ('pooled cells cluster-aware', pc, pv1 - pc), ('pooled cells, Vw floor = 0.5*Vw (if arms share nothing)', pc, (pv1 - pc))):
    print(name, f"Vp_c={vp:.3f} Vw_c={vw:.3f}:", '; '.join(f"m={m} k={k}: {tasks_needed(vp, vw, k, m)}" for m in (0.05, 0.075, 0.10) for k in (1, 2, 3)))
print("fixed-task inference (the claim is about these tasks only; Vp drops out): tasks irrelevant; variance of Dhat = Vw_c/(k N). Pooled Vw_c=%.3f: se at N=57,k=1: %.3f; k=2: %.3f" % (pv1 - pc, math.sqrt((pv1 - pc) / 57), math.sqrt((pv1 - pc) / 114)))
