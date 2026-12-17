
"""M3b analysis: h* grids, net bill effects under two credits, MDE, recurrence. Reads results_all.json written by sim_b.py. Pure python."""
import sys; sys.dont_write_bytecode = True
import json, math, statistics, importlib.util, contextlib, io
from statistics import NormalDist
D0 = "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/"
spec = importlib.util.spec_from_file_location("ms", "/home/omar/Documents/thesis-policy-design/design/package-v5/calc/memory_seed.py")
ms = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ms)
W, O, Q, P = ms.W, ms.O, ms.Q, ms.P
def a1bill(T, r, H): return (H + P) * (W + (T - 1) * r) + T * O * Q          # calculator-model A1 session bill: prompt written once (w), read at r on T-1 requests, T outputs
def breq(T, r, H): return a1bill(T, r, H) / T                                 # one "request bill" (model units)
def sav_cost(T, r, mode, K, H, d, c=None):
    """c None: D-02 credit exactly as calc/memory_seed.py (one search avoided per needed seed, revision 4 form, H and d parameterised).
       c number: measured credit = c request-bills per avoided search (STAGE-C-CLOSURE l.19), minus the longer carry of a needed seed."""
    if c is None:
        s = ((H + P) * r if mode == "client" else 0) + O * Q
        sav = s + (K - 1) * d * (W + (T / 2) * r) - d * r * ((T - 1) - T / 2)
    else:
        sav = c * breq(T, r, H) - d * r * ((T - 1) - T / 2)
    return sav, d * (W + (T - 1) * r)
def hstar(T, r, mode, K, H, d, c=None):
    sav, cost = sav_cost(T, r, mode, K, H, d, c); return None if sav <= 0 else cost / (sav + cost)
# check against the stored calculator at its own defaults (H=5000, d=250)
for (T, r, mode, K) in [(10, .1, "client", 3), (30, .05, "server", 1), (3, .1, "client", 1), (10, .08, "client", 1)]:
    a = hstar(T, r, mode, K, 5000, 250); b = ms.hstar(T, r, mode, K); assert (a is None and b is None) or abs(a - b) < 1e-12, (T, r, mode, K, a, b)
RES = json.load(open(D0 + "results_all.json"))
SEEDS = sorted({x["key"][1] for x in RES})
def get(kind, scheme, params, U, n):
    return [x["res"] for x in RES if x["key"][0] == kind and x["key"][2] == scheme and json.loads(x["key"][3]) == params and x["key"][4] == U and x["key"][5] == n]
def agg(rs, f):
    v = [f(r) for r in rs]; v = [x for x in v if x is not None]
    return (statistics.mean(v), min(v), max(v)) if v else (None, None, None)
def rule(r, key): return r["rules"].get(key)
CFG = [("null", {}, "null"), ("B2", dict(beta=0.0), "B2 b0"), ("B2", dict(beta=1.0), "B2 b1"), ("B2", dict(beta=2.0), "B2 b2"), ("B2", dict(beta=4.0), "B2 b4"), ("B2", dict(beta=8.0), "B2 b8"),
       ("A", dict(eps=0.0), "A e0"), ("A", dict(eps=0.25), "A e.25"), ("A", dict(eps=0.5), "A e.5"), ("C", dict(p=0.25), "C p.25"), ("C", dict(p=0.5), "C p.5"), ("C", dict(p=0.75), "C p.75")]
def cfgrows(kind="std", U=60, n=8):
    for sc, p, lab in CFG: yield lab, get(kind, sc, p, U, n)
def fm(x, f="%.2f"): return "  - " if x is None else f % x
def hcell(rs, key, field="h"): return agg(rs, lambda r: (rule(r, key) or {}).get(field))
