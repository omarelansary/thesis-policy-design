#!/usr/bin/env python3
"""(1) lost READING tools only (an action not called may be a result of being stuck). (2) which cheap start list would have contained the needed tools? Offline, both halves (INT-T-194)."""
import collections, itertools
import v3_tool_stages as V, ws8_memory as M
sc = V.sc; R = [r for r in V.rows() if "wrong" not in r["arm"] and "mwchk" not in r["arm"]]; READ = lambda x: x.split("__")[1].split("_")[0] in ("show", "search", "get", "list")
print("(1) tasks with solved and failed runs, reading tools only; and only runs the agent finished itself")
for h in ("D", "C"):
    for m in ("ds", "gl", "gp"):
        G = collections.defaultdict(list)
        for r in R:
            if r["m"] == m and (sc(r["t"]) in V.DISC) == (h == "D") and r["end"] == "completed_called": G[r["t"]].append(r)
        a = [0] * 4; ts = set()
        for t, v in G.items():
            if len({r["ok"] for r in v}) < 2: continue
            for r in v:
                lost = any(READ(x) and x not in r["called"] for x in r["need"]); a[2 * lost] += r["ok"]; a[2 * lost + 1] += 1; ts.add(t)
        print(f"   {h} {m}: {len(ts)} tasks | all needed reading tools called: solved {a[0]}/{a[1]} | one missing: solved {a[2]}/{a[3]}")
print("(2) share of tasks whose start list holds every needed tool / share of needed tools / mean list length")
app = lambda x: x.split("__")[0]
for h in ("D", "C"):
    for m in ("ds", "gl", "gp"):
        P = collections.defaultdict(list); mem = {}
        for r in R:
            if r["m"] != m or (sc(r["t"]) in V.DISC) != (h == "D") or not r["need"]: continue
            (mem.__setitem__(r["t"], r["dec"]) if r["mem"] else P[r["t"]].append(r["dec"])); need = None
        N = {r["t"]: r["need"] for r in R}; out = []
        def score(name, f, T):
            z = [(f(t), N[t]) for t in T]; z = [(sum(n <= d for d in ds) / len(ds), sum(len(n & d) for d in ds) / len(ds) / len(n), sum(map(len, ds)) / len(ds)) for ds, n in z if ds]
            out.append(f"{name} {sum(x[0] for x in z)/len(z):.2f}/{sum(x[1] for x in z)/len(z):.2f}/{sum(x[2] for x in z)/len(z):.1f}")
        T = [t for t in P if len(P[t]) >= 3 and t in mem]
        if not T: print("  ", h, m, "too few"); continue
        score("one prediction", lambda t: P[t], T); score("two predictions joined", lambda t: [a | b for a, b in itertools.combinations(P[t], 2)], T); score("three joined", lambda t: [a | b | c for a, b, c in itertools.combinations(P[t], 3)], T)
        score("memory alone", lambda t: [mem[t]], T); score("memory + one prediction", lambda t: [mem[t] | p for p in P[t]], T); print("  ", h, m, len(T), "tasks |", " | ".join(out))
L = [(r, x) for r in R if not r["ok"] and r["end"] == "completed_called" for x in r["need"] - r["called"] if x not in r["dec"]]
print("(3) lost, never declared, silent failures:", len(L), "| app of the tool already in the start list:", sum(app(x) in {app(d) for d in r["dec"]} for r, x in L), "| most common:", collections.Counter(x for r, x in L).most_common(6))
