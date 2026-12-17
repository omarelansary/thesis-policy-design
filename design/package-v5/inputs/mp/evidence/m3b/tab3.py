
import sys, math; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b"); sys.dont_write_bytecode = True
from analysis_lib import *
N_ = NormalDist(); z = N_.inv_cdf
VS = {"L": 0.15, "M": 0.40, "H": 0.80}   # M4 power.py lines 'VS'
def mde(V, U, S, rho=0.25, alpha=0.05, power=0.8):
    deff = 1 + (S - 1) * rho; N = U * S; d = (z(1 - alpha / 2) + z(power)) * math.sqrt(V * deff / N); return 100 * (1 - math.exp(-d)), N, deff
def mde_eq(V, U, S, rho=0.25):          # smallest equivalence margin delta that TOST (alpha .05 each side, power .8, true effect 0) can establish
    deff = 1 + (S - 1) * rho; N = U * S; d = (z(.95) + z(.9)) * math.sqrt(V * deff / N); return 100 * (1 - math.exp(-d))
def power_of(V, U, S, eff_pct, rho=0.25, alpha=0.05):
    deff = 1 + (S - 1) * rho; N = U * S; se = math.sqrt(V * deff / N); d = -math.log(1 - eff_pct / 100); return N_.cdf(d / se - z(1 - alpha / 2))
print("== T3a MDE (80% power, two-sided .05, bill effect as % of bill, log scale), DEFF = 1+(S-1)*0.25; N = U*S measured sessions per arm ==")
print("%-34s %-6s %-4s %-5s %-9s | %s | equivalence-margin  (L/M/H)" % ("design", "U x n", "S", "N", "DEFF", "MDE detect L / M / H"))
D = [("U=20 n=7 (task-disjoint, 140 tasks)", 20, 7), ("U=21 n=7 (task-disjoint max, 147)", 21, 7), ("U=30 n=7 (210 tasks: reuse only)", 30, 7), ("U=40 n=7 (280 tasks: reuse only)", 40, 7),
     ("U=30 n=4 (120 tasks, disjoint)", 30, 4), ("U=36 n=4 (144 tasks, disjoint)", 36, 4), ("U=40 n=3 (120 tasks, disjoint)", 40, 3), ("U=49 n=3 (147 tasks, disjoint)", 49, 3)]
for nm, U, n in D:
    S = n - 1; ms_ = [mde(V, U, S) for V in VS.values()]
    print("%-34s %dx%-3d %-4d %-5d %-9.2f | %5.1f / %5.1f / %5.1f | %5.1f / %5.1f / %5.1f  feasible task-disjoint (U*n<=147): %s" % (nm, U, n, S, ms_[0][1], ms_[0][2], *[x[0] for x in ms_], *[mde_eq(V, U, S) for V in VS.values()], "yes" if U * n <= 147 else "NO"))
print("\n== T3b power to detect a bill effect of e% (own-minus-placebo scale) at U=20 n=7, S=6, DEFF 2.25 ==")
for e in (1, 2, 3, 5, 8, 12):
    print("e=%2d%%: power L %.2f  M %.2f  H %.2f | U=30 (reuse) L %.2f M %.2f H %.2f" % (e, *[power_of(V, 20, 6, e) for V in VS.values()], *[power_of(V, 30, 6, e) for V in VS.values()]))
print("\n== T3c own-minus-placebo effects (cell A1 = D-02 credit; B1 = measured c=0.88; B2 = measured c=1.48), seed means, vs MDE at U=20 n=7 ==")
H = 14500
def net_pct(r, key, T, rr, mode, K, H_, d, c):
    x = r["rules"].get(key)
    if x is None: return None
    sav, cost = sav_cost(T, rr, mode, K, H_, d, c); return 100 * (x["hits_ps"] * sav - (x["offered_ps"] - x["hits_ps"]) * cost) / a1bill(T, rr, H_)
cells = {"A1": (10, .1, "client", 3, H, 140, None), "B1": (10, .1, "client", 1, H, 140, 0.88), "B2": (10, .1, "client", 1, H, 140, 1.48)}
mm = [mde(V, 20, 6)[0] for V in VS.values()]
print("MDE at U=20 n=7: L %.1f%%  M %.1f%%  H %.1f%%" % tuple(mm))
rows = []
for kind, U, n, nm in (("std", 60, 8, "60x8 reuse"),):
    for lab, rs in cfgrows(kind, U, n):
        if lab in ("B2 b0", "B2 b1"): continue
        out = []
        for cn, cell in cells.items():
            for own, plc in (("own_naive", "P2|3"), ("own_gate70c2", "P2@own_gate70c2|3"), ("own_task", "P2@own_task|3")):
                v = [net_pct(r, own + "|3", *cell) - net_pct(r, plc, *cell) for r in rs]; out.append(statistics.mean(v))
        rows.append((lab, out))
print("%-8s | " % "scheme" + " | ".join("%s %s" % (cn, o[4:12]) for cn in cells for o in ("own_naive", "own_gate70c2", "own_task")))
for lab, o in rows: print("%-8s | " % lab + " | ".join("%+5.1f" % x for x in o))
best = max(abs(x) for _, o in rows for x in o)
print("largest |own-minus-P2| over all rows/cells: %.1f%% ; share of cells with own-minus-P2 above L-MDE %.1f%%: %.2f ; above M-MDE %.1f%%: %.2f" % (best, mm[0], sum(1 for _, o in rows for x in o if x > mm[0]) / sum(len(o) for _, o in rows), mm[1], sum(1 for _, o in rows for x in o if x > mm[1]) / sum(len(o) for _, o in rows)))
print("\n== T4 realised recurrence rho (share of a session's needed non-core tools present in the user's own earlier store); mean [min,max] over 4 seeds ==")
print("%-8s %-9s %-22s %-22s %s" % ("scheme", "design", "rho", "need fully in store", "rho by history length k=1..7"))
for lab, rs in cfgrows():
    g = agg(rs, lambda r: r["rho"]); f = agg(rs, lambda r: r["need_full_in_store"])
    print("%-8s %-9s %.2f [%.2f,%.2f]        %.2f [%.2f,%.2f]        %s" % (lab, "60x8", *g, *f, " ".join("%.2f" % statistics.mean(r["rho_by_k"][str(k)] for r in rs) for k in range(1, 8))))
for kind, nm in (("disj", "disjoint"), ("std", "reuse")):
    for b in (4.0, 8.0):
        rs = get(kind, "B2", dict(beta=b), 20, 7); g = agg(rs, lambda r: r["rho"]); f = agg(rs, lambda r: r["need_full_in_store"])
        print("%-8s %-9s %.2f [%.2f,%.2f]        %.2f [%.2f,%.2f]        %s" % ("B2 b%d" % b, "20x7 " + nm[:5], *g, *f, " ".join("%.2f" % statistics.mean(r["rho_by_k"][str(k)] for r in rs) for k in range(1, 7))))
