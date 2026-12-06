"""D6 round 4, R-B and mandate section 1: run-to-run noise of the same design in the lead's AppWorld vectors, as a check of the corrected ceiling statement (R7: the same design run twice differs by more than 3.7% in 12 of 14 pairs).
For every (study, model, design) with both pass 1 and pass 2: ratio of total bills (A, sum over tasks present in both passes) pass 2 / pass 1, and of total requests. Then the arm-over-A1 ratios of pass 1 (as in c1), and the same ratios using pass 2 where the arm has a pass 2 and A1 has one. Prints the share of pairs where |ln ratio| exceeds ln(1.037) for same-design pairs and for arm-against-A1 cells, and medians.
Run: python3 -I design/package-v5/tools/d6r4_aw_passnoise.py design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv"""
import collections
import csv
import math
import statistics
import sys


def bill(r):
    f = lambda k: float(r[k] or 0)
    return f("fresh_input") + f("cache_write") + 0.1 * f("cache_read") + 5 * f("output")


def main(fn):
    by = collections.defaultdict(dict)
    for r in csv.DictReader(open(fn)):
        by[(r["study"], r["model"], r["design"], r["pass"])][r["task"]] = r
    keys = sorted({(a, b, c) for a, b, c, _ in by})
    same = []
    for st, md, d in keys:
        p1, p2 = by.get((st, md, d, "1")), by.get((st, md, d, "2"))
        if not p1 or not p2:
            continue
        ts = [t for t in p1 if t in p2 and bill(p1[t]) > 0 and bill(p2[t]) > 0]
        if len(ts) < 20:
            continue
        a, b = sum(bill(p1[t]) for t in ts), sum(bill(p2[t]) for t in ts)
        ra, rb = sum(float(p1[t]["requests_ok"]) for t in ts), sum(float(p2[t]["requests_ok"]) for t in ts)
        same.append((st, md, d, len(ts), math.log(b / a), math.log(rb / ra)))
    print(f"same design, pass 2 over pass 1 (pairs {len(same)}): |ln bill ratio| > ln 1.037 in {sum(1 for x in same if abs(x[4]) > math.log(1.037))} of {len(same)}; median |ln| {statistics.median(abs(x[4]) for x in same):.3f} (bill), {statistics.median(abs(x[5]) for x in same):.3f} (requests); max |ln| bill {max(abs(x[4]) for x in same):.2f}")
    print("  by study (bill ratio pass2/pass1, requests ratio): " + "; ".join(f"{x[0]}/{x[1]}/{x[2]} {math.exp(x[4]):.2f}, {math.exp(x[5]):.2f}" for x in same))
    arm = []
    for (st, md, d) in keys:
        if d == "a1":
            continue
        for p in ("1", "2"):
            c, a1 = by.get((st, md, d, p)), by.get((st, md, "a1", p))
            if not c or not a1:
                continue
            ts = [t for t in c if t in a1 and bill(c[t]) > 0 and bill(a1[t]) > 0]
            if len(ts) < 20:
                continue
            rq = sum(float(c[t]["requests_ok"]) for t in ts) / sum(float(a1[t]["requests_ok"]) for t in ts)
            bl = sum(bill(c[t]) for t in ts) / sum(bill(a1[t]) for t in ts)
            arm.append((st, md, d, p, rq, bl))
    print(f"\narm over A1, same pass (cells x passes {len(arm)}): |ln request ratio| > ln 1.037 in {sum(1 for x in arm if abs(math.log(x[4])) > math.log(1.037))} of {len(arm)}; median |ln request ratio| {statistics.median(abs(math.log(x[4])) for x in arm):.3f}; median |ln bill ratio| {statistics.median(abs(math.log(x[5])) for x in arm):.3f}")
    p1 = [x for x in arm if x[3] == "1"]
    print(f"  pass 1 only (cells {len(p1)}): request ratio differs from 1 by more than 3.7% in {sum(1 for x in p1 if abs(math.log(x[4])) > math.log(1.037))}; median |ln request ratio| {statistics.median(abs(math.log(x[4])) for x in p1):.3f}")
    # agreement of pass 1 and pass 2 arm/A1 ratios (sign and size) where both exist
    both = collections.defaultdict(dict)
    for x in arm:
        both[(x[0], x[1], x[2])][x[3]] = x
    pairs = [(v["1"], v["2"]) for v in both.values() if "1" in v and "2" in v]
    if pairs:
        print(f"  arm cells with both passes ({len(pairs)}): same side of 1 for the bill ratio in {sum(1 for a, b in pairs if (a[5] - 1) * (b[5] - 1) > 0)}; median |ln(bill ratio pass 2 / bill ratio pass 1)| {statistics.median(abs(math.log(b[5] / a[5])) for a, b in pairs):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
