"""D6 round 3d, item 7: arithmetic for the small corrections. (a) 95% bound and 80%-power minimal detectable slope of the pooled dose-response slope, as a change in requests over a 10-fold change in D; (b) the two shares ratio (A over B) and the sensitivity differences, from numbers printed in round 3c outputs; (c) tokens per exposed tool name in the FreeInference requests (pooled and median of per-request D / names), overall and for sessions with median D in 10 to 26k and at least 26k, to put the P5 break-even (10 to 30 tools) next to the logs.
Run: python3 -I design/package-v5/tools/d6r3d_small.py"""
import math
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import sessions, dtok


def main():
    b, se = 0.088, 0.061
    k = math.log(10)
    print("== (a) pooled dose-response slope of ln(requests) on ln D (round 3c c3: +0.088, SE 0.061) as a change in requests over a 10-fold change in D ==")
    for lab, s in (("point", b), ("95% lower", b - 1.96 * se), ("95% upper", b + 1.96 * se), ("80%-power minimal detectable slope (2.8 SE)", 2.8 * se)):
        print(f"  {lab}: slope {s:+.3f}; change over 10-fold D: {100 * (math.exp(s * k) - 1):+.0f}%")
    print(f"  a 2% change over D 2k to 20k is the slope {math.log(1.02) / k:.4f}; SE needed (2.8 SE rule) {math.log(1.02) / k / 2.8:.4f} against {se}: {se / (math.log(1.02) / k / 2.8):.0f} times smaller, {(se / (math.log(1.02) / k / 2.8)) ** 2:.0f} times the information")
    print("\n== (b) A against B, and the cache-price sensitivity differences at D >= 26k (round 3c c5: 19.0, 20.9, 21.9) ==")
    print(f"  session mean over pooled share, per provider: 11.6 / 5.1 = {11.6 / 5.1:.2f}; null = 0: {12.5 / 5.4:.2f}; excluded {10.3 / 4.8:.2f}")
    print(f"  r = 0.25 against 0.1: +{20.9 - 19.0:.1f} points; r = 0.5: +{21.9 - 19.0:.1f} points")
    print("  regime-map closed form, predicted over measured definition share (round 3 s4 output, shares as printed): 0.134/0.124 = %.3f; 0.098/0.099 = %.3f; 0.051/0.047 = %.3f" % (0.134 / 0.124, 0.098 / 0.099, 0.051 / 0.047))
    print("  the same from the rounded cost ratios (definitions over bill, predicted/measured): 0.90/0.84 = %.3f; 0.71/0.72 = %.3f; 0.66/0.62 = %.3f" % (0.90 / 0.84, 0.71 / 0.72, 0.66 / 0.62))
    print("\n== (c) tokens per exposed tool name ==")
    tot_d = tot_n = 0
    per = []
    sess = []
    for s in sessions():
        ds = []
        for q in s["reqs"]:
            n = len(q["defs"] or [])
            d = dtok(q)
            if n > 0 and d > 0:
                tot_d += d
                tot_n += n
                per.append(d / n)
                ds.append((d, n))
        if ds:
            sess.append((statistics.median(x[0] for x in ds), statistics.median(x[1] for x in ds), sum(x[0] for x in ds) / sum(x[1] for x in ds)))
    print(f"  requests with names and definition tokens: {len(per)}; pooled tokens per name {tot_d / tot_n:.0f}; median per request {statistics.median(per):.0f}")
    for lab, lo, hi in (("all sessions", 0, 10 ** 9), ("session median D 10k to 26k", 10000, 26000), ("session median D 26k and over", 26000, 10 ** 9), ("D under 10k", 0, 10000)):
        v = [x for x in sess if lo <= x[0] < hi]
        if v:
            print(f"  {lab}: sessions {len(v)}; median exposed names {statistics.median(x[1] for x in v):.0f}; median tokens per name {statistics.median(x[2] for x in v):.0f}")


if __name__ == "__main__":
    main()
