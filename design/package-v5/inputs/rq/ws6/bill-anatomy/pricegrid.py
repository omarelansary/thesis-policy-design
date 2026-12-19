"""WS6 bill anatomy part 4: price space. Ratio and scenario-clustered 95% interval over a fine (r, w) grid, break-evens, named price vectors.
Run: python3 -I pricegrid.py   (writes price-grid.json)"""
import math, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *

tp, calls, feat = load()
CONTR = [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1"), ("deepseek", "pol_nocon", "a1"), ("deepseek", "pol", "pol_nocon")]
R_GRID = [round(10 ** (-2 + 2 * i / 40), 5) for i in range(41)]       # 0.01 .. 1.0 log spaced
W_GRID = [1 + 0.5 * i for i in range(15)]                               # 1 .. 8
R_FINE = [10 ** (-2 + 2 * i / 200) for i in range(201)]
W_FINE = [1 + 7 * i / 70 for i in range(71)]

# price vectors found in the repository (input, cached, output per M tokens); scale-free: only r = c/i and w = o/i matter
VECTORS = [
    ("ScaDS meta (run-meta.json, all 1,627 held-out runs)", 0.2, 0.02, 0.6),
    ("DeepSeek V4.1-Flash CoreWeave (11-price-ranges RC-7)", 0.20, 0.03, 0.65),
    ("DeepSeek-style r = 0.02, w = 4 (D5 price 0.18/0.0036/0.72)", 0.18, 0.0036, 0.72),
    ("GLM-5.3 OpenRouter (PriceTable, D2/main study)", 0.70, 0.13, 2.2),
    ("GLM-5.3 Z.ai (RC-3)", 1.40, 0.26, 4.40),
    ("MiniMax-M3 OpenRouter (PriceTable)", 0.24, 0.048, 0.96),
    ("MiniMax-M3 CoreWeave (RC-4)", 0.23, 0.05, 0.96),
    ("gpt-oss-120b Groq (RC-2)", 0.15, 0.075, 0.60),
    ("Qwen3.8-27B Alibaba (RC-5)", 0.50, 0.10, 3.0),
    ("gpt-5-mini (P2 run-meta)", 0.25, 0.025, 2.0),
    ("gpt-5.4-mini (P2 run-meta)", 0.75, 0.075, 4.5),
    ("frozen reference (r = 0.08, w = 4)", 1.0, 0.08, 4.0),
]


def code(e, lo, hi):
    return "C" if hi < 1 else ("D" if lo > 1 else ("c" if e < 1 else "d"))


def crossings(vals, xs):
    out = []
    for i in range(len(xs) - 1):
        a, b = vals[i] - 1, vals[i + 1] - 1
        if a == 0: out.append(xs[i])
        elif a * b < 0:
            t = a / (a - b); out.append(xs[i] + t * (xs[i + 1] - xs[i]))
    return out


res = {}
for (m, A, B) in CONTR:
    c = Contrast(tp, feat, m, A, B)
    TA, TB = c.tot(); pa, pb = c.point()
    cols = lambda T: ([t[FI["fresh"]] for t in T], [t[FI["cached"]] for t in T], [t[FI["comp"]] for t in T])
    fa, ca, oa = cols(TA); fb, cb, ob = cols(TB)
    nb = len(TA)

    def at(r, w):
        e = (pa[FI["fresh"]] + r * pa[FI["cached"]] + w * pa[FI["comp"]]) / (pb[FI["fresh"]] + r * pb[FI["cached"]] + w * pb[FI["comp"]])
        vs = sorted((fa[i] + r * ca[i] + w * oa[i]) / (fb[i] + r * cb[i] + w * ob[i]) for i in range(nb))
        return e, vs[int(.025 * nb)], vs[int(.975 * nb) - 1]

    grid = {}
    for w in W_GRID:
        grid[str(w)] = [(r,) + tuple(round(x, 4) for x in at(r, w)) for r in R_GRID]
    key = f"{m}:{A}/{B}"
    out = {"n": len(c.tasks), "grid_r": R_GRID, "grid_w": W_GRID, "grid": grid}
    # map as strings
    out["code_map"] = {str(w): "".join(code(*g[1:]) for g in grid[str(w)]) for w in W_GRID}
    # break-evens along r for fixed w
    be = {}
    for w in (1, 2, 3, 4, 6, 8):
        pts = [at(r, w) for r in R_FINE]
        be[str(w)] = {"point_ratio_crosses_1_at_r": crossings([p[0] for p in pts], R_FINE), "upper_crosses_1_at_r": crossings([p[2] for p in pts], R_FINE),
                      "lower_crosses_1_at_r": crossings([p[1] for p in pts], R_FINE), "ratio_at_r0.01": pts[0][0], "ratio_at_r1": pts[-1][0],
                      "code_at_r_0.01_0.08_0.5_1": [code(*at(r, w)) for r in (0.01, 0.08, 0.5, 1.0)]}
    out["break_even_r_by_w"] = be
    bw = {}
    for r in (0.02, 0.05, 0.08, 0.1, 0.2, 0.5, 1.0):
        pts = [at(r, w) for w in W_FINE]
        bw[str(r)] = {"point_ratio_crosses_1_at_w": crossings([p[0] for p in pts], W_FINE), "upper_crosses_1_at_w": crossings([p[2] for p in pts], W_FINE),
                      "ratio_w1": pts[0][0], "ratio_w8": pts[-1][0]}
    out["break_even_w_by_r"] = bw
    # what fraction of the grid is resolved cheaper
    allc = "".join(out["code_map"].values())
    out["grid_share"] = {k: allc.count(k) / len(allc) for k in "CcdD"}
    # named vectors
    nv = []
    for nm, i_, c_, o_ in VECTORS:
        r, w = c_ / i_, o_ / i_
        e, lo, hi = at(r, w)
        nv.append({"vector": nm, "input": i_, "cached": c_, "output": o_, "r": round(r, 4), "w": round(w, 3), "ratio": e, "lo": lo, "hi": hi, "code": code(e, lo, hi)})
    out["named_vectors"] = nv
    res[key] = out
    print(key, out["grid_share"], flush=True)
dump("price-grid.json", res)
