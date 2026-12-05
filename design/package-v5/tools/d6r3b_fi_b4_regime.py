"""D6 round 3b, B4: large-catalogue structure (my own code, for comparison with the independent researcher), marginal-versus-average request cost (rho) and latency around tool-definition changes, FreeInference. Descriptive.
Null cached counts: both treatments (zero, excl) are run for the D-bin table. Units named in every line.
1. By session-median definition tokens D (bins): sessions, accounts, pooled share of the bill (ratio of sums over requests), session-mean share, unused-definition ceiling (equal weight per name, 'other' excluded).
2. Concentration at D >= 26k and D >= 40k: requests held by the top 1, 5, 10 accounts; share of the definition bill.
3. Elasticity: ln(session share) on ln D and ln L, harness fixed effects (within-harness demeaning), top-level sessions of >= 3 requests, 300 account-bootstrap resamples.
4. rho = (mean bill of the last 3 requests) / (mean bill of all requests) per top-level session of >= 5 requests: median, and the bill-weighted mean; and the mean request bill by step bin relative to the session's mean.
5. TTFT change from the previous request (same session, idle gap < 30 s) at tool-definition changes against all other requests, by prefix-length bin of the previous prompt (medians; bootstrap over the change events).
Run: python3 -I design/package-v5/tools/d6r3b_fi_b4_regime.py"""
import collections
import math
import random
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import R, W, sessions, dtok, boot_ratio, fmt

DB = [(0, 2000), (2000, 5000), (5000, 10000), (10000, 15000), (15000, 20000), (20000, 26000), (26000, 30000), (30000, 40000), (40000, 10 ** 9)]
PB = [(0, 10000), (10000, 30000), (30000, 100000), (100000, 10 ** 9)]
SB = [(0, 5), (5, 20), (20, 100), (100, 10 ** 9)]


def binof(x, bins):
    for i, (a, b) in enumerate(bins):
        if a <= x < b:
            return i
    return len(bins) - 1


def main():
    recs = []  # per session: dict
    mut_dt = collections.defaultdict(list)
    ctl_dt = collections.defaultdict(list)
    rhos = []
    stepcost = collections.defaultdict(lambda: [0.0, 0.0])
    for s in sessions():
        u, h = s["uid"], s["harness"]
        qs = s["reqs"]
        called = {t[0] for q in qs for t in q["tc"] if t and t[0]}
        bills = []
        dcs = []
        un = 0.0
        prev = None
        Ds = [dtok(q) for q in qs if dtok(q) > 0]
        for i, q in enumerate(qs):
            p = q["p"]
            if p is None:
                prev = q
                continue
            ca = q["ca"]
            cz = min(ca, p) if ca is not None else 0
            b = cz * R + (p - cz) * W + 5 * (q["c"] or 0)
            D = dtok(q)
            dc = min(cz, D)
            d = dc * R + (D - dc) * W
            bills.append((b, d, ca is None, p))
            names = q["defs"] or []
            no = [x for x in names if x != "other"]
            if no:
                un += d * sum(1 for x in no if x not in called) / len(no)
            if prev is not None and prev["p"] is not None and prev["ttft"] is not None and q["ttft"] is not None and q["s"] and prev["e"]:
                gap = (q["s"] - prev["e"]) / 1000.0
                if 0 <= gap < 30:
                    pb = binof(prev["p"], PB)
                    dt = q["ttft"] - prev["ttft"]
                    if q.get("mut") and q["mut"].get("cause") == "tool_definitions":
                        mut_dt[pb].append((u, dt))
                    else:
                        ctl_dt[pb].append(dt)
            prev = q
        if not bills:
            continue
        recs.append({"u": u, "h": h, "top": s["parent"] is None, "L": len(qs), "D": statistics.median(Ds) if Ds else 0, "bill": sum(x[0] for x in bills), "dc": sum(x[1] for x in bills), "un": un, "nullreq": sum(1 for x in bills if x[2])})
        if s["parent"] is None and len(bills) >= 5:
            allm = statistics.mean(x[0] for x in bills)
            if allm > 0:
                rhos.append((statistics.mean(x[0] for x in bills[-3:]) / allm, sum(x[0] for x in bills)))
            for j, x in enumerate(bills):
                k = binof(j, SB)
                stepcost[k][0] += x[0] / allm if allm else 0
                stepcost[k][1] += 1
    tb = sum(r["bill"] for r in recs)
    print(f"session records {len(recs)}; total bill units {tb:.3e}")
    print("\n== 1. by session-median definition tokens D (null cached counted as zero, as R3-R1) ==")
    print("D bin | sessions | accounts | share of all sessions' bill | pooled definitions share | session-mean share | unused ceiling (share of the bin's bill)")
    for i, (a, b) in enumerate(DB):
        sub = [r for r in recs if r["D"] > 0 and a <= r["D"] < b]
        if not sub:
            continue
        acc = collections.defaultdict(lambda: [0.0, 0.0])
        accs = collections.defaultdict(lambda: [0.0, 0.0])
        accu = collections.defaultdict(lambda: [0.0, 0.0])
        for r in sub:
            acc[r["u"]][0] += r["dc"]
            acc[r["u"]][1] += r["bill"]
            accs[r["u"]][0] += r["dc"] / r["bill"] if r["bill"] else 0
            accs[r["u"]][1] += 1
            accu[r["u"]][0] += r["un"]
            accu[r["u"]][1] += r["bill"]
        print(f"{a}-{b if b < 10 ** 8 else 'inf'} | {len(sub)} | {len(acc)} | {sum(r['bill'] for r in sub) / tb:.3f} | {fmt(boot_ratio(acc, 500))} | {fmt(boot_ratio(accs, 500))} | {fmt(boot_ratio(accu, 500))}")
    print("\n== 2. concentration (requests are not stored; sessions are the unit here: bill held and definition bill held) ==")
    for thr in (15000, 26000, 40000):
        sub = [r for r in recs if r["D"] >= thr]
        if not sub:
            continue
        byu = collections.defaultdict(float)
        byd = collections.defaultdict(float)
        for r in sub:
            byu[r["u"]] += r["bill"]
            byd[r["u"]] += r["dc"]
        top = sorted(byu.values(), reverse=True)
        topd = sorted(byd.values(), reverse=True)
        print(f"  D >= {thr}: sessions {len(sub)}, accounts {len(byu)}; share of the whole bill {sum(top) / tb:.3f}; share of the whole definition bill {sum(topd) / sum(r['dc'] for r in recs):.3f}; top 1, 5, 10 accounts hold {top[0] / sum(top):.2f}, {sum(top[:5]) / sum(top):.2f}, {sum(top[:10]) / sum(top):.2f} of these sessions' bill; harnesses {len({r['h'] for r in sub})}")
    print("\n== 3. elasticity of the session definitions share (top-level sessions with at least 3 requests, harness fixed effects) ==")
    rows = [(r["u"], r["h"], math.log(r["D"]), math.log(r["L"]), math.log(r["dc"] / r["bill"])) for r in recs if r["top"] and r["L"] >= 3 and r["D"] > 0 and r["dc"] > 0 and r["bill"] > 0]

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

    pt = fit(rows)
    byacc = collections.defaultdict(list)
    for r in rows:
        byacc[r[0]].append(r)
    ak = list(byacc)
    rnd = random.Random(1)
    bs = []
    for _ in range(300):
        rs = []
        for a in (ak[rnd.randrange(len(ak))] for _ in ak):
            rs.extend(byacc[a])
        bs.append(fit(rs))
    for i, lab in enumerate(("ln D", "ln L")):
        v = sorted(b[i] for b in bs)
        print(f"  elasticity of share on {lab}: {pt[i]:+.2f} ({v[int(0.025 * len(v))]:+.2f} to {v[int(0.975 * len(v))]:+.2f}); sessions {len(rows)}, accounts {len(ak)}")
    print("\n== 4. marginal against average request cost ==")
    rs = sorted(x[0] for x in rhos)
    print(f"  rho = mean bill of the last 3 requests / mean bill of all requests, sessions of >= 5 requests ({len(rs)}): median {rs[len(rs) // 2]:.2f}, p25 {rs[len(rs) // 4]:.2f}, p75 {rs[3 * len(rs) // 4]:.2f}, bill-weighted mean {sum(x[0] * x[1] for x in rhos) / sum(x[1] for x in rhos):.2f}")
    print("  mean request bill relative to the session mean, by step (0-4, 5-19, 20-99, 100+): " + ", ".join(f"{v[0] / v[1]:.2f}" for k, v in sorted(stepcost.items())))
    print("\n== 5. TTFT change from the previous request (gap < 30 s), tool-definition change events against all other requests, by previous prompt length ==")
    for k, (a, b) in enumerate(PB):
        m = mut_dt.get(k, [])
        c = ctl_dt.get(k, [])
        if len(m) < 20 or not c:
            print(f"  prefix {a}-{b if b < 10 ** 8 else 'inf'}: events {len(m)} (too few)")
            continue
        med_m = statistics.median(x[1] for x in m)
        med_c = statistics.median(c)
        rnd = random.Random(1)
        bs = []
        for _ in range(500):
            bs.append(statistics.median(m[rnd.randrange(len(m))][1] for _ in m) - med_c)
        bs.sort()
        print(f"  prefix {a}-{b if b < 10 ** 8 else 'inf'}: events {len(m)} median change {med_m:+.0f} ms; other requests {len(c)} median {med_c:+.0f} ms; difference {med_m - med_c:+.0f} ms ({bs[12]:+.0f} to {bs[487]:+.0f})")


if __name__ == "__main__":
    main()
