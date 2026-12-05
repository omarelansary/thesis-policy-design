"""D6 round 3c, item 5 (B4 rerun, large-catalogue regime) under the null policies zero, excl, prov, with sensitivity to the cached price r, the cache-write price w and the tokenizer (definition tokens scaled; prompt tokens fixed), and a context-pressure look (descriptive; real window sizes are not in the logs).
Parts per policy: (1) by session-median definition tokens D: sessions, accounts, pooled definitions share with account-bootstrap interval; (2) pooled share at D >= 26k with the top 1, 3, 5, 10 accounts (by bill) dropped, and the account-level median and IQR; (3) elasticity of ln(session definitions share) on ln D and ln L, harness fixed effects, with restrictions (top-level, at least 3 requests = round 3b; at least 5; nested included); (4) sensitivity of the pooled share, overall and at D >= 26k, to (r, w, D scale) under 'prov'; (5) context pressure: requests by prompt size, definitions block over prompt, compactions per 1,000 requests by D bin.
Run: python3 -I design/package-v5/tools/d6r3c_fi_regime.py"""
import collections
import math
import random
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3c_fi_common import R, W, sessions, dtok, boot_ratio, fmt, walk

DB = [(0, 2000), (2000, 5000), (5000, 10000), (10000, 15000), (15000, 20000), (20000, 26000), (26000, 30000), (30000, 40000), (40000, 10 ** 9)]
CFG = {"base r=0.1 w=1.25": (0.1, 1.25, 1.0), "r=0.25": (0.25, 1.25, 1.0), "r=0.5": (0.5, 1.25, 1.0), "w=1.0": (0.1, 1.0, 1.0), "D x0.8": (0.1, 1.25, 0.8), "D x1.25": (0.1, 1.25, 1.25), "r=0.25 w=1.0": (0.25, 1.0, 1.0)}


def build(pol):
    recs = []
    for s in sessions():
        u, h = s["uid"], s["harness"]
        qs = s["reqs"]
        Ds = [dtok(q) for q in qs if dtok(q) > 0]
        acc = {k: [0.0, 0.0] for k in CFG}
        n = 0
        for i, q, prev, gap, ca in walk(s, pol):
            if ca is None:
                continue
            p, D = q["p"], dtok(q)
            n += 1
            for k, (r, w, sc) in CFG.items():
                Dk = D * sc
                dc = min(ca, Dk)
                acc[k][0] += dc * r + (Dk - dc) * w
                acc[k][1] += ca * r + (p - ca) * w + 5 * (q["c"] or 0)
        if n == 0 or acc["base r=0.1 w=1.25"][1] <= 0:
            continue
        recs.append({"u": u, "h": h, "top": s["parent"] is None, "L": len(qs), "D": statistics.median(Ds) if Ds else 0, "acc": acc})
    return recs


def fit(rs):
    g = collections.defaultdict(list)
    for r in rs:
        g[r[1]].append(r)
    X, y = [], []
    for v in g.values():
        m = [sum(r[i] for r in v) / len(v) for i in (2, 3, 4)]
        for r in v:
            X.append((r[2] - m[0], r[3] - m[1]))
            y.append(r[4] - m[2])
    a11 = sum(x[0] * x[0] for x in X)
    a12 = sum(x[0] * x[1] for x in X)
    a22 = sum(x[1] * x[1] for x in X)
    b1 = sum(x[0] * v for x, v in zip(X, y))
    b2 = sum(x[1] * v for x, v in zip(X, y))
    det = a11 * a22 - a12 * a12
    return ((a22 * b1 - a12 * b2) / det, (a11 * b2 - a12 * b1) / det)


def elast(recs, minL, top_only, B=300):
    rows = [(r["u"], r["h"], math.log(r["D"]), math.log(r["L"]), math.log(r["acc"]["base r=0.1 w=1.25"][0] / r["acc"]["base r=0.1 w=1.25"][1])) for r in recs if (r["top"] or not top_only) and r["L"] >= minL and r["D"] > 0 and r["acc"]["base r=0.1 w=1.25"][0] > 0]
    pt = fit(rows)
    by = collections.defaultdict(list)
    for r in rows:
        by[r[0]].append(r)
    ak = list(by)
    rnd = random.Random(1)
    bs = []
    for _ in range(B):
        rs = []
        for a in (ak[rnd.randrange(len(ak))] for _ in ak):
            rs.extend(by[a])
        bs.append(fit(rs))
    out = []
    for i in (0, 1):
        v = sorted(b[i] for b in bs)
        out.append(f"{pt[i]:+.2f} ({v[int(0.025 * len(v))]:+.2f} to {v[int(0.975 * len(v))]:+.2f})")
    return out, len(rows), len(ak)


def pooled(sub, key="base r=0.1 w=1.25"):
    acc = collections.defaultdict(lambda: [0.0, 0.0])
    for r in sub:
        acc[r["u"]][0] += r["acc"][key][0]
        acc[r["u"]][1] += r["acc"][key][1]
    return acc


def main():
    for pol in ("zero", "excl", "prov"):
        recs = build(pol)
        tb = sum(r["acc"]["base r=0.1 w=1.25"][1] for r in recs)
        print(f"\n== null policy: {pol}; session records {len(recs)} ==")
        print("  (1) by session-median D: bin | sessions | accounts | share of the whole bill | pooled definitions share (account bootstrap)")
        for a, b in DB:
            sub = [r for r in recs if r["D"] > 0 and a <= r["D"] < b]
            if not sub:
                continue
            ac = pooled(sub)
            print(f"   {a}-{b if b < 10 ** 8 else 'inf'} | {len(sub)} | {len(ac)} | {sum(r['acc']['base r=0.1 w=1.25'][1] for r in sub) / tb:.3f} | {fmt(boot_ratio(ac, 500))}")
        big = [r for r in recs if r["D"] >= 26000]
        ac = pooled(big)
        print(f"  (2) D >= 26k: sessions {len(big)}, accounts {len(ac)}, share of the whole bill {sum(v[1] for v in ac.values()) / tb:.3f}; pooled definitions share {fmt(boot_ratio(ac, 1000))}")
        order = sorted(ac, key=lambda k: -ac[k][1])
        for kdrop in (1, 3, 5, 10):
            sub = {k: ac[k] for k in order[kdrop:]}
            print(f"      dropping the top {kdrop} accounts by bill: {fmt(boot_ratio(sub, 500))}")
        shares = sorted(v[0] / v[1] for v in ac.values() if v[1] > 0)
        print(f"      account-level share: median {shares[len(shares) // 2]:.3f}, IQR {shares[len(shares) // 4]:.3f} to {shares[3 * len(shares) // 4]:.3f}, range {shares[0]:.3f} to {shares[-1]:.3f}")
        print("  (3) elasticity of ln(session definitions share), harness fixed effects: on ln D | on ln L | sessions | accounts")
        for lab, minL, topo in (("top-level, L >= 3 (round 3b)", 3, True), ("top-level, L >= 5", 5, True), ("top-level, L >= 10", 10, True), ("nested included, L >= 3", 3, False)):
            (e1, e2), n, na = elast(recs, minL, topo)
            print(f"      {lab}: {e1} | {e2} | {n} | {na}")
        if pol == "prov":
            print("  (4) sensitivity of the pooled definitions share to r, w and the definition-token scale (policy prov): config | overall pooled | pooled at D >= 26k")
            for k in CFG:
                o = boot_ratio(pooled(recs, k), 300)
                b = boot_ratio(pooled(big, k), 300)
                print(f"      {k}: {fmt(o)} | {fmt(b)}")


def context_pressure():
    print("\n== (5) context pressure (descriptive; window sizes are not in the logs) ==")
    ps = []
    comp = collections.Counter()
    nreq = collections.Counter()
    ratio_bins = collections.defaultdict(list)
    sess_comp = collections.Counter()
    sess_n = collections.Counter()
    bins = [(0, 64000), (64000, 128000), (128000, 200000), (200000, 500000), (500000, 10 ** 9)]
    for s in sessions():
        qs = s["reqs"]
        Ds = [dtok(q) for q in qs if dtok(q) > 0]
        if not Ds:
            continue
        D = statistics.median(Ds)
        k = next(i for i, (a, b) in enumerate(DB) if a <= D < b) if D < 40000 else len(DB) - 1
        has = False
        for q in qs:
            if q["p"] is None:
                continue
            nreq[k] += 1
            ps.append(q["p"])
            m = q.get("mut")
            if m and m.get("cause") == "compaction":
                comp[k] += 1
                has = True
            for j, (a, b) in enumerate(bins):
                if a <= q["p"] < b:
                    ratio_bins[j].append(dtok(q) / q["p"] if q["p"] else 0)
        sess_n[k] += 1
        sess_comp[k] += 1 if has else 0
    ps.sort()
    n = len(ps)
    print(f"  requests {n}; prompt tokens: median {ps[n // 2]}, p90 {ps[int(0.9 * n)]}; share >= 128k {sum(1 for x in ps if x >= 128000) / n:.3f}, >= 200k {sum(1 for x in ps if x >= 200000) / n:.3f}, >= 500k {sum(1 for x in ps if x >= 500000) / n:.3f}")
    for j, (a, b) in enumerate(bins):
        v = sorted(ratio_bins[j])
        if v:
            print(f"  prompt {a}-{b if b < 10 ** 8 else 'inf'}: requests {len(v)}; definitions block over prompt: median {v[len(v) // 2]:.3f}, p90 {v[int(0.9 * len(v))]:.3f}")
    print("  compactions per 1,000 requests and share of sessions with a compaction, by session-median D bin (confounded with session length and prompt size):")
    for k, (a, b) in enumerate(DB):
        if nreq[k]:
            print(f"   {a}-{b if b < 10 ** 8 else 'inf'}: {1000 * comp[k] / nreq[k]:.2f} per 1,000 requests; sessions {sess_n[k]}, with a compaction {sess_comp[k] / sess_n[k]:.3f}")


if __name__ == "__main__":
    main()
    context_pressure()
