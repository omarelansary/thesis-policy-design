"""D6 round 4, Q3: content-free observational proxies of recovery and resumption in FreeInference (tool-call arguments are not in the data: a repeated call cannot be told from a call to a new target).
Proxies:
 (a) idle returns: user-triggered requests after an idle gap of at least 300 s, at least 3,600 s, at least 24 h (per 1,000 requests; share of sessions with at least one), and the cached share of the request after the gap (resumption cost seen in the cache).
 (b) after a context-reducing mutation (cause compaction, dropped_turns, tool_result) at request t, in the 5 requests from t on against the 5 before: tool calls per request; share of calls in category Read; share of calls whose tool name was already called earlier in the session (name-repeat; includes legitimate reuse); difference-in-differences against control windows (every 5th position of sessions without any mutation in the window, same harness and step bin as in round 3b). Account bootstrap (500). Events need at least 5 requests before and 5 after, gap before under 300 s, and no other mutation of those causes within the window.
Never printed: names, ids. Run: python3 -I design/package-v5/tools/d6r4_recovery.py"""
import collections
import random
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import sessions

CAUSES = ("compaction", "dropped_turns", "tool_result")
SB = [(5, 10), (10, 20), (20, 50), (50, 100), (100, 10 ** 9)]


def sbin(t):
    for i, (a, b) in enumerate(SB):
        if a <= t < b:
            return i
    return len(SB) - 1


def win(reqs, a, b, seen):
    """outcomes over requests a..b-1; seen = set of tool names called before request a (for name repeats)"""
    x = reqs[a:b]
    calls = [t for q in x for t in q["tc"] if t and t[0]]
    n = len(calls)
    if not n:
        return len(calls) / len(x), None, None
    rd = sum(1 for t in calls if t[1] == "Read") / n
    s = set(seen)
    rep = 0
    for q in x:
        for t in q["tc"]:
            if t and t[0]:
                if t[0] in s:
                    rep += 1
                s.add(t[0])
    return n / len(x), rd, rep / n


def main():
    gaps = {300: [0, 0.0, 0], 3600: [0, 0.0, 0], 86400: [0, 0.0, 0]}
    nreq = 0
    nsess = 0
    sess_with = {300: 0, 3600: 0, 86400: 0}
    ctrl = collections.defaultdict(lambda: [[], [], []])
    events = {c: [] for c in CAUSES}
    for s in sessions():
        reqs = s["reqs"]
        L = len(reqs)
        h = s["harness"]
        nsess += 1
        hit = {300: False, 3600: False, 86400: False}
        for i in range(1, L):
            q, p = reqs[i], reqs[i - 1]
            nreq += 1
            if q["trig"] == "user" and q["s"] and p["e"]:
                g = (q["s"] - p["e"]) / 1000.0
                for th in gaps:
                    if g >= th:
                        gaps[th][0] += 1
                        if q["p"] and q["ca"] is not None:
                            gaps[th][1] += min(q["ca"], q["p"]) / q["p"]
                            gaps[th][2] += 1
                        hit[th] = True
        for th in hit:
            sess_with[th] += hit[th]
        if L < 10:
            continue
        mut = {i: (q.get("mut") or {}).get("cause") for i, q in enumerate(reqs) if (q.get("mut") or {}).get("transition") == "mutation"}
        anym = set(mut)
        first_seen = []
        seen = set()
        for q in reqs:
            first_seen.append(set(seen))
            for t in q["tc"]:
                if t and t[0]:
                    seen.add(t[0])
        for t, c in mut.items():
            if c in CAUSES and t >= 5 and t + 5 <= L:
                p = reqs[t - 1]
                gap = (reqs[t]["s"] - p["e"]) / 1000.0 if (reqs[t]["s"] and p["e"]) else 0
                if gap >= 300 or any(j in anym for j in range(t - 5, t + 5) if j != t and mut.get(j) in CAUSES):
                    continue
                a = win(reqs, t - 5, t, first_seen[t - 5])
                b = win(reqs, t, t + 5, first_seen[t])
                events[c].append((s["uid"], (h, sbin(t)), [b[k] - a[k] if (a[k] is not None and b[k] is not None) else None for k in range(3)]))
        for t in range(5, L - 5 + 1, 5):
            if any(j in anym for j in range(t - 5, t + 5)):
                continue
            a = win(reqs, t - 5, t, first_seen[t - 5])
            b = win(reqs, t, t + 5, first_seen[t])
            st = (h, sbin(t))
            for k in range(3):
                if a[k] is not None and b[k] is not None:
                    ctrl[st][k].append(b[k] - a[k])
    print(f"session records {nsess}; requests (excluding first of each session) {nreq}")
    print("\n== (a) user-triggered requests after an idle gap (per 1,000 requests; share of session records with at least one; cached share of the request after the gap) ==")
    for th, (n, cs, nc) in gaps.items():
        print(f"  gap >= {th} s: {1000 * n / nreq:.2f} per 1,000 requests; {100 * sess_with[th] / nsess:.1f}% of sessions; mean cached share after the gap {cs / nc:.2f} (n={nc})")
    cm = {st: [statistics.mean(v) if v else None for v in vs] for st, vs in ctrl.items()}
    print("\n== (b) difference-in-differences of 5 requests after against 5 before a context-reducing mutation, against matched control windows ==")
    labs = ["tool calls per request", "share of calls in category Read", "share of calls to an already-called tool name"]
    for c in CAUSES:
        ev = events[c]
        print(f"  cause {c}: events {len(ev)} from {len({e[0] for e in ev})} accounts")
        for k in range(3):
            by = collections.defaultdict(list)
            for u, st, d in ev:
                cc = cm.get(st, [None] * 3)[k]
                if d[k] is not None and cc is not None:
                    by[u].append(d[k] - cc)
            ks = list(by)
            if not ks:
                continue
            S = {u: (sum(v), len(v)) for u, v in by.items()}
            pt = sum(x[0] for x in S.values()) / sum(x[1] for x in S.values())
            rr = random.Random(1)
            bs = []
            for _ in range(500):
                p = [ks[rr.randrange(len(ks))] for _ in ks]
                n = sum(S[a][1] for a in p)
                bs.append(sum(S[a][0] for a in p) / n)
            bs.sort()
            print(f"    {labs[k]}: {pt:+.3f} ({bs[12]:+.3f} to {bs[487]:+.3f}); n={sum(x[1] for x in S.values())}")
    print(f"  control windows: {sum(len(v[0]) for v in ctrl.values())} in {len(ctrl)} strata")


if __name__ == "__main__":
    main()
