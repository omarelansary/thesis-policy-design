"""helpers shared by s6 (ICC and scenario effects); no side effects on import"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *


def icc1(groups):
    groups = [g for g in groups if len(g) >= 1]
    k = len(groups); N = sum(len(g) for g in groups)
    gm = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - gm) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb = ssb / (k - 1); msw = ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    vb = max((msb - msw) / n0, 0.0)
    return (vb / (vb + msw) if vb + msw > 0 else float("nan")), vb, msw


def scen_effects_all():
    EF = {}
    for m in MODELS:
        by = collections.defaultdict(list)
        for t, a, b in pr(m + ":pol/a1"): by[a["scen"]].append((a, b))
        EF[m] = {s: math.log(sum(a["bill"] for a, b in v) / sum(b["bill"] for a, b in v)) for s, v in by.items()}
    return EF
