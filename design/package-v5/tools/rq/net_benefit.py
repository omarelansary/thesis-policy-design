#!/usr/bin/env python3
"""Net benefit without choosing the price of a failure (trial on the stored WS10 test; no request). Method from health economics (net monetary benefit over a range of willingness to pay; Spieker et al. 1912.00039, section 2).
Net benefit of version x over y, per task = bill saved - L * extra failures. L = cost of one failed task, in multiples of the mean bill of y. Intervals: whole kinds of tasks resampled (4000 draws)."""
import collections, math, random, ws10_analyze as Z
GRID = [0, 1, 3, 10, 30, 100, 300]
def rows(F, x, y):
    G = collections.defaultdict(lambda: [0.0] * 8)
    for t, a in F.items():
        g = G[Z.scen(t)]; f = lambda z: (not a[z]["ok"], not a[z]["ok"] and a[z]["end"] == "completed_called"); (fx, sx), (fy, sy) = f(x), f(y)
        for i, v in enumerate((1, a[x]["bill"], a[y]["bill"], fx, fy, sx, sy)): g[i] += v
    return list(G.values())
def nb(R, L): n, bx, by, fx, fy = (sum(r[i] for r in R) for i in range(5)); return (by - bx) / by - L * (fx - fy) / n
def curve(F, x, y, draws=4000):
    R = rows(F, x, y); rng = random.Random(7); B = [rng.choices(R, k=len(R)) for _ in range(draws)]; n, bx, by, fx, fy, sx, sy = (sum(r[i] for r in R) for i in range(7)); out = {"tasks": int(n), "saved": 1 - bx / by, "failed": (int(fx), int(fy)), "silent": (int(sx), int(sy)), "break_even": ((by - bx) / by) / ((fx - fy) / n) if (by - bx) * (fx - fy) > 0 else math.inf, "worth_it": "below" if bx < by and fx > fy else "above" if bx > by and fx < fy else "always" if bx <= by else "never", "curve": []}
    for L in GRID: d = sorted(nb(b, L) for b in B); out["curve"].append((L, nb(R, L), d[int(.025 * draws)], d[int(.975 * draws)], sum(v > 0 for v in d) / draws))
    return out
if __name__ == "__main__":
    T, _ = Z.load(Z.RUNS, Z.W / "rescore.json")
    for m, nm in (("ds", "DeepSeek"), ("gl", "GLM")):
        F = {t: a for (mm, t), a in T.items() if mm == m and all(z in a and a[z]["ok"] is not None for z in ("pol_nocon", "m2_rabc"))}; o = curve(F, "m2_rabc", "pol_nocon"); mean = sum(a["pol_nocon"]["bill"] for a in F.values()) / len(F)
        print(f"{nm}, version 2 against v0, {o['tasks']} tasks: bill saved {o['saved']:.1%}; failed {o['failed']}, of them silent {o['silent']}; v0 bill per task {mean:.0f}; break-even: one failure costs {o['break_even']:.1f} times the v0 bill of a task")
        for L, v, lo, hi, p in o["curve"]: print(f"   a failure costs {L:3d} x the bill: net benefit {v:+.2f} [{lo:+.2f}, {hi:+.2f}] task bills per task; better in {p:.0%} of the draws")
