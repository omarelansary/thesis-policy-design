"""D6 round 3b: shared helpers for the FreeInference (slim JSONL) analyses. stdlib only. Aggregates only; names, ids and text are never printed.
Bill proxy per request: cached c* = min(ca, p) at r, the rest of the prompt at w, completion x5. NULL cached count (ca is None) is a declared treatment: 'zero' (as in R3-R1: all fresh), 'excl' (the request is dropped from numerator and denominator) or 'imp' (cached share imputed from non-null requests of the same provider and idle-gap bin)."""
import glob
import json
import random

R, W = 0.1, 1.25
SLIM = "design/package-v5/inputs/pilot/local/freeinference/slim/*.jsonl"
GAPB = [(0, 30), (30, 300), (300, 3600), (3600, 10 ** 9)]


def gap_bin(g):
    for i, (a, b) in enumerate(GAPB):
        if a <= g < b:
            return i
    return 0


def sessions(skip_first_week=False):
    """yield every session record (top-level and nested) from all slim weeks"""
    for fn in sorted(glob.glob(SLIM)):
        for line in open(fn):
            yield json.loads(line)


def dtok(q):
    return (q.get("rt") or {}).get("tool_definitions") or 0


def boot_ratio(acc, B=1000, seed=1):
    """acc: dict account -> [num, den]; ratio of sums with account bootstrap"""
    ks = [k for k in acc if acc[k][1] > 0]
    if not ks:
        return float("nan"), float("nan"), float("nan"), 0
    pt = sum(acc[k][0] for k in ks) / sum(acc[k][1] for k in ks)
    rnd = random.Random(seed)
    v = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        d = sum(acc[k][1] for k in s)
        if d:
            v.append(sum(acc[k][0] for k in s) / d)
    v.sort()
    return pt, v[int(0.025 * len(v))], v[int(0.975 * len(v))], len(ks)


def fmt(t, pct=True):
    if pct:
        return f"{100 * t[0]:.1f}% ({100 * t[1]:.1f} to {100 * t[2]:.1f})"
    return f"{t[0]:.3f} ({t[1]:.3f} to {t[2]:.3f})"
