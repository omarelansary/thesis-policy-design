import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3")
import json, importlib.util, contextlib, io
spec = importlib.util.spec_from_file_location("ms", "/home/omar/Documents/thesis-policy-design/design/package-v5/calc/memory_seed.py")
ms = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ms)
res = json.load(open("/tmp/claude-1000/s/917952554576/scratchpad/mp/m3/feasibility.json"))
print("h* (client): T=10 r=.1 K=1/3:", [round(ms.hstar(10,.1,'client',k),2) for k in (1,3)], " T=30:", [round(ms.hstar(30,.1,'client',k),2) for k in (1,3)], " r=.05 T=10:", [round(ms.hstar(10,.05,'client',k),2) for k in (1,3)])
print("h* (server): T=10 r=.1:", [ms.hstar(10,.1,'server',k) for k in (1,3)], "r=.05 T=10", [ms.hstar(10,.05,'server',k) for k in (1,3)])
for m in (1,3,5):
  print("\n== m =", m)
  print("%-18s %5s %5s | " % ("scheme","rec","prec") + " | ".join("%-14s" % r for r in ("own_top","gated35","task","pooled_other","random_sameapps","oracle")))
  for k, v in res.items():
    row = []
    for r in ("own_top","gated35","task","pooled_other","random_sameapps","oracle"):
        x = v["rules"][f"{r}|m={m}"]; row.append("h%s c%.2f s%.2f" % ("%.2f" % x["h"] if x["h"] is not None else " - ", x["cov"], x["seeded_share"]))
    print("%-18s %.2f %.2f | " % (k, v["store_recall"], v["store_precision"]) + " | ".join(row))
