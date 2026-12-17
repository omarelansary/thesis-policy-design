import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3")
import json, importlib.util, contextlib, io
spec = importlib.util.spec_from_file_location("ms", "/home/omar/Documents/thesis-policy-design/design/package-v5/calc/memory_seed.py")
ms = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ms)
res = json.load(open(sys.argv[1] if len(sys.argv) > 1 else "feasibility.json"))
def sc(t, r, mode, k, d=250):
    s = ((ms.H + ms.P) * r if mode == "client" else 0) + ms.O * ms.Q
    return s + (k - 1) * d * (ms.W + (t / 2) * r) - d * r * ((t - 1) - t / 2), d * (ms.W + (t - 1) * r)
def hs(t, r, mode, k, d=250):
    a, c = sc(t, r, mode, k, d); return None if a <= 0 else c / (a + c)
print("h* table d=250 / d=150")
for mode in ("client", "server"):
    for k in (1, 3):
        for t in (10, 30):
            print(mode, "K", k, "T", t, [("%.2f/%.2f" % (hs(t, r, mode, k), hs(t, r, mode, k, 150))) if hs(t, r, mode, k) else "never" for r in (0.1, 0.08, 0.05)])
def net(x, t, r, mode, k, d=250):
    a, c = sc(t, r, mode, k, d); return x["hits_per_session"] * a - (x["offered_per_session"] - x["hits_per_session"]) * c
def b1(t, r): return (ms.H + ms.P) * (ms.W + (t - 1) * r) + t * ms.O * ms.Q
print("\nnet per returning session (fresh-token equiv; % of lower-bound A1 bill), client K=3 T=10 r=0.1 / server K=1 T=30 r=.05; rules at m=3")
for k, v in res.items():
    row = []
    for rule in ("own_top", "gated35", "task", "pooled_other", "pooled_samefam", "oracle"):
        x = v["rules"].get(f"{rule}|m=3")
        if not x: row.append("%-14s" % "-"); continue
        n1 = net(x, 10, .1, "client", 3); n2 = net(x, 30, .05, "server", 1)
        row.append("%+6.0f(%+.1f%%)|%+6.0f" % (n1, 100 * n1 / b1(10, .1), n2))
    print("%-16s " % k + "  ".join(row))
print("rules order: own_top gated35 task pooled_other pooled_samefam oracle")
print("\nfull-cover share (need subset of seeds) and any-hit share, m=3 / m=5:")
for k, v in res.items():
    print("%-16s" % k, " ".join("%s:full%.2f/any%.2f" % (r[:6], v["rules"][f"{r}|m=3"]["full"], v["rules"][f"{r}|m=3"]["any"]) for r in ("own_top", "task", "pooled_other")),
          "| m5", " ".join("%s:full%.2f/any%.2f" % (r[:6], v["rules"][f"{r}|m=5"]["full"], v["rules"][f"{r}|m=5"]["any"]) for r in ("own_top", "task")))
print("\nsame-family placebo h (m=3) vs own_top h:")
for k, v in res.items():
    if "pooled_samefam|m=3" in v["rules"]:
        a = v["rules"]["pooled_samefam|m=3"]; b = v["rules"]["own_top|m=3"]; print(k, "samefam h %.2f cov %.2f | own h %.2f cov %.2f | pooled_other cov %.2f" % (a["h"], a["cov"], b["h"], b["cov"], v["rules"]["pooled_other|m=3"]["cov"]))
