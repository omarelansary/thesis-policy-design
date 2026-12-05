"""D6 round 3c, item 3 (behavioural channel, T3/T4): pooled halves A+B with a heterogeneity test, strata by mutation type and by idle gap before the change, and what precision is needed. Not a confirmation: all accounts have been seen (B4 over all accounts, six reviews); this is an estimation record.
Event study as in B3 (window 5 requests before, the event and 4 after; idle gap before the event under 300 s; no other tool-definition change in the window; difference-in-differences against control windows of the same harness and step bin). Groups: increase (post/pre definition tokens >= 1.2), decrease (<= 1/1.2), small change (placebo); strata: event type (add-only, remove-only, same names other size, add and remove) and gap before the event (under 30 s, 30 to 300 s). Estimates: mean DiD over events, SE = SD of 1,000 account-bootstrap resamples (seed 1). Heterogeneity between halves A and B (the B3 split): z = (A - B) / sqrt(SE_A^2 + SE_B^2).
Dose-response (within account x harness, demeaned OLS of the session outcome on ln median definition tokens): pooled, halves, and heterogeneity z, and the minimal detectable slope (2.8 SE) as the % change in requests over a 10-fold change of D, to compare with the methodological reviewer's criterion (|eps| below about 2% over D from 2k to 20k).
Run: python3 -I design/package-v5/tools/d6r3c_fi_b3_pooled.py"""
import collections
import hashlib
import math
import random
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import sessions, dtok

SB = [(5, 10), (10, 20), (20, 50), (50, 100), (100, 10 ** 9)]
PRE = POST = 5
TYPES = ("add-only", "remove-only", "same names, other size", "add and remove")
LABS = ["ln(1+completion) per request", "tool calls per request", "tool-error share of calls", "session ends within 20 requests"]


def half(u):
    return "A" if int(hashlib.sha256(("b3|" + u).encode()).hexdigest(), 16) % 2 == 0 else "B"


def sbin(t):
    for i, (a, b) in enumerate(SB):
        if a <= t < b:
            return i
    return len(SB) - 1


def win(qs, a, b):
    x = qs[a:b]
    lc = sum(math.log1p(q["c"] or 0) for q in x) / len(x)
    ncall = sum(len(q["tc"]) for q in x)
    nerr = sum(1 for q in x for t in q["tc"] if t and len(t) > 2 and t[2] != "ok")
    return lc, ncall / len(x), nerr, ncall


def etype(prev, q):
    A, B = set(prev["defs"] or []), set(q["defs"] or [])
    if B > A:
        return "add-only"
    if B < A:
        return "remove-only"
    if A == B:
        return "same names, other size"
    return "add and remove"


def est(evs, k, B=1000):
    """mean and bootstrap SE of DiD outcome k over events (account bootstrap); evs: list of (uid, half, ..., dids)"""
    by = collections.defaultdict(list)
    for e in evs:
        v = e[-1][k]
        if v is not None:
            by[e[0]].append(v)
    ks = [a for a in by if by[a]]
    if not ks:
        return None
    S = {a: (sum(by[a]), len(by[a])) for a in ks}
    n = sum(v[1] for v in S.values())
    pt = sum(v[0] for v in S.values()) / n
    rnd = random.Random(1)
    out = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        m = sum(S[a][1] for a in s)
        if m:
            out.append(sum(S[a][0] for a in s) / m)
    return pt, statistics.stdev(out), n, len(ks)


def line(evs, k):
    e = est(evs, k)
    if not e:
        return "n/a"
    return f"{e[0]:+.3f} (SE {e[1]:.3f}; n={e[2]}, accounts {e[3]})"


def main():
    ctrl = collections.defaultdict(lambda: [[], [], [], []])
    raw = []
    rows = []
    for s in sessions():
        u, h = s["uid"], s["harness"]
        qs = s["reqs"]
        L = len(qs)
        hf = half(u)
        mut = [i for i, q in enumerate(qs) if q.get("mut") and q["mut"].get("cause") == "tool_definitions"]
        if s["parent"] is None and L >= 3:
            Ds = [dtok(q) for q in qs if dtok(q) > 0]
            if Ds:
                calls = [t for q in qs for t in q["tc"] if t]
                er = sum(1 for t in calls if len(t) > 2 and t[2] != "ok") / len(calls) if calls else None
                rows.append((u, h, qs[0]["model"], math.log(statistics.median(Ds)), math.log(L), sum(math.log1p(q["c"] or 0) for q in qs) / L, er, len(mut) == 0, hf))
        if L < PRE + POST:
            continue
        mset = set(mut)
        for t in mut:
            if t < PRE or t + POST > L:
                continue
            prev = qs[t - 1]
            gap = (qs[t]["s"] - prev["e"]) / 1000.0 if (qs[t]["s"] and prev["e"]) else 0
            if gap >= 300 or any((j in mset) for j in range(t - PRE + 1, t + POST) if j != t) or (t - PRE in mset):
                continue
            Dpre = [dtok(q) for q in qs[t - PRE:t]]
            Dpost = [dtok(q) for q in qs[t:t + POST]]
            if not all(Dpre) or not all(Dpost):
                continue
            ratio = statistics.mean(Dpost) / statistics.mean(Dpre)
            a, b = win(qs, t - PRE, t), win(qs, t, t + POST)
            end20 = 1.0 if (L - 1 - t) < 20 else 0.0
            d = (b[0] - a[0], b[1] - a[1], (b[2] / b[3] - a[2] / a[3]) if (b[3] and a[3]) else None, end20)
            raw.append((u, hf, (h, sbin(t)), ratio, etype(prev, qs[t]), "lt30" if gap < 30 else "30-300", d))
        for t in range(PRE, L - POST + 1, 5):
            if any(j in mset for j in range(t - PRE, t + POST)):
                continue
            a, b = win(qs, t - PRE, t), win(qs, t, t + POST)
            st = (h, sbin(t))
            ctrl[st][0].append(b[0] - a[0])
            ctrl[st][1].append(b[1] - a[1])
            if a[3] and b[3]:
                ctrl[st][2].append(b[2] / b[3] - a[2] / a[3])
            ctrl[st][3].append(1.0 if (L - 1 - t) < 20 else 0.0)
    cm = {st: [statistics.mean(v) if v else None for v in vs] for st, vs in ctrl.items()}
    evs = []
    for u, hf, st, ratio, ty, gp, d in raw:
        c = cm.get(st)
        if not c:
            continue
        dd = tuple((d[k] - c[k]) if (d[k] is not None and c[k] is not None) else None for k in range(4))
        evs.append((u, hf, ratio, ty, gp, dd))
    # evs tuple: (uid, half, ratio, type, gap, dids); est() uses e[-1]
    print(f"events (clean windows, with a control stratum) {len(evs)} from {len({e[0] for e in evs})} accounts; control strata {len(cm)}")
    groups = (("increase (ratio >= 1.2)", lambda e: e[2] >= 1.2), ("decrease (<= 1/1.2)", lambda e: e[2] <= 1 / 1.2), ("small change (placebo)", lambda e: 1 / 1.2 < e[2] < 1.2), ("all events", lambda e: True))
    print("\n== Part 1. Event study, difference-in-differences, pooled A+B | half A | half B | z for A minus B ==")
    for g, f in groups:
        sub = [e for e in evs if f(e)]
        print(f"\n  {g}: events {len(sub)} (A {sum(1 for e in sub if e[1] == 'A')}, B {sum(1 for e in sub if e[1] == 'B')}), accounts {len({e[0] for e in sub})}")
        for k in range(4):
            ea, eb = est([e for e in sub if e[1] == "A"], k), est([e for e in sub if e[1] == "B"], k)
            z = (ea[0] - eb[0]) / math.sqrt(ea[1] ** 2 + eb[1] ** 2) if ea and eb else float("nan")
            print(f"    {LABS[k]}: pooled {line(sub, k)} | A {ea[0]:+.3f} (SE {ea[1]:.3f}) | B {eb[0]:+.3f} (SE {eb[1]:.3f}) | z {z:+.2f}")
    print("\n== Strata: by event type and by idle gap before the event (all size groups together; pooled) ==")
    for ty in TYPES:
        sub = [e for e in evs if e[3] == ty]
        print(f"  type {ty}: events {len(sub)}, accounts {len({e[0] for e in sub})}: " + "; ".join(f"{LABS[k].split(' per')[0]} {line(sub, k)}" for k in range(4)))
    for gp in ("lt30", "30-300"):
        sub = [e for e in evs if e[4] == gp]
        print(f"  gap {gp}: events {len(sub)}, accounts {len({e[0] for e in sub})}: " + "; ".join(f"{LABS[k].split(' per')[0]} {line(sub, k)}" for k in range(4)))
    print("\n== Contrast: increase and decrease minus small change (placebo), pooled; SE from the joint account bootstrap ==")
    for g, f in groups[:2]:
        for k in range(4):
            A = collections.defaultdict(list)
            Bp = collections.defaultdict(list)
            for e in evs:
                v = e[-1][k]
                if v is None:
                    continue
                if f(e):
                    A[e[0]].append(v)
                elif groups[2][1](e):
                    Bp[e[0]].append(v)
            accs = sorted(set(A) | set(Bp))

            def diff(keys):
                na, da = sum(sum(A.get(a, [])) for a in keys), sum(len(A.get(a, [])) for a in keys)
                nb, db = sum(sum(Bp.get(a, [])) for a in keys), sum(len(Bp.get(a, [])) for a in keys)
                return (na / da - nb / db) if da and db else None
            pt = diff(accs)
            rnd = random.Random(1)
            bs = [x for x in (diff([accs[rnd.randrange(len(accs))] for _ in accs]) for _ in range(1000)) if x is not None]
            print(f"  {g.split(' (')[0]} minus small change, {LABS[k]}: {pt:+.3f} (SE {statistics.stdev(bs):.3f})")
    # Part 2
    print("\n== Part 2. Dose-response within (account x harness): slope per unit ln D | SE (300 account resamples) ==")

    def slopes(rs, idx):
        grp = collections.defaultdict(list)
        for r in rs:
            grp[(r[0], r[1])].append(r)
        grp = {k: v for k, v in grp.items() if len(v) >= 2}

        def st(keys):
            sxy = sxx = 0.0
            nn = 0
            for k in keys:
                v = [r for r in grp[k] if r[idx] is not None]
                if len(v) < 2:
                    continue
                mx = sum(r[3] for r in v) / len(v)
                my = sum(r[idx] for r in v) / len(v)
                for r in v:
                    sxy += (r[3] - mx) * (r[idx] - my)
                    sxx += (r[3] - mx) ** 2
                nn += len(v)
            return (sxy / sxx if sxx > 0 else float("nan")), nn, sxx
        beta, nn, sxx = st(list(grp))
        by = collections.defaultdict(list)
        for k in grp:
            by[k[0]].append(k)
        accs = list(by)
        rnd = random.Random(1)
        bs = []
        for _ in range(300):
            keys = []
            for a in (accs[rnd.randrange(len(accs))] for _ in accs):
                keys.extend(by[a])
            b, _, _ = st(keys)
            if b == b:
                bs.append(b)
        return beta, statistics.stdev(bs), nn, len(grp), len(accs), sxx

    OUT = (("ln(requests)", 4), ("mean ln(1+completion)", 5), ("tool-error rate", 6))
    for lab, idx in OUT:
        res = {}
        for name, rs in (("all", rows), ("A", [r for r in rows if r[8] == "A"]), ("B", [r for r in rows if r[8] == "B"]), ("sessions without a definition change", [r for r in rows if r[7]])):
            res[name] = slopes(rs, idx)
        z = (res["A"][0] - res["B"][0]) / math.sqrt(res["A"][1] ** 2 + res["B"][1] ** 2)
        print(f"  {lab}: pooled {res['all'][0]:+.3f} (SE {res['all'][1]:.3f}; sessions {res['all'][2]}, groups {res['all'][3]}, accounts {res['all'][4]}) | A {res['A'][0]:+.3f} (SE {res['A'][1]:.3f}) | B {res['B'][0]:+.3f} (SE {res['B'][1]:.3f}) | z(A-B) {z:+.2f} | no-change sessions only {res['sessions without a definition change'][0]:+.3f} (SE {res['sessions without a definition change'][1]:.3f}; sessions {res['sessions without a definition change'][2]})")
        if idx == 4:
            se = res["all"][1]
            print(f"      minimal detectable slope at 80% power and 5% (2.8 SE): {2.8 * se:.3f} = {100 * (math.exp(2.8 * se * math.log(10)) - 1):.0f}% change in requests over a 10-fold change of D; the reviewer's criterion (|eps| < 2% over D 2k to 20k) is a slope of {math.log(1.02) / math.log(10):.4f}, so the SE would have to be {math.log(1.02) / math.log(10) / 2.8:.4f}: {se / (math.log(1.02) / math.log(10) / 2.8):.0f} times smaller, i.e. about {(se / (math.log(1.02) / math.log(10) / 2.8)) ** 2:.0f} times the information")
    # within-group spread of ln D
    sd_within = []
    grp = collections.defaultdict(list)
    for r in rows:
        grp[(r[0], r[1])].append(r[3])
    wv = [statistics.pvariance(v) for v in grp.values() if len(v) >= 2]
    print(f"\n  within (account x harness) SD of ln D (groups with at least 2 sessions): median {statistics.median([math.sqrt(x) for x in wv]):.2f}; groups {len(wv)}")


if __name__ == "__main__":
    main()
