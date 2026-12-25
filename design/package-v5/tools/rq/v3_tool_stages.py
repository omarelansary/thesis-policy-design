#!/usr/bin/env python3
"""Where does a needed tool get lost? Offline, stored runs only (INT-T-194).
Stages of every tool in the benchmark's required list: declared at the start, shown later by a search, never shown; and called or not.
Task kinds are split by hash into a discovery and a check half before anything is read. The required list is evaluator material: used here for analysis only, never by a policy."""
import collections, glob, hashlib, json, os, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import ws8_memory as M, ws7_predictor_screen as W7, ws10_analyze as Z
sc = lambda t: t.split("_")[0]; LOCAL = Z.PK / "inputs/pilot/local"; KINDS = sorted({sc(t) for s in ("train", "dev") for t in M.ids(s)})
DISC = set(sorted(KINDS, key=lambda k: hashlib.sha256(("v3-split-2026-12-25" + k).encode()).hexdigest())[:len(KINDS) // 2]); TASKS = {t for s in ("train", "dev") for t in M.ids(s)}


def rows():
    res = {}
    for f in list((Z.PK / "inputs/rq").glob("ws*/rescore.json")): res.update(json.load(open(f)))
    for d in sorted(glob.glob(str(LOCAL / "runs*/sc*"))):
        b = os.path.basename(d)
        if not all(os.path.exists(f"{d}/{x}") for x in ("events.jsonl", "stats.json", "evaluation.json")): continue
        st = json.load(open(d + "/stats.json")).get("tasks", {}); ev = {**json.load(open(d + "/evaluation.json")).get("individual", {}), **res.get(b, {})}
        E = collections.defaultdict(list); P = {}
        for x in map(json.loads, open(d + "/events.jsonl")): E[x["task"]].append(x)
        if os.path.exists(d + "/trace/policy.jsonl"):
            for x in map(json.loads, open(d + "/trace/policy.jsonl")):
                if x.get("kind") == "exposure": P[x["task"]] = (x.get("declared") or [], x.get("why") or "")
        for t, s in st.items():
            if t not in TASKS or s.get("exception") == "Stop" or t not in ev or t not in P or ev[t].get("success") is None: continue
            calls = [x for x in E[t] if x["type"] == "call"]; called = {x.get("inner") or x["name"] for x in calls} | {x["name"] for x in calls}; before = {}
            for x in calls: before.setdefault(x.get("inner") or x["name"], x.get("shown_before"))
            need = {n for n in W7.gold(t) if not M.core(n)}; dec = set(P[t][0])
            yield {"runs": pathlib.Path(d).parent.name, "tag": b, "m": b[2:4], "arm": b.split("-")[2], "t": t, "ok": bool(ev[t]["success"]), "end": s.get("terminated"), "need": need, "dec": dec, "called": called, "mem": "memory" in P[t][1], "ncalls": len(calls),
                   "search": sum("search" in x["name"] and "__" not in x["name"] or x["name"].startswith("tool_") or "find" in x["name"] and "__" not in x["name"] for x in calls), "names": {x["name"] for x in calls if "__" not in x["name"]}}


if __name__ == "__main__":
    R = list(rows()); print("task runs", len(R), collections.Counter((r["runs"], r["m"]) for r in R)); print("non-app call names", collections.Counter(n for r in R for n in r["names"]).most_common(8))
    for half, S in (("DISCOVERY", [r for r in R if sc(r["t"]) in DISC]), ("CHECK", [r for r in R if sc(r["t"]) not in DISC])):
        if half not in sys.argv[1:]: continue
        for m in sorted({r["m"] for r in S}):
            print("==", half, m)
            for ok in (True, False):
                X = [r for r in S if r["m"] == m and r["ok"] == ok]
                if not X: continue
                n = sum(len(r["need"]) for r in X); miss = [(r, a) for r in X for a in r["need"] - r["called"]]
                end = collections.Counter("finished itself" if r["end"] == "completed_called" else r["end"] for r in X)
                print(f"  {'solved' if ok else 'FAILED'} {len(X)} runs, {len({r['t'] for r in X})} tasks | {dict(end)} | needed tools {n}: declared {sum(len(r['need'] & r['dec']) for r in X)/n:.2f}, never called {len(miss)/n:.3f} | runs with a needed tool never called {sum(bool(r['need'] - r['called']) for r in X)/len(X):.2f}; of those, declared but ignored {sum(a in r['dec'] for r, a in miss)}, not declared {sum(a not in r['dec'] for r, a in miss)}")
