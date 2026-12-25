#!/usr/bin/env python3
"""WS13: tables for the reading rule of inputs/rq/ws13/PROTOCOL-2026-12-25.md. Written before any result. No request."""
import collections, json, re
import v3_tool_stages as V, ws13_repeats as Q
ARMS = ["m2_abc", "m3_vbc", "m3_abk", "m3_vbk"]; T = json.load(open(V.Z.PK / "inputs/rq/ws13/plans/tasks.json")); b = lambda x: x["prompt"] - .92 * (x["cached"] or 0) + 4 * x["completion"]
if __name__ == "__main__":
    D = collections.defaultdict(dict)
    for r in V.rows():
        if r["runs"] != "runs-ws13": continue
        p = V.LOCAL / "runs-ws13" / r["tag"]; r["bill"] = sum(b(x) for x in map(json.loads, open(p / "trace/calls.jsonl")) if x["task"] == r["t"] and x["status"] == "ok"); r["mod"] = json.load(open(p / "stats.json"))["tasks"][r["t"]].get("modules") or {}
        ms, st, _ = Q.dialog(r["tag"], r["t"], "runs-ws13"); r["rep"], r["steps"] = Q.scan(ms, st); txt = json.dumps([m.get("tool_calls") for m in ms[st:] if m["role"] == "assistant"]); r["guess"] = len(re.findall(r'access_token\W+[a-z_]+_token\b', txt)) if "v" in r["arm"] else 0; D[r["m"], r["t"]][r["arm"]] = r
        r["said"] = [(m["content"][:150]) for m in ms[st:] if m["role"] == "tool" and str(m.get("content")).startswith("Not run: ")]
    for m, mt in (("ds", "dsflash"), ("gl", "glmflash")):
        for kind, L in T[mt].items():
            X = [t for t in L if len(D[m, t]) == 4]; print(f"\n{m} {kind}: {len(X)} of {len(L)} tasks with all four arms")
            if not X: continue
            for a in ARMS: R = [D[m, t][a] for t in X]; print(f"  {a}: solved {sum(r['ok'] for r in R)} | bill {sum(r['bill'] for r in R)/len(R):.0f} ({sum(r['bill'] for r in R)/sum(D[m, t]['m2_abc']['bill'] for t in X):.2f} of version 2) | steps {sum(r['steps'] for r in R)/len(R):.1f} | at step limit {sum(r['end'] == 'step_cap' for r in R)} | refused {sum(r['mod'].get('K_refused', 0) for r in R)} in {sum(bool(r['mod'].get('K_refused')) for r in R)} runs | old names used {sum(r['guess'] for r in R)}")
        X = [t for L in T[mt].values() for t in L if len(D[m, t]) == 4]
        for nm, P in (("V against names", (("m2_abc", "m3_vbc"), ("m3_abk", "m3_vbk"))), ("K against message", (("m2_abc", "m3_abk"), ("m3_vbc", "m3_vbk")))): print(f"  {m} {nm}: " + " ; ".join(f"{y}: won {[t for t in X if D[m, t][y]['ok'] > D[m, t][x]['ok']]} lost {[t for t in X if D[m, t][y]['ok'] < D[m, t][x]['ok']]}" for x, y in P))
        for t in X:
            if any(D[m, t][a]["mod"].get("K_refused") or D[m, t][a]["end"] == "step_cap" for a in ARMS): print("   ", t, {a: ("solved" if D[m, t][a]["ok"] else "failed", D[m, t][a]["steps"], D[m, t][a]["mod"].get("K_refused", 0)) for a in ARMS}); [print("        ", a, s) for a in ARMS for s in D[m, t][a]["said"][:3]]
