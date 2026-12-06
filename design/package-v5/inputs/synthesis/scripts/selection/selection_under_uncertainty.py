"""Does useful deployment-level selection need session-length prediction? (lead, 2026-12-06; stdlib only; no model request; INT-T-118 item 3)
Per-session tool-block bill from D-01 (calc/regime_bill.py structure; fresh-input-token equivalents; w = 1):
  expose(N, T)      = N*d*(1 + (T-1)*r)
  defer(N, D, T)    = core*(1 + (T+D-1)*r) + D*(H*r + o*Q + K*d*(1 + (T/2)*r))
with d tokens per definition, r cache-read ratio, o output ratio; H = 5000, Q = 150, K = 3 (D-01 defaults, no empirical source); core in {1500, 3000} (not measured).
Sessions: the stored AppWorld A1 sessions (group B, pass 1 and 2; MiniMax and GLM): D_i = searches in the session, T_i = max(1, requests - searches).
Decision rules for a deployment with catalogue size N, scored on TEST sessions using only information available at the decision point (TRAINING sessions of other scenarios):
  oracle         : per session, the cheaper arm in hindsight (an upper bound for ANY session-level predictor, including one that predicts D and T perfectly)
  always expose / always defer
  dist-mean      : the arm with the lower MEAN cost over the training sessions' empirical (D, T) distribution (deployment-level, historical workload distribution)
  point-N*       : the arm chosen by D-01 evaluated at the training MEAN D and MEAN T (a point rule)
  cautious       : defer only if its mean training cost is lower than expose's by more than one standard error of the difference (a conservative default = expose unless clearly cheaper)
Output: mean test cost per session as a multiple of the oracle's, averaged over 400 random scenario splits (half the scenarios train, half test).
This is not a validation: D-01's unmeasured constants and the assumed core size are free; the sessions are one benchmark and two models."""
import csv, collections, random, math
ROOT = '/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/'
M = {'mm': dict(d=156, r=0.2, o=4.0), 'glm': dict(d=152, r=0.186, o=3.14)}
H, Q, K = 5000, 150, 3
def expose(N, T, m): return N * m['d'] * (1 + (T - 1) * m['r'])
def defer(N, D, T, m, core): return core * (1 + (T + D - 1) * m['r']) + D * (H * m['r'] + m['o'] * Q + K * m['d'] * (1 + (T / 2) * m['r']))
S = collections.defaultdict(list)
for r in csv.DictReader(open(ROOT + 'd6/aw-vectors/aw-per-task-vectors.csv')):
    if r['study'] == 'main_groupb' and r['design'] == 'a1' and r['id_kind'] == 'plain' and r['model'] in M and r['passed'] != '':
        req = int(r['requests_ok']); D = int(r['searches'] or 0)
        S[r['model']].append((r['scenario'], D, max(1, req - D)))
def mean(x): x = list(x); return sum(x) / len(x)
def sd(x): x = list(x); m = mean(x); return math.sqrt(sum((a - m) ** 2 for a in x) / max(1, len(x) - 1))
rng = random.Random(3)
for mo in ('mm', 'glm'):
    ses = S[mo]; scen = sorted({s[0] for s in ses}); m = M[mo]
    print(f"\n{mo}: {len(ses)} sessions, {len(scen)} scenarios; searches per session mean {mean(s[1] for s in ses):.2f} sd {sd(s[1] for s in ses):.2f}, min {min(s[1] for s in ses)}, max {max(s[1] for s in ses)}; T mean {mean(s[2] for s in ses):.1f}")
    for core in (1500, 3000):
        print(f"  core {core}:  N | always-expose  always-defer  dist-mean  point-N*  cautious  | oracle cost/session (token-equivalents) | share of sessions where defer is cheaper (all sessions)")
        for N in (10, 20, 30, 45, 60, 90, 120, 200, 400):
            acc = collections.defaultdict(float); n = 0; orc = 0.0
            frac = mean(defer(N, s[1], s[2], m, core) < expose(N, s[2], m) for s in ses)
            for _ in range(400):
                sc = scen[:]; rng.shuffle(sc); tr = set(sc[:len(sc) // 2])
                train = [s for s in ses if s[0] in tr]; test = [s for s in ses if s[0] not in tr]
                if not train or not test: continue
                dtr = [defer(N, s[1], s[2], m, core) - expose(N, s[2], m) for s in train]
                mdiff = mean(dtr); se = sd(dtr) / math.sqrt(len(dtr))
                point = defer(N, mean(s[1] for s in train), mean(s[2] for s in train), m, core) < expose(N, mean(s[2] for s in train), m)
                rules = {'expose': False, 'defer': True, 'dist': mdiff < 0, 'point': point, 'cautious': mdiff < -se}
                cost = collections.defaultdict(float); o = 0.0
                for s in test:
                    e, d_ = expose(N, s[2], m), defer(N, s[1], s[2], m, core); o += min(e, d_)
                    for k, v in rules.items(): cost[k] += d_ if v else e
                for k in rules: acc[k] += cost[k] / o
                orc += o / len(test); n += 1
            print(f"  {N:>14} | " + "  ".join(f"{acc[k]/n:>12.3f}" for k in ('expose', 'defer', 'dist', 'point', 'cautious')) + f"  | {orc/n:>10.0f} | {frac:.2f}")
