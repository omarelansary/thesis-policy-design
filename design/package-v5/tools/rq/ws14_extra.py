#!/usr/bin/env python3
"""WS14, counts made after the results were seen (post hoc; said so in the results record). Offline.
  1 version 2 and version 3 as two runs of nearly the same program, against v0 and the default agent; with WS10 for the repeated tasks
  2 how the default agent fails: runs without any working call to an app, runs that reached the step limit
  3 the bill on tasks that both the default agent and the version solve"""
import collections, glob, json, os
import ws10_analyze as Z, ws14_analyze as W
CORE = ("supervisor__", "tools__")


def main():
    T, _ = Z.load(W.RUNS, W.W / "rescore.json"); P, _ = Z.load(Z.PK / "inputs/pilot/local/runs-ws10", Z.PK / "inputs/rq/ws10/rescore.json"); out = {}
    for m in W.NAME:
        F = {t: a for (mm, t), a in T.items() if mm == m and set(W.ARMS) <= set(a) and all(a[z]["ok"] is not None for z in W.ARMS)}; o = out[m] = {"tasks": len(F)}; print(f"\n== {W.NAME[m]} {len(F)} tasks")
        for t, a in F.items(): a["final"] = {"bill": (a["m2_rabc"]["bill"] + a["m3_rabk"]["bill"]) / 2, "ok": (a["m2_rabc"]["ok"] + a["m3_rabk"]["ok"]) / 2}
        for y in ("a1", "pol_nocon"):
            c = o[f"final/{y}"] = Z.stat(F, "final", y); print(f"  1 v2 and v3 together against {W.LAB[y]:8s} bill {W.iv(c['bill'])} | solved {W.iv(c['solved_diff'])}")
        rep = [t for t in F if (m, t) in P and "m2_rabc" in P[m, t] and P[m, t]["m2_rabc"]["ok"] is not None]
        if rep: v0 = [x["pol_nocon"]["ok"] for t in rep for x in (P[m, t], F[t])]; v = [P[m, t]["m2_rabc"]["ok"] for t in rep] + [F[t][z]["ok"] for t in rep for z in ("m2_rabc", "m3_rabk")]; o["with_ws10"] = r = {"v0": [v0.count(False), len(v0)], "v2v3": [v.count(False), len(v)]}; print("    repeated tasks, WS10 and WS14 together, failed runs:", r)
        E = collections.defaultdict(list)
        for d in glob.glob(str(W.RUNS / f"sc{m}-*")):
            if os.path.exists(d + "/events.jsonl"):
                for e in map(json.loads, open(d + "/events.jsonl")):
                    if e["type"] == "result": E[os.path.basename(d), e["task"]].append(e)
        for a in W.ARMS:
            n = {"no_app_call": 0, "no_app_call_solved": 0, "limit": 0, "limit_solved": 0, "bill_of_limit_runs": 0.0}; tot = 0
            for t, x in F.items():
                r = x[a]; tot += r["bill"]; w = [e for e in E[r["tag"], t] if not e["error"] and not e["name"].startswith(CORE) and not e["name"].endswith("__login")] + [e for e in E[r["tag"], t] if e["name"] in ("tools__call", "tools__gather") and not e["error"]]
                if not w: n["no_app_call"] += 1; n["no_app_call_solved"] += r["ok"]
                if r["end"] != "completed_called": n["limit"] += 1; n["limit_solved"] += r["ok"]; n["bill_of_limit_runs"] += r["bill"]
            n["bill_of_limit_runs"] = round(n["bill_of_limit_runs"] / tot, 3); o.setdefault("fail", {})[a] = n; print(f"  2 {W.LAB[a]:8s}", n)
        for a in W.ARMS[1:]:
            S = {t: x for t, x in F.items() if x[a]["ok"] and x["a1"]["ok"]}; c = o[f"both_solved:{a}"] = Z.stat(S, a, "a1"); print(f"  3 {W.LAB[a]} against default on the {len(S)} tasks both solve: bill {W.iv(c['bill'])}")
    return out


if __name__ == "__main__":
    import sys
    r = main()
    if "write" in sys.argv: json.dump(r, open(W.W / "results-extra.json", "w"), indent=1)
