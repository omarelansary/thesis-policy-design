"""D6 round 4, mandate 2(c) (append-only exposure, F2a) and recurrence evidence on FreeInference. Aggregates only; tool names are used internally and never printed.
1. Within-session reuse: share of calls that repeat an already-called tool; share of distinct called tools used at least 2 and at least 5 times (top-level sessions with at least one call).
2. Timing of discoveries: for each distinct tool called in a session, the request index of its first call; cumulative share of distinct tools first called within the first 1, 3, 5, 10, 20 requests; and, in sessions of at least 20 requests, within the first 10%, 25%, 50% of the session; share of all requests that carry a first call.
3. Across sessions: for each top-level session with an earlier session of the same account and harness, the share of its called, exposed tools covered by the k most frequently used tools of the account's EARLIER sessions (same harness; frequency = number of earlier sessions that called the tool; only tools exposed in this session count), against a size-matched random subset of the session's exposed tools (expected coverage min(k, N)/N). Account-equal and session-pooled; account bootstrap for the difference.
4. Prefix rewrite when only definitions are added (add-only events: exposed names are a strict superset of the previous request's): retained cached share (cached now over cached before, per-provider null policy, both non-null), by idle gap under 30 s and 30 to 300 s.
Run: python3 -I design/package-v5/tools/d6r4_recurrence.py"""
import collections
import random
import statistics
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3c_fi_common import sessions, walk


def main():
    nc = nrep = 0
    dist = []   # per session counts
    first_idx = []  # (idx, L)
    nfirst = nreq = 0
    ev = {"lt30": [], "30-300": []}
    acc_hist = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(int)))  # uid -> harness -> tool -> sessions that called it
    cover = {k: [] for k in (3, 5, 10, 20)}  # (uid, covered, base_n, random_expected)
    sess_list = []
    for s in sessions():
        if s["parent"] is not None or not s["reqs"]:
            continue
        sess_list.append(s)
    sess_list.sort(key=lambda s: s["start"] or 0)
    n_add = n_ev_all = 0
    for s in sess_list:
        reqs = s["reqs"]
        cnt = collections.Counter()
        first = {}
        for i, q in enumerate(reqs):
            nreq += 1
            fc_here = False
            for t in q["tc"]:
                if t and t[0]:
                    cnt[t[0]] += 1
                    if t[0] not in first:
                        first[t[0]] = i
                        fc_here = True
            if fc_here:
                nfirst += 1
        if cnt:
            tot = sum(cnt.values())
            nc += tot
            nrep += tot - len(cnt)
            dist.append((len(cnt), sum(1 for v in cnt.values() if v >= 2), sum(1 for v in cnt.values() if v >= 5)))
            for t, i in first.items():
                first_idx.append((i, len(reqs)))
        # across sessions
        exposed = set()
        for q in reqs:
            exposed |= {x for x in (q["defs"] or []) if x != "other"}
        called_e = set(cnt) & exposed
        u, h = s["uid"], s["harness"]
        H = acc_hist[u][h]
        nprior = sum(1 for _ in H)
        if called_e and H:
            cand = [(H[t], t) for t in exposed if t in H]
            cand.sort(key=lambda x: -x[0])
            for k in cover:
                top = {t for _, t in cand[:k]}
                cover[k].append((u, len(called_e & top), len(called_e), min(k, len(exposed)) / len(exposed)))
        for t in cnt:
            H[t] += 1
        # add-only events
        prev = None
        for i, q, pv, gap, ca in walk(s, "prov"):
            m = q.get("mut")
            if pv is not None and m and m.get("cause") == "tool_definitions" and ca is not None and pv["p"] is not None and gap is not None:
                A, B = set(pv["defs"] or []), set(q["defs"] or [])
                n_ev_all += 1
                if B > A and pv["ca"] is not None:
                    n_add += 1
                    pca = min(pv["ca"], pv["p"])
                    if pca > 0:
                        ev["lt30" if gap < 30 else "30-300"].append(min(1.0, ca / pca)) if gap < 300 else None
    print(f"top-level sessions {len(sess_list)}; requests {nreq}")
    print(f"\n== 1. within-session reuse (sessions with at least one call: {len(dist)}) ==")
    print(f"  calls {nc}; share of calls that repeat an already-called tool {100 * nrep / nc:.1f}%; mean distinct tools per session {statistics.mean(d[0] for d in dist):.1f} (median {statistics.median(d[0] for d in dist)}); share of distinct tools used >= 2 times {100 * sum(d[1] for d in dist) / sum(d[0] for d in dist):.1f}%, >= 5 times {100 * sum(d[2] for d in dist) / sum(d[0] for d in dist):.1f}%")
    print("\n== 2. timing of discoveries (first call of each distinct tool) ==")
    n = len(first_idx)
    print("  distinct tools first called within the first 1, 3, 5, 10, 20 requests: " + ", ".join(f"{100 * sum(1 for i, L in first_idx if i < k) / n:.0f}%" for k in (1, 3, 5, 10, 20)))
    long_ = [(i, L) for i, L in first_idx if L >= 20]
    print(f"  in sessions of at least 20 requests ({len(long_)} distinct tools): within the first 10%, 25%, 50% of the session: " + ", ".join(f"{100 * sum(1 for i, L in long_ if i < f * L) / len(long_):.0f}%" for f in (0.1, 0.25, 0.5)))
    print(f"  requests that carry a first call: {100 * nfirst / nreq:.1f}% of all requests")
    print("\n== 3. cross-session reuse: share of the session's called, exposed tools covered by the account's k most used earlier tools (same harness) | size-matched random subset | difference with account-bootstrap 95% interval ==")
    for k, rows in cover.items():
        pooled = sum(r[1] for r in rows) / sum(r[2] for r in rows)
        rnd = sum(r[3] * r[2] for r in rows) / sum(r[2] for r in rows)
        by = collections.defaultdict(lambda: [0, 0, 0.0])
        for u, c, n_, e in rows:
            by[u][0] += c
            by[u][1] += n_
            by[u][2] += e * n_
        accs = list(by)
        eq = statistics.mean(by[a][0] / by[a][1] for a in accs)
        eqr = statistics.mean(by[a][2] / by[a][1] for a in accs)
        rr = random.Random(1)
        bs = []
        for _ in range(500):
            p = [accs[rr.randrange(len(accs))] for _ in accs]
            bs.append(sum(by[a][0] for a in p) / sum(by[a][1] for a in p) - sum(by[a][2] for a in p) / sum(by[a][1] for a in p))
        bs.sort()
        print(f"  k = {k}: sessions {len(rows)}, accounts {len(accs)}; pooled {100 * pooled:.0f}% vs random {100 * rnd:.0f}% (difference {100 * (pooled - rnd):+.0f} points, {100 * bs[12]:+.0f} to {100 * bs[487]:+.0f}); account-equal {100 * eq:.0f}% vs {100 * eqr:.0f}%")
    print("\n== 4. prefix rewrite at add-only definition events (retained cached share of the previous cached count; per-provider null policy; gaps under 300 s) ==")
    print(f"  tool-definition events with a predecessor: {n_ev_all}; add-only {n_add} ({100 * n_add / n_ev_all:.0f}%)")
    for g, v in ev.items():
        if not v:
            continue
        v.sort()
        print(f"  gap {g}: events {len(v)}; retained share median {v[len(v) // 2]:.2f}, p25 {v[len(v) // 4]:.2f}, p75 {v[3 * len(v) // 4]:.2f}; share retaining at least 0.9: {100 * sum(1 for x in v if x >= 0.9) / len(v):.0f}%; under 0.5: {100 * sum(1 for x in v if x < 0.5) / len(v):.0f}%; under 0.2: {100 * sum(1 for x in v if x < 0.2) / len(v):.0f}%")


if __name__ == "__main__":
    main()
