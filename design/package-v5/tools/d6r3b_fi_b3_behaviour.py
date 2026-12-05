"""D6 round 3b, B3: observational (non-causal) look at the behavioural channel T3/T4 in the FreeInference trace: does the exposed-definition size move trajectories, output, tool use or tool errors?
Split: accounts by parity of sha256('b3|' + account id): half A = exploration, half B = confirmation (run once, after the protocol and this file's hash are committed). Aggregates only.
Part 1, event study: events = requests with mutation cause 'tool_definitions' in a session record, with 5 or more requests before and 5 or more after (window = 5 before, event and 4 after), idle gap before the event under 300 s, no other tool-definition change inside the window. Outcomes per window: mean ln(1 + completion tokens) per request; tool calls per request; share of tool calls whose status is not 'ok'; whether the session ends within 20 requests of the event. Delta = post window minus pre window. Control: the same windows centred on every 5th position of sessions with no tool-definition change in the window, same harness and step bin; difference-in-differences = event delta minus the stratum's control delta. Groups by size change of the definition block (post over pre tokens): increase (ratio at least 1.2), decrease (at most 1/1.2), small. Account bootstrap (1,000, seed 1).
Part 2, dose-response: top-level sessions of at least 3 requests; exposure = ln(median definition tokens); outcomes ln(requests), mean ln(1+completion), tool-error rate; within (account, harness) demeaning (groups with at least 2 sessions), OLS slope, account bootstrap; also with the group defined by (account, harness, first model).
Run: python3 -I design/package-v5/tools/d6r3b_fi_b3_behaviour.py A|B"""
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


def half(u):
    return "A" if int(hashlib.sha256(("b3|" + u).encode()).hexdigest(), 16) % 2 == 0 else "B"


def sbin(t):
    for i, (a, b) in enumerate(SB):
        if a <= t < b:
            return i
    return len(SB) - 1


def win(qs, a, b):
    """outcomes over requests a..b-1"""
    x = qs[a:b]
    lc = sum(math.log1p(q["c"] or 0) for q in x) / len(x)
    tc = sum(len(q["tc"]) for q in x)
    ncall = tc
    nerr = sum(1 for q in x for t in q["tc"] if t and len(t) > 2 and t[2] != "ok")
    return lc, ncall / len(x), nerr, ncall


def boot_mean(vals_by_acc, B=1000, seed=1):
    """vals_by_acc: dict acc -> list of values; mean of all values with account bootstrap"""
    ks = [k for k in vals_by_acc if vals_by_acc[k]]
    if not ks:
        return float("nan"), float("nan"), float("nan"), 0
    S = {k: (sum(vals_by_acc[k]), len(vals_by_acc[k])) for k in ks}
    pt = sum(v[0] for v in S.values()) / sum(v[1] for v in S.values())
    rnd = random.Random(seed)
    out = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        n = sum(S[k][1] for k in s)
        if n:
            out.append(sum(S[k][0] for k in s) / n)
    out.sort()
    return pt, out[int(0.025 * len(out))], out[int(0.975 * len(out))], sum(v[1] for v in S.values())


def main(which):
    ctrl = collections.defaultdict(lambda: [[], [], [], []])  # stratum -> lists of control deltas (lc, tcrate, err share, end20)
    events = []  # (uid, stratum, ratio, deltas)
    rows = []    # part 2: (uid, harness, firstmodel, lnD, lnL, mean_lc, errrate)
    nsess = 0
    for s in sessions():
        u = s["uid"]
        if half(u) != which:
            continue
        qs = s["reqs"]
        L = len(qs)
        h = s["harness"]
        nsess += 1
        mut = [i for i, q in enumerate(qs) if q.get("mut") and q["mut"].get("cause") == "tool_definitions"]
        if s["parent"] is None and L >= 3:
            Ds = [dtok(q) for q in qs if dtok(q) > 0]
            if Ds:
                calls = [t for q in qs for t in q["tc"] if t]
                er = sum(1 for t in calls if len(t) > 2 and t[2] != "ok") / len(calls) if calls else None
                rows.append((u, h, qs[0]["model"], math.log(statistics.median(Ds)), math.log(L), sum(math.log1p(q["c"] or 0) for q in qs) / L, er))
        if L < PRE + POST:
            continue
        mset = set(mut)
        # events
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
            events.append((u, (h, sbin(t)), ratio, (b[0] - a[0], b[1] - a[1], (b[2] / b[3] if b[3] else None, a[2] / a[3] if a[3] else None), end20)))
        # controls: every 5th position with no change in the window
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
    print(f"half {which}: session records {nsess}; events (clean windows) {len(events)} from {len({e[0] for e in events})} accounts; control strata {len(ctrl)}")
    groups = {"increase (post/pre definition tokens >= 1.2)": lambda r: r >= 1.2, "decrease (<= 1/1.2)": lambda r: r <= 1 / 1.2, "small change": lambda r: 1 / 1.2 < r < 1.2}
    labs = ["ln(1+completion) per request", "tool calls per request", "tool-error share of calls", "session ends within 20 requests of the event"]
    store = {}
    for g, test in groups.items():
        ev = [e for e in events if test(e[2])]
        print(f"\n== {g}: events {len(ev)}, accounts {len({e[0] for e in ev})} ==")
        for k in range(4):
            by = collections.defaultdict(list)
            for u, st, r, d in ev:
                c = cm.get(st, [None] * 4)[k]
                if c is None:
                    continue
                x = d[k] if k != 2 else (d[2][0] - d[2][1] if d[2][0] is not None and d[2][1] is not None else None)
                if x is None:
                    continue
                by[u].append(x - c)
            store[(g, k)] = by
            pt = boot_mean(by)
            print(f"  DiD {labs[k]}: {pt[0]:+.4f} ({pt[1]:+.4f} to {pt[2]:+.4f}) n={pt[3]}")
    print("\n== contrast with the small-change group as placebo (same accounts resampled together; group minus small change) ==")
    pl = "small change"
    for g in list(groups)[:2]:
        for k in range(4):
            A, Bp = store[(g, k)], store[(pl, k)]
            accs = sorted(set(A) | set(Bp))
            def diff(keys):
                na = sum(sum(A.get(a, [])) for a in keys)
                da = sum(len(A.get(a, [])) for a in keys)
                nb = sum(sum(Bp.get(a, [])) for a in keys)
                db = sum(len(Bp.get(a, [])) for a in keys)
                return (na / da - nb / db) if da and db else None
            pt = diff(accs)
            rnd = random.Random(1)
            bs = []
            for _ in range(1000):
                d = diff([accs[rnd.randrange(len(accs))] for _ in accs])
                if d is not None:
                    bs.append(d)
            bs.sort()
            print(f"  {g.split(' (')[0]} minus small change, {labs[k]}: {pt:+.4f} ({bs[int(0.025 * len(bs))]:+.4f} to {bs[int(0.975 * len(bs))]:+.4f})")
    # part 2
    print("\n== Part 2: within (account, harness) dose-response of ln(median definition tokens) on session outcomes ==")
    for keyname, keyf in (("account x harness", lambda r: (r[0], r[1])), ("account x harness x first model", lambda r: (r[0], r[1], r[2]))):
        grp = collections.defaultdict(list)
        for r in rows:
            grp[keyf(r)].append(r)
        grp = {k: v for k, v in grp.items() if len(v) >= 2}
        for lab, idx in (("ln(requests)", 4), ("mean ln(1+completion)", 5), ("tool-error rate", 6)):
            def stats(keys):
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
                return (sxy / sxx if sxx > 0 else float("nan")), nn
            beta, nn = stats(list(grp))
            byacc = collections.defaultdict(list)
            for k in grp:
                byacc[k[0]].append(k)
            accs = list(byacc)
            rnd = random.Random(1)
            bs = []
            for _ in range(300):
                keys = []
                for a in (accs[rnd.randrange(len(accs))] for _ in accs):
                    keys.extend(byacc[a])
                b, _ = stats(keys)
                if b == b:
                    bs.append(b)
            bs.sort()
            sd = statistics.pstdev([r[3] for r in rows])
            print(f"  [{keyname}] {lab}: slope per unit ln D {beta:+.4f} ({bs[int(0.025 * len(bs))]:+.4f} to {bs[int(0.975 * len(bs))]:+.4f}); sessions in groups {nn}, groups {len(grp)}, accounts {len(accs)}; SD of ln D across sessions {sd:.2f}")


if __name__ == "__main__":
    main(sys.argv[1])
