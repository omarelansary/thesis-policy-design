
import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b"); sys.dont_write_bytecode = True
from analysis_lib import *
H = 14500
print("== T2a h* grids (H=14,500, calculator constants w=1.25 o=5 q=150 P=1,550) ==")
print("D-02 credit (one search avoided per needed seed, calc/memory_seed.py form):")
print("%-7s %-4s %-4s | " % ("mode", "d", "K") + " ".join("T=%-2d r=%-4s" % (T, r) for T in (8, 10, 12) for r in (0.08, 0.1)))
for mode in ("client", "server"):
    for d in (140, 250):
        for K in (1, 3):
            print("%-7s %-4d %-4d | " % (mode, d, K) + " ".join("%-10s" % fm(hstar(T, r, mode, K, H, d)) for T in (8, 10, 12) for r in (0.08, 0.1)))
print("Measured credit (c request-bills per avoided search, minus longer carry of a needed seed; K irrelevant):")
for c in (0.88, 1.48):
    for d in (140, 250):
        print("c=%.2f d=%-4d       | " % (c, d) + " ".join("%-10s" % fm(hstar(T, r, "client", 1, H, d, c)) for T in (8, 10, 12) for r in (0.08, 0.1)))
print("A1 bill model (H=14.5k): " + ", ".join("T=%d r=%s: %.0f (request bill %.0f)" % (T, r, a1bill(T, r, H), breq(T, r, H)) for T in (8, 10, 12) for r in (0.08, 0.1)))
print("D-02 credit per needed seed at T=10 r=0.1 client K=3 d=140:", round(sav_cost(10, .1, "client", 3, H, 140)[0]), " measured c=.88:", round(sav_cost(10, .1, "client", 3, H, 140, .88)[0]), " c=1.48:", round(sav_cost(10, .1, "client", 3, H, 140, 1.48)[0]), " cost per unneeded seed:", round(sav_cost(10, .1, "client", 3, H, 140)[1]))
print("same with K=1: D-02 credit", round(sav_cost(10, .1, "client", 1, H, 140)[0]))

def net_pct(r, key, T, rr, mode, K, H_, d, c):
    x = r["rules"].get(key)
    if x is None: return None
    sav, cost = sav_cost(T, rr, mode, K, H_, d, c)
    return 100 * (x["hits_ps"] * sav - (x["offered_ps"] - x["hits_ps"]) * cost) / a1bill(T, rr, H_)
def cellagg(rs, ownkey, plckey, *cell):
    def f(r):
        a = net_pct(r, ownkey, *cell)
        if a is None: return None
        if plckey is None: return a
        b = net_pct(r, plckey, *cell)
        return None if b is None else a - b
    return agg(rs, f)
def fmt(g): return "   -   " if g[0] is None else "%+5.1f" % g[0]
def fmtr(g): return "   -   " if g[0] is None else "%+5.1f[%+.1f,%+.1f]" % g
CELLS = {
 "R0 (M3 as run: H=5000, d=250, D-02, T10 r.1 client K3; denominator 21.6k)": (10, .1, "client", 3, 5000, 250, None),
 "A1 (D-02, H=14.5k, d=140, T10 r.1 client K3; denominator %.1fk)" % (a1bill(10, .1, H) / 1000): (10, .1, "client", 3, H, 140, None),
 "A2 (D-02, H=14.5k, d=250, T10 r.1 client K3)": (10, .1, "client", 3, H, 250, None),
 "A3 (D-02, H=14.5k, d=140, T10 r.1 client K1)": (10, .1, "client", 1, H, 140, None),
 "B1 (measured c=0.88 DS, H=14.5k, d=140, T10 r.1)": (10, .1, "client", 1, H, 140, 0.88),
 "B2 (measured c=1.48 gp, H=14.5k, d=140, T10 r.1)": (10, .1, "client", 1, H, 140, 1.48),
 "B3 (measured c=0.88, d=250)": (10, .1, "client", 1, H, 250, 0.88),
 "B4 (measured c=0.88, d=140, r=.08)": (10, .08, "client", 1, H, 140, 0.88),
}
ROWS = [("own_naive", "none", None), ("own_naive", "P1", "P1|3"), ("own_naive", "P2", "P2|3"), ("own_gate70c2", "none", None), ("own_gate70c2", "P2@gate70c2", "P2@own_gate70c2|3"), ("own_task", "none", None), ("own_task", "P2@task", "P2@own_task|3"), ("oracle", "none", None)]
import itertools
for cn, cell in CELLS.items():
    print("\n== T2b net bill effect, %% of A1 bill (+ = saving), %s ==" % cn)
    print("%-8s | " % "scheme" + " | ".join("%-14s" % (o.replace("own_", "") + "-" + p) for o, p, _ in ROWS))
    for lab, rs in cfgrows():
        if lab in ("B2 b0", "B2 b1"): continue
        print("%-8s | " % lab + " | ".join("%-14s" % fmt(cellagg(rs, f"{o}|3", pk, *cell)) for o, p, pk in ROWS))
# placebos alone (net of placebo vs none) and spread
print("\n== T2c placebo alone vs none (net % of A1), cell A1 ==")
cell = (10, .1, "client", 3, H, 140, None)
for lab, rs in cfgrows():
    print("%-8s | " % lab + " | ".join("%s %s" % (k, fmt(cellagg(rs, f"{k}|3", None, *cell))) for k in ("P1", "P2", "P3", "P4") if rs[0]["rules"].get(f"{k}|3")))
print("\n== T2d spread over seeds for own_naive-P2 and own_naive-P1, cells A1 and B1 ==")
for lab, rs in cfgrows():
    if lab in ("B2 b4", "B2 b8", "A e0", "C p.5"):
        for cn in (list(CELLS)[1], list(CELLS)[4]):
            print(lab, cn[:2], "own-P1", fmtr(cellagg(rs, "own_naive|3", "P1|3", *CELLS[cn])), "own-P2", fmtr(cellagg(rs, "own_naive|3", "P2|3", *CELLS[cn])))
print("\n== T2e disjoint U=20, n=7 (B2) and same U,n with reuse; h and net(A1,B1), m=3 ==")
for kind, lab in (("disj", "task-disjoint"), ("std", "with reuse")):
    for beta in (4.0, 8.0):
        rs = get(kind, "B2", dict(beta=beta), 20, 7)
        hs = " ".join("%s %s" % (k, fm(hcell(rs, f"{k}|3")[0])) for k in ("own_naive", "own_gate50", "own_gate70", "own_gate70c2", "own_task", "P1", "P2", "P4", "P2@own_gate70c2", "P2@own_task"))
        print("%-13s b%d  draws_used %s rho %.2f | h: %s" % (lab, beta, [r["draws_used"] for r in rs], agg(rs, lambda r: r["rho"])[0], hs))
        print("    seeded: " + " ".join("%s %s" % (k, fm(hcell(rs, f"{k}|3", "seeded")[0])) for k in ("own_gate35", "own_gate50", "own_gate70", "own_gate70c2", "own_task")) + " | cov own %s P2 %s P1 %s" % tuple(fm(hcell(rs, f"{k}|3", "cov")[0]) for k in ("own_naive", "P2", "P1")))
        for cn in (list(CELLS)[1], list(CELLS)[4], list(CELLS)[5]):
            print("    %s own-P1 %s own-P2 %s own-none %s  gate70c2-P2@ %s task-P2@ %s oracle %s" % (cn[:2], fmtr(cellagg(rs, "own_naive|3", "P1|3", *CELLS[cn])), fmtr(cellagg(rs, "own_naive|3", "P2|3", *CELLS[cn])), fmt(cellagg(rs, "own_naive|3", None, *CELLS[cn])),
                  fmt(cellagg(rs, "own_gate70c2|3", "P2@own_gate70c2|3", *CELLS[cn])), fmt(cellagg(rs, "own_task|3", "P2@own_task|3", *CELLS[cn])), fmt(cellagg(rs, "oracle|3", None, *CELLS[cn]))))
