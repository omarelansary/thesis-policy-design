"""D6 round 3d, items 3 and 4: per-cell SDs of the two bill estimands with and without the D5 cells, percentiles from code, and per-arm ranges of the arm/A1 component ratios.
Cells: (study, model, arm) with pass 1, A1 pass 1 present, at least 20 matched tasks, as in d6r3c_aw_tokens.py (same bootstrap: 500 resamples, seed 1, SD_A = SE * sqrt(n)).
D5 (study 'd5', 168 tasks) is the test_normal split (lead's note); the other 20 cells are dev. Both sets are printed; D5 is never pooled with dev in the 'dev only' lines.
Percentiles: linear interpolation between order statistics (numpy default).
Run: python3 -I design/package-v5/tools/d6r3d_aw_percentiles.py design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv"""
import collections
import csv
import math
import random
import statistics
import sys


def bill(r):
    f = lambda k: float(r[k] or 0)
    return f("fresh_input") + f("cache_write") + 0.1 * f("cache_read") + 5 * f("output")


def pct(v, q):
    v = sorted(v)
    k = (len(v) - 1) * q
    lo = int(math.floor(k))
    hi = min(lo + 1, len(v) - 1)
    return v[lo] + (v[hi] - v[lo]) * (k - lo)


def cells(fn):
    by = collections.defaultdict(dict)
    for r in csv.DictReader(open(fn)):
        by[(r["study"], r["model"], r["design"], r["pass"])][r["task"]] = r
    out = []
    for (st, md, d, p), c in sorted(by.items()):
        if d == "a1" or p != "1":
            continue
        a1 = by.get((st, md, "a1", "1"))
        if not a1:
            continue
        ts = [t for t in c if t in a1 and bill(c[t]) > 0 and bill(a1[t]) > 0]
        if len(ts) < 20:
            continue
        g = lambda D, k: sum(float(D[t][k] or 0) for t in ts)
        pr = lambda D: g(D, "fresh_input") + g(D, "cache_write") + g(D, "cache_read")
        ba = [bill(c[t]) for t in ts]
        bb = [bill(a1[t]) for t in ts]
        lr = [math.log(x / y) for x, y in zip(ba, bb)]
        sd_m = statistics.stdev(lr)
        rnd = random.Random(1)
        bs = []
        for _ in range(500):
            ix = [rnd.randrange(len(ts)) for _ in ts]
            bs.append(math.log(sum(ba[i] for i in ix) / sum(bb[i] for i in ix)))
        sd_a = statistics.stdev(bs) * math.sqrt(len(ts))
        out.append({"st": st, "md": md, "d": d, "n": len(ts), "rq": g(c, "requests_ok") / g(a1, "requests_ok"), "pt": pr(c) / pr(a1), "ou": g(c, "output") / g(a1, "output"), "sd_m": sd_m, "sd_a": sd_a})
    return out


def tasks(sd, h):
    return (1.96 * sd / h) ** 2


def block(lab, cs):
    print(f"\n== {lab}: {len(cs)} cells ==")
    for name, key in (("SD of ln(arm/A1) per task (mean of per-task log ratios)", "sd_m"), ("SD per task implied for ln ratio of totals (A)", "sd_a")):
        v = [c[key] for c in cs]
        print(f"  {name}: min {min(v):.2f} / p25 {pct(v, .25):.2f} / median {pct(v, .5):.2f} / p75 {pct(v, .75):.2f} / max {max(v):.2f}")
        for h in (0.05, 0.10):
            t = [tasks(x, h) for x in v]
            print(f"    tasks for a 95% half-width {h:.2f}: median {pct(t, .5):.0f} (min {min(t):.0f}, p25 {pct(t, .25):.0f}, p75 {pct(t, .75):.0f}, max {max(t):.0f})")
    ratios = [c["sd_a"] / c["sd_m"] for c in cs]
    tr = [tasks(c["sd_a"], 0.05) / tasks(c["sd_m"], 0.05) for c in cs]
    print(f"  per-cell ratio SD_A/SD_m: median {pct(ratios, .5):.2f} (p25 {pct(ratios, .25):.2f}, p75 {pct(ratios, .75):.2f}); per-cell ratio of tasks (= its square): median {pct(tr, .5):.2f}; ratio of the two medians of tasks (half-width 0.05): {pct([tasks(c['sd_a'], .05) for c in cs], .5) / pct([tasks(c['sd_m'], .05) for c in cs], .5):.2f}")


def main(fn):
    cs = cells(fn)
    dev = [c for c in cs if c["st"] != "d5"]
    d5 = [c for c in cs if c["st"] == "d5"]
    block("all cells (as round 3c; D5 included, test_normal)", cs)
    block("dev cells only (D5 excluded)", dev)
    block("D5 cells only (test_normal, 168 tasks; descriptive, not a dev variance)", d5)
    print("\n== arm over A1 ratios of means by arm: range over cells (all | dev only), cells in brackets ==")
    for arm in sorted({c["d"] for c in cs}):
        a = [c for c in cs if c["d"] == arm]
        b = [c for c in dev if c["d"] == arm]
        f = lambda xs, k: f"{min(x[k] for x in xs):.2f} to {max(x[k] for x in xs):.2f}" if xs else "n/a"
        print(f"  {arm}: requests {f(a, 'rq')} | {f(b, 'rq')}; prompt {f(a, 'pt')} | {f(b, 'pt')}; output {f(a, 'ou')} | {f(b, 'ou')} [{len(a)} | {len(b)}]")
    print("\n== PS cells: sign pattern of the D4-GLM cell (requests down, prompt up, output up), strict and with a flat band of +-5% ==")
    ps = [c for c in cs if c["d"] == "ps"]
    for c in ps:
        sg = lambda x, band: "down" if x < 1 - band else ("up" if x > 1 + band else "flat")
        print(f"  {c['st']} {c['md']}: requests {c['rq']:.2f} ({sg(c['rq'], 0)}; band {sg(c['rq'], .05)}), prompt {c['pt']:.2f} ({sg(c['pt'], 0)}; band {sg(c['pt'], .05)}), output {c['ou']:.2f} ({sg(c['ou'], 0)}; band {sg(c['ou'], .05)})")
    strict = [c for c in ps if c["rq"] < 1 and c["pt"] > 1 and c["ou"] > 1]
    band = [c for c in ps if c["rq"] < 0.95 and c["pt"] > 1.05 and c["ou"] > 1.05]
    print(f"  full pattern: strict {len(strict)} of {len(ps)} cells ({', '.join(c['st'] for c in strict)}); with the band {len(band)} of {len(ps)} ({', '.join(c['st'] for c in band)}); dev cells only: strict {sum(1 for c in strict if c['st'] != 'd5')} of {sum(1 for c in ps if c['st'] != 'd5')}")


if __name__ == "__main__":
    main(sys.argv[1])
