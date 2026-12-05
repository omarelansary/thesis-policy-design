"""D6 round 3, study S1b: recurrence of called tools by ACCOUNT on the FreeInference Agentic Trace (slim files). stdlib only; aggregates only; the release has user ids (267 accounts, pseudonymous) and the tools actually called per request; rare names (< 3 accounts) are 'other'.
Run: python3 -I design/package-v5/tools/d6r3_fi_recur.py HALF SLIM1.jsonl [SLIM2.jsonl ...]     HALF = even | odd   (accounts split by the parity of the sha256 of the user id)
"Tail" tools of a harness = called names that are NOT among the 10 most-called names of that harness, where the 10 are fixed from the EVEN accounts only (so the odd half is never used to define the core). 'other' is excluded from the tail (masked rare names).
Per session (top-level; nested subagent sessions are merged into their parent): T = set of tail names called. Histories are ordered by session start and conditioned on the harness: OWN = the same account's earlier sessions in that harness; OTHERS = all other accounts' earlier sessions in that harness.
Seeds = top-3 names by number of earlier sessions that used them. Coverage = share of T in the seeds; precision = share of seeds used. Paired difference OWN minus OTHERS per session (sessions where both lists are non-empty), bootstrap over accounts (2,000 resamples, seed 1)."""
import collections
import hashlib
import json
import random
import sys

K = 3
TOPCORE = 10


def half(u):
    return int(hashlib.sha256(u.encode()).hexdigest(), 16) % 2


def boot(cl, B=2000, seed=1):
    ks = [k for k in cl if cl[k][1] > 0]
    if not ks:
        return (float("nan"),) * 3 + (0,)
    pt = sum(cl[k][0] for k in ks) / sum(cl[k][1] for k in ks)
    rnd = random.Random(seed)
    v = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        d = sum(cl[k][1] for k in s)
        if d:
            v.append(sum(cl[k][0] for k in s) / d)
    v.sort()
    return pt, v[int(0.025 * len(v))], v[int(0.975 * len(v))], sum(cl[k][1] for k in ks)


def fmt(t):
    return f"{t[0]:.3f} ({t[1]:.3f} to {t[2]:.3f}) n={t[3]}"


def main(which, files):
    sessions = {}
    for fn in files:
        for line in open(fn):
            s = json.loads(line)
            names = {t[0] for r in s["reqs"] for t in r["tc"] if t and t[0]}
            if s["parent"] is None:
                sessions[s["sid"]] = {"u": s["uid"], "h": s["harness"], "t": s["start"] or 0, "n": names}
            else:
                sessions.setdefault("__nested__", {})[id(s)] = (s["parent"][0], names)
    nested = sessions.pop("__nested__", {})
    for pid, names in nested.values():
        if pid in sessions:
            sessions[pid]["n"] |= names
    # fixed core per harness from EVEN accounts
    cnt = collections.defaultdict(collections.Counter)
    for s in sessions.values():
        if half(s["u"]) == 0:
            for n in s["n"]:
                cnt[s["h"]][n] += 1
    core = {h: {n for n, _ in c.most_common(TOPCORE)} for h, c in cnt.items()}
    sel = {sid: s for sid, s in sessions.items() if half(s["u"]) == (0 if which == "even" else 1)}
    allsess = sorted(sessions.items(), key=lambda kv: kv[1]["t"])
    own = collections.defaultdict(collections.Counter)
    own_n = collections.Counter()
    glob = collections.defaultdict(collections.Counter)
    cov = {k: collections.defaultdict(lambda: [0.0, 0]) for k in ("own", "oth", "diff", "prec_own", "prec_oth", "seen_own", "seen_oth")}
    nsel = nwith = 0
    for sid, s in allsess:
        h, u = s["h"], s["u"]
        T = {n for n in s["n"] if n != "other" and n not in core.get(h, set())}
        if sid in sel:
            nsel += 1
            if T:
                nwith += 1
                oth = glob[h].copy()
                for k_, v_ in own[(u, h)].items():
                    oth[k_] -= v_

                def topk(c):
                    return [t for t, v in sorted(((t, v) for t, v in c.items() if v > 0), key=lambda x: (-x[1], x[0]))[:K]]
                so, sg = topk(own[(u, h)]) if own_n[(u, h)] else [], topk(oth)
                n = len(T)
                if so:
                    cov["seen_own"][u][0] += sum(1 for t in T if own[(u, h)][t] > 0) / n
                    cov["seen_own"][u][1] += 1
                if sg:
                    cov["seen_oth"][u][0] += sum(1 for t in T if oth[t] > 0) / n
                    cov["seen_oth"][u][1] += 1
                if so:
                    cov["own"][u][0] += sum(1 for t in T if t in so) / n
                    cov["own"][u][1] += 1
                    cov["prec_own"][u][0] += sum(1 for t in so if t in T) / len(so)
                    cov["prec_own"][u][1] += 1
                if sg:
                    cov["oth"][u][0] += sum(1 for t in T if t in sg) / n
                    cov["oth"][u][1] += 1
                    cov["prec_oth"][u][0] += sum(1 for t in sg if t in T) / len(sg)
                    cov["prec_oth"][u][1] += 1
                if so and sg:
                    cov["diff"][u][0] += (sum(1 for t in T if t in so) - sum(1 for t in T if t in sg)) / n
                    cov["diff"][u][1] += 1
        for t in T:
            glob[h][t] += 1
            own[(u, h)][t] += 1
        own_n[(u, h)] += 1
        if sid not in sel:
            pass
    nacc = len({s["u"] for s in sel.values()})
    print(f"half={which}: accounts {nacc}, top-level sessions {len(sel)}; sessions with at least one tail tool {nwith} ({nwith / max(1, nsel):.2f}); core = the {TOPCORE} most-called names of each harness among EVEN accounts")
    print("  seen before (share of the session's tail names): in the account's own earlier sessions:", fmt(boot(cov["seen_own"])), "; in other accounts' earlier sessions:", fmt(boot(cov["seen_oth"])))
    print("  top-3 seeds coverage: own", fmt(boot(cov["own"])), "| others", fmt(boot(cov["oth"])))
    print("  top-3 seeds precision: own", fmt(boot(cov["prec_own"])), "| others", fmt(boot(cov["prec_oth"])))
    print("  paired coverage difference own minus others (sessions where both lists exist):", fmt(boot(cov["diff"])))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])
