"""D6 round 3c, item 4 optional (what would reach useful precision): where the within-(account x harness) variation of ln D sits. For groups of at least 2 top-level sessions (>= 3 requests): sxx (the information about the slope) by the group's within SD of ln D; slope of ln(requests) on ln D by within-SD bin; how many groups have a within-group range of D of 2x or more. Aggregates only.
Run: python3 -I design/package-v5/tools/d6r3c_fi_b3_info.py"""
import collections
import math
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import sessions, dtok


def main():
    grp = collections.defaultdict(list)
    for s in sessions():
        qs = s["reqs"]
        if s["parent"] is None and len(qs) >= 3:
            Ds = [dtok(q) for q in qs if dtok(q) > 0]
            if Ds:
                grp[(s["uid"], s["harness"])].append((math.log(statistics.median(Ds)), math.log(len(qs))))
    grp = {k: v for k, v in grp.items() if len(v) >= 2}
    bins = [(0, 0.05), (0.05, 0.15), (0.15, 0.35), (0.35, 10)]
    tot = sum(sum((x - statistics.mean(a for a, _ in v)) ** 2 for x, _ in v) for v in grp.values())
    print(f"groups with >= 2 sessions: {len(grp)}; sessions {sum(len(v) for v in grp.values())}; accounts {len({k[0] for k in grp})}")
    print("within-group SD of ln D bin | groups | accounts | sessions | share of the information (sxx) | slope of ln(requests) on ln D (no interval; descriptive)")
    for a, b in bins:
        sel = [(k, v) for k, v in grp.items() if a <= statistics.pstdev([x for x, _ in v]) < b]
        sxx = sxy = 0.0
        for k, v in sel:
            mx, my = statistics.mean(x for x, _ in v), statistics.mean(y for _, y in v)
            sxx += sum((x - mx) ** 2 for x, _ in v)
            sxy += sum((x - mx) * (y - my) for x, y in v)
        print(f"  {a}-{b}: {len(sel)} | {len({k[0] for k, _ in sel})} | {sum(len(v) for _, v in sel)} | {sxx / tot:.3f} | {sxy / sxx if sxx else float('nan'):+.3f}")
    two = sum(1 for v in grp.values() if max(x for x, _ in v) - min(x for x, _ in v) >= math.log(2))
    print(f"groups whose largest and smallest session D differ by 2x or more: {two} ({two / len(grp):.2f})")


if __name__ == "__main__":
    main()
