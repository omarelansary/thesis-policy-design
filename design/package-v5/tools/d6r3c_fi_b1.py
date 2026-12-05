"""D6 round 3c, item 5 (B1 rerun): tool-definition share of the bill and cached shares after idle gaps, under the null policies zero, excl, prov, prov_hi (see d6r3c_fi_common). Headline order of WD-046: A = pooled (ratio of sums) first, B = session mean beside it; account-equal and request mean for reference. Intervals: account bootstrap (1,000, seed 1). Aggregates only.
Run: python3 -I design/package-v5/tools/d6r3c_fi_b1.py"""
import collections
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3c_fi_common import R, W, GAPB, gap_bin, sessions, dtok, boot_ratio, fmt, walk, bill_of, POLICIES


def main():
    for pol in POLICIES:
        P = collections.defaultdict(lambda: [0.0, 0.0])   # pooled: account -> [def cost, bill]
        S = collections.defaultdict(lambda: [0.0, 0.0])   # session mean: account -> [sum of session shares, sessions]
        RM = collections.defaultdict(lambda: [0.0, 0.0])
        gtok = [collections.defaultdict(lambda: [0.0, 0.0]) for _ in range(5)]   # bin 0-3 gap, 4 first request: account -> [cached, prompt]
        gmean = [collections.defaultdict(lambda: [0.0, 0.0]) for _ in range(5)]  # account -> [sum ratio, n]
        prov_gap = collections.defaultdict(lambda: [0.0, 0.0])  # (provider) at 300-3600 s -> [sum ratio, n]
        tot = [0, 0]
        ceil_used = ceil_excl = bill_all = 0.0
        nreq = ndrop = 0
        for s in sessions():
            u = s["uid"]
            called = {t[0] for q in s["reqs"] for t in q["tc"] if t and t[0]}
            sb = sd = 0.0
            for i, q, prev, gap, ca in walk(s, pol):
                nreq += 1
                if ca is None:
                    ndrop += 1
                    continue
                p = q["p"]
                b = bill_of(q, ca)
                D = dtok(q)
                dc = min(ca, D)
                dcost = dc * R + (D - dc) * W
                P[u][0] += dcost
                P[u][1] += b
                RM[u][0] += dcost / b if b else 0.0
                RM[u][1] += 1
                sb += b
                sd += dcost
                bill_all += b
                gb = 4 if prev is None else gap_bin(gap or 0.0)
                gtok[gb][u][0] += ca
                gtok[gb][u][1] += p
                gmean[gb][u][0] += ca / p if p else 0.0
                gmean[gb][u][1] += 1
                if gb == 2:
                    prov_gap[q["prov"]][0] += ca / p if p else 0.0
                    prov_gap[q["prov"]][1] += 1
                names = q["defs"] or []
                no = [x for x in names if x != "other"]
                if no:
                    ceil_excl += dcost * sum(1 for x in no if x not in called) / len(no)
                if names:
                    ceil_used += dcost * sum(1 for x in names if x != "other" and x not in called) / len(names)
            if sb > 0:
                S[u][0] += sd / sb
                S[u][1] += 1
        acc_eq = {u: [v[0] / v[1], 1] for u, v in P.items() if v[1] > 0}
        print(f"\n== null policy: {pol}; requests {nreq}, dropped {ndrop} ({ndrop / nreq:.3f}) ==")
        print("  definitions share of the bill: A pooled " + fmt(boot_ratio(P)) + "; B session mean " + fmt(boot_ratio(S)) + "; account equal " + fmt(boot_ratio(acc_eq)) + "; request mean " + fmt(boot_ratio(RM)))
        print(f"  oracle ceiling (never-called tools, equal weight per name): other counted used {100 * ceil_used / bill_all:.2f}%; other excluded {100 * ceil_excl / bill_all:.2f}%")
        names = ["gap 0-30 s", "30-300 s", "300-3600 s (5-60 min)", "over 3600 s", "first request"]
        for k in range(5):
            print(f"  cached share, {names[k]}: token-weighted {fmt(boot_ratio(gtok[k]), False)}; mean per request {fmt(boot_ratio(gmean[k]), False)}; requests {int(sum(v[1] for v in gmean[k].values()))}")
        tc = sum(v[0] for k in range(5) for v in gtok[k].values())
        tp = sum(v[1] for k in range(5) for v in gtok[k].values())
        print(f"  cached share of all prompt tokens {tc / tp:.4f}")
        print("  mean per-request cached share at 300-3600 s by provider: " + ", ".join(f"{k} {v[0] / v[1]:.3f} (n={int(v[1])})" for k, v in sorted(prov_gap.items()) if v[1] >= 200))


if __name__ == "__main__":
    main()
