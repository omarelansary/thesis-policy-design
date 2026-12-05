"""D6 round 3b, B1: the tool-definition share of the FreeInference bill under (a) three treatments of a NULL provider cached count and (b) six units of averaging. Re-analysis of S1 (R3-R1); descriptive sensitivity, not a test.
Run: python3 -I design/package-v5/tools/d6r3b_fi_b1_units_null.py
Units: pooled (ratio of sums over requests); request mean (mean of per-request shares); session mean (mean over session records of the session's own share; nested sessions are separate records); account equal weight (each account's pooled share); account mean of session mean; harness mean of pooled shares (point only).
Null treatments: zero = as R3-R1 (all of the prompt fresh); excl = the request is dropped; imp = cached share imputed from non-null requests of the same provider and idle-gap bin (the first request of a session is its own bin) (provider code as in the data, never named)."""
import collections
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import R, W, gap_bin, sessions, dtok, boot_ratio, fmt, GAPB

LEN = [(1, 15), (16, 60), (61, 10 ** 9)]


def lbin(L):
    for i, (a, b) in enumerate(LEN):
        if a <= L <= b:
            return i


def main():
    imp = collections.defaultdict(lambda: [0.0, 0.0])
    nnull = nreq = 0
    for s in sessions():
        prev = None
        for q in s["reqs"]:
            nreq += 1
            g = 0 if prev is None else max(0.0, (q["s"] - prev["e"]) / 1000.0) if (q["s"] and prev["e"]) else 0
            gb = gap_bin(g)
            if q["ca"] is None or q["p"] is None:
                nnull += 1
            else:
                k = (q["prov"], 4 if prev is None else gb)
                imp[k][0] += min(q["ca"], q["p"])
                imp[k][1] += q["p"]
            prev = q
    print(f"requests {nreq}; null provider cached count {nnull} ({nnull / nreq:.3f})")
    out = {}
    for var in ("zero", "excl", "imp"):
        A = collections.defaultdict(lambda: collections.defaultdict(lambda: [0.0, 0.0]))  # unit -> account -> [num, den]
        H = collections.defaultdict(lambda: [0.0, 0.0])
        gapc = [[0.0, 0] for _ in GAPB]
        tot_prompt = tot_cached = 0.0
        ceil_used = ceil_excl = 0.0  # unused definition cost, other counted used / excluded
        bill_all = 0.0
        lenacc = [collections.defaultdict(lambda: [0.0, 0.0]) for _ in LEN]
        for s in sessions():
            u, h = s["uid"], s["harness"]
            called = {t[0] for q in s["reqs"] for t in q["tc"] if t and t[0]}
            sb = sd = 0.0
            prev = None
            n = 0
            for q in s["reqs"]:
                p = q["p"]
                if p is None:
                    prev = q
                    continue
                g = 0 if prev is None else max(0.0, (q["s"] - prev["e"]) / 1000.0) if (q["s"] and prev["e"]) else 0
                gb = gap_bin(g)
                gbi = 4 if prev is None else gb
                prev = q
                ca = q["ca"]
                if ca is None:
                    if var == "excl":
                        continue
                    if var == "zero":
                        ca = 0
                    else:
                        a, b = imp[(q["prov"], gbi)]
                        ca = (a / b if b else 0.0) * p
                ca = min(ca, p)
                comp = q["c"] or 0
                bill = ca * R + (p - ca) * W + 5 * comp
                D = dtok(q)
                dc = min(ca, D)
                dcost = dc * R + (D - dc) * W
                A["pooled"][u][0] += dcost
                A["pooled"][u][1] += bill
                A["reqmean"][u][0] += dcost / bill if bill else 0.0
                A["reqmean"][u][1] += 1
                H[h][0] += dcost
                H[h][1] += bill
                sb += bill
                sd += dcost
                n += 1
                tot_prompt += p
                tot_cached += ca
                gapc[gb][0] += ca / p if p else 0.0
                gapc[gb][1] += 1
                bill_all += bill
                names = q["defs"] or []
                if names:
                    uu = [x for x in names if x != "other" and x not in called]
                    no = [x for x in names if x != "other"]
                    ceil_used += dcost * len(uu) / len(names)
                    if no:
                        ceil_excl += dcost * len(uu) / len(no)
            if sb > 0:
                A["sessmean"][u][0] += sd / sb
                A["sessmean"][u][1] += 1
                lb = lbin(len(s["reqs"]))
                if lb is not None:
                    lenacc[lb][u][0] += sd
                    lenacc[lb][u][1] += sb
        acc_eq = {u: [v[0] / v[1], 1] for u, v in A["pooled"].items() if v[1] > 0}
        acc_ss = {u: [v[0] / v[1], 1] for u, v in A["sessmean"].items() if v[1] > 0}
        print(f"\n== null treatment: {var} ==")
        print("  definitions share of the bill by unit: pooled " + fmt(boot_ratio(A["pooled"])) + "; request mean " + fmt(boot_ratio(A["reqmean"])) + "; session mean " + fmt(boot_ratio(A["sessmean"])) + "; account equal " + fmt(boot_ratio(acc_eq)) + "; account mean of session mean " + fmt(boot_ratio(acc_ss)) + f"; harness mean {100 * sum(v[0] / v[1] for v in H.values() if v[1]) / sum(1 for v in H.values() if v[1]):.1f}%")
        print("  pooled by session length (1-15, 16-60, 61+): " + "; ".join(fmt(boot_ratio(la)) for la in lenacc))
        print(f"  cached share of prompt tokens (pooled): {tot_cached / tot_prompt:.3f}; mean cached share by idle gap (0-30 s, 30-300, 300-3600, over 3600): " + ", ".join(f"{g[0] / g[1]:.3f} (n={g[1]})" for g in gapc))
        print(f"  oracle ceiling (definitions of never-called tools, equal weight per name) as share of the bill: other counted used {100 * ceil_used / bill_all:.2f}%; other excluded {100 * ceil_excl / bill_all:.2f}%")
        out[var] = None


if __name__ == "__main__":
    main()
