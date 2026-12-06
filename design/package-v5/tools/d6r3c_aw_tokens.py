"""D6 round 3c, item 1 and 2: (a) the tokens-per-task table of round 3b (the script behind b7-aw-tokens-per-task-output.txt was not committed; this one rebuilds it, and the first block must equal that file), (b) arm over A1 ratios of requests, prompt tokens (fresh + write + cache read) and output per cell, to show which arms move which components in which direction, (c) per-cell spread of the two bill estimands: the mean of per-task log ratios (SD of ln(arm/A1)) and the ratio of totals (A): per-task SD implied by a paired bootstrap of ln(sum arm / sum A1), SD_A = SE * sqrt(n). Inputs are the lead's content-free per-task vectors. stdlib only; aggregates only.
Run: python3 -I design/package-v5/tools/d6r3c_aw_tokens.py design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv"""
import collections
import csv
import math
import random
import statistics
import sys


def bill(r):
    f = lambda k: float(r[k] or 0)
    return f("fresh_input") + f("cache_write") + 0.1 * f("cache_read") + 5 * f("output")


def main(fn):
    rows = list(csv.DictReader(open(fn)))
    by = collections.defaultdict(dict)
    for r in rows:
        by[(r["study"], r["model"], r["design"], r["pass"])][r["task"]] = r
    print("study | model | arm | tasks | mean requests | mean fresh+write input | mean cache read | mean output (incl. reasoning) | pass rate")
    for (st, md, d, p), c in sorted(by.items()):
        if p != "1":
            continue
        n = len(c)
        f = lambda k: sum(float(r[k] or 0) for r in c.values()) / n
        ps = [int(r["passed"]) for r in c.values() if r["passed"] != ""]
        print(f"{st} | {md} | {d} | {n} | {f('requests_ok'):.1f} | {f('fresh_input') + f('cache_write'):.0f} | {f('cache_read'):.0f} | {f('output'):.0f} | {(sum(ps) / len(ps)) if ps else float('nan'):.2f}".replace("nan", "n/a"))
    print("\n== arm over A1 (pass 1, matched tasks), ratio of means: requests | prompt tokens (fresh + write + cache read) | output | bill proxy (A: ratio of totals) | SD of ln(arm/A1) per task | SD per task implied by a paired bootstrap of ln(sum arm / sum A1) | tasks for a 95% half-width of 0.10 on each (raw, no design effect) ==")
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
        g = lambda D, k, tl=ts: sum(float(D[t][k] or 0) for t in tl)
        pr = lambda D, tl=ts: g(D, "fresh_input", tl) + g(D, "cache_write", tl) + g(D, "cache_read", tl)
        rq, pt, ou = g(c, "requests_ok") / g(a1, "requests_ok"), pr(c) / pr(a1), g(c, "output") / g(a1, "output")
        ba = [bill(c[t]) for t in ts]
        bb = [bill(a1[t]) for t in ts]
        A = sum(ba) / sum(bb)
        lr = [math.log(x / y) for x, y in zip(ba, bb)]
        sd_m = statistics.stdev(lr)
        rnd = random.Random(1)
        bs = []
        for _ in range(500):
            ix = [rnd.randrange(len(ts)) for _ in ts]
            bs.append(math.log(sum(ba[i] for i in ix) / sum(bb[i] for i in ix)))
        sd_a = statistics.stdev(bs) * math.sqrt(len(ts))
        n_m, n_a = (1.96 * sd_m / 0.10) ** 2, (1.96 * sd_a / 0.10) ** 2
        print(f"{st} | {md} | {d} | n={len(ts)} | req {rq:.2f} | prompt {pt:.2f} | output {ou:.2f} | bill {A:.2f} | SD(mean ln ratio) {sd_m:.2f} | SD(ratio of totals) {sd_a:.2f} | tasks {n_m:.0f} vs {n_a:.0f}")
        out.append((d, md, st, rq, pt, ou, sd_m, sd_a))
    print("\n== direction of each component by arm (count of cells where the arm/A1 ratio is below 1 | above 1) ==")
    for d in sorted({o[0] for o in out}):
        cs = [o for o in out if o[0] == d]
        print(f"  {d}: cells {len(cs)}; requests down/up {sum(1 for o in cs if o[3] < 1)}/{sum(1 for o in cs if o[3] >= 1)}; prompt down/up {sum(1 for o in cs if o[4] < 1)}/{sum(1 for o in cs if o[4] >= 1)}; output down/up {sum(1 for o in cs if o[5] < 1)}/{sum(1 for o in cs if o[5] >= 1)}; SD(mean ln ratio) {min(o[6] for o in cs):.2f} to {max(o[6] for o in cs):.2f}; SD(ratio of totals) {min(o[7] for o in cs):.2f} to {max(o[7] for o in cs):.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
