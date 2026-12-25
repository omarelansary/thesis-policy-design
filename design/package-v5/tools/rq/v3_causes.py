#!/usr/bin/env python3
"""Three follow-up questions on stored runs (INT-T-194): (1) same task, lost tool called or not: solved? (2) do memories from failed sessions pass the failure on? (3) how do tasks of one kind differ? Offline."""
import collections, json, os, re, sys
import v3_tool_stages as V, ws8_memory as M, ws10_analyze as Z
sc = V.sc; R = [r for r in V.rows() if "wrong" not in r["arm"] and "mwchk" not in r["arm"]]
print("(1) tasks with solved and failed runs; tool called / not called -> solved")
tot = {h: [0, 0, 0, 0] for h in ("D", "C")}
for m in ("ds", "gl", "gp"):
    G = collections.defaultdict(list)
    for r in R:
        if r["m"] == m: G[r["t"]].append(r)
    for t, v in sorted(G.items()):
        if len({r["ok"] for r in v}) < 2: continue
        h = "D" if sc(t) in V.DISC else "C"
        for x in sorted(set().union(*[r["need"] for r in v])):
            c = [r["ok"] for r in v if x in r["called"]]; n = [r["ok"] for r in v if x not in r["called"]]
            if not c or not n: continue
            tot[h][0] += sum(c); tot[h][1] += len(c); tot[h][2] += sum(n); tot[h][3] += len(n)
            if len(n) >= 3 and len(c) >= 3 and h == "D": print(f"   {m} {t} {x}: called {sum(c)}/{len(c)} solved, not called {sum(n)}/{len(n)}")
print("   all pairs: discovery called %d/%d, not called %d/%d | check called %d/%d, not called %d/%d" % (*tot["D"], *tot["C"]))
print("(2) later tasks by quality of the remembered session (WS8 bill test arms)")
res = {}
for f in (Z.PK / "inputs/rq").glob("ws*/rescore.json"): res.update(json.load(open(f)))
for mt, m in (("dsflash", "ds"), ("glmflash", "gl"), ("gptoss", "gp")):
    good, bad = set(), set()
    for t, (d, r) in M.source_runs(mt).items():
        if r["terminated"] != "completed_called": continue
        e = {**json.load(open(d + "/evaluation.json")).get("individual", {}), **res.get(os.path.basename(d), {})}[t]["success"]; (good if e else bad).add(sc(t))
    for nm, K in (("good", good), ("FAILED", bad)):
        o = []
        for arm in ("pol_nocon", "pol_mtool", "pol_mproc"):
            X = {r["t"]: r["ok"] for r in R if r["m"] == m and r["arm"] == arm and r["runs"] == "runs-ws8" and sc(r["t"]) in K and not r["t"].endswith("_1")}; o.append(f"{arm} {sum(X.values())}/{len(X)}")
        print("  ", m, nm, "source,", len(K), "kinds:", ", ".join(o))
print("(3) kinds: same sentence apart from names, numbers and quotes? same needed tools?")
norm = lambda s: re.sub(r"\s+", " ", re.sub(r'"[^"]*"|\b\d[\d.,:]*\b|(?<!^)(?<![.?!] )\b[A-Z]\w+', "#", s)).strip()
c = collections.Counter()
for k in V.KINDS:
    T = [f"{k}_{i}" for i in (1, 2, 3) if f"{k}_{i}" in V.TASKS]; c[(len({norm(M.instr(t)) for t in T}) == 1, len({frozenset(V.W7.gold(t)) for t in T}) == 1)] += 1
print("   (same sentence, same tools): kinds", dict(c))
for k in ("3ab5b8b", "60d0b5b", "afc0fce"):
    for i in (1, 2, 3): print("   ", f"{k}_{i}", M.instr(f"{k}_{i}")[:190])
