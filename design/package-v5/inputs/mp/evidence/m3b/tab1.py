
import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b"); sys.dont_write_bytecode = True
from analysis_lib import *
M = 3
def line(lab, rs, keys, field="h"):
    return "%-9s " % lab + " | ".join(fm(hcell(rs, f"{k}|{M}", field)[0]) for k in keys)
print("Seeds used:", SEEDS, " (mean over seeds; 60 users x 8 sessions x 30 draws each; m=3)")
print("\n== T1a h (needed seeds / seeds offered), m=3 ==")
K1 = ["own_naive", "own_gate35", "own_gate50", "own_gate70", "own_gate35c2", "own_task", "P1", "P2", "P3", "P4", "oracle"]
print("%-9s rho  | " % "scheme" + " | ".join("%-6s" % k.replace("own_", "")[:8] for k in K1))
for lab, rs in cfgrows():
    print("%-9s %.2f | " % (lab, agg(rs, lambda r: r["rho"])[0]) + " | ".join(fm(hcell(rs, f"{k}|{M}")[0]) for k in K1))
print("\n== T1b share of sessions seeded (s), m=3 ==")
K2 = ["own_naive", "own_gate35", "own_gate50", "own_gate70", "own_gate35c2", "own_gate50c2", "own_gate70c2", "own_task", "own_task_fixidf"]
print("%-9s | " % "scheme" + " | ".join("%-7s" % k.replace("own_", "")[:9] for k in K2))
for lab, rs in cfgrows(): print(line(lab, rs, K2, "seeded"))
print("\n== T1c coverage (share of need offered), m=3 ==")
K3 = ["own_naive", "own_gate35", "own_gate50", "own_gate70", "own_task", "P1", "P2", "P3", "P4", "oracle"]
print("%-9s | " % "scheme" + " | ".join("%-6s" % k.replace("own_", "")[:8] for k in K3))
for lab, rs in cfgrows(): print(line(lab, rs, K3, "cov"))
print("\n== T1d own minus placebo, h gap (m=3, mean over seeds [min,max]); count-matched placebo in second block ==")
for lab, rs in cfgrows():
    cells = []
    for own, plc in (("own_naive", "P1"), ("own_naive", "P2"), ("own_naive", "P3")):
        g = agg(rs, lambda r: (rule(r, f"{own}|{M}") or {}).get("h") - (rule(r, f"{plc}|{M}") or {}).get("h") if rule(r, f"{plc}|{M}") else None)
        cells.append("%s-%s %s" % (own[4:], plc, ("%+.3f[%+.3f,%+.3f]" % g) if g[0] is not None else "-"))
    print("%-9s " % lab + " | ".join(cells))
print("\n== T1e matched placebo h: gate/task own vs P2@own (same seed count) ==")
for lab, rs in cfgrows():
    cells = []
    for own in ("own_gate50c2", "own_gate70", "own_gate70c2", "own_task"):
        a = hcell(rs, f"{own}|{M}")[0]; b = hcell(rs, f"P2@{own}|{M}")[0]; c = hcell(rs, f"P1@{own}|{M}")[0]
        cells.append("%s %s/%s/%s" % (own[4:], fm(a), fm(b), fm(c)))
    print("%-9s " % lab + " | ".join(cells))
print("(format: own/P2@own/P1@own)")
print("\n== between-draw SD of h, own_naive and P2 (m=3), B2 b4, seed 1 ==")
for lab, rs in cfgrows():
    if lab in ("B2 b4", "null", "B2 b8"): print(lab, [(k, round(rule(rs[0], f"{k}|3")["h_draw_sd"], 3)) for k in ("own_naive", "P2", "P1")], "(SD over 30 draws; SE = SD/sqrt(30)=SD/5.5)")
