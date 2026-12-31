#!/usr/bin/env python3
"""WS36: where the bill differs on the 9 tasks and what each start list lacked. Practice tasks only, offline."""
import collections, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws35_table as T, ws7_predictor_screen as W7, ws8_memory as M
T.NAME["m7_word"] = "recognised"; PARTS = T.PARTS
if __name__ == "__main__":
    N = T.read((("runs-ws36", ("m7_word",)),)); O = json.load(open(T.W + "runs.json")); G = lambda t: {n for n in W7.gold(t) if not M.core(n)}; ids = {r["task"] for r in N}; pol = {}
    for r in N:
        for l in open(T.A.L + r["folder"] + "/trace/policy.jsonl"):
            e = json.loads(l)
            if e.get("kind") == "exposure" and "why" in e and e["task"] == r["task"]: pol[r["model"], r["task"]] = e["declared"]
    for m, mt in (("ds", "dsflash"), ("gl", "glmflash"), ("gp", "gptoss")):
        mem = json.load(open(M.W8 / f"plans/mem-{mt}-pol_mtool.json")); a = {r["task"]: r for r in N if r["model"] == m}; b = {r["task"]: r for r in O if r["model"] == m and r["agent"] == "version 6" and r["task"] in ids}; assert len(a) == len(b) == 9
        print("\n#", m, "mean of 9, thousand units: told -> recognised"); [print(f"   {p:26} {sum(r['parts'][i] for r in b.values()) / 9:6.2f} -> {sum(r['parts'][i] for r in a.values()) / 9:6.2f}") for i, p in enumerate(PARTS)]
        for k in ("bill", "requests"): print("  ", k, round(sum(r[k] for r in b.values()) / 9, 2), "->", round(sum(r[k] for r in a.values()) / 9, 2))
        for t in sorted(a): g = G(t); print("  ", t, "solved", b[t]["solved"], a[t]["solved"], "| lacking in the reused list:", sorted(g - set(mem[t]["tools"])), "| in the predicted list:", sorted(g - set(pol[m, t])), "| searches", b[t]["counts"].get("searches", 0), a[t]["counts"].get("searches", 0))
