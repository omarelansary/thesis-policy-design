#!/usr/bin/env python3
"""WS23: which tools worked in a session, read from the harness's event log. Same rule as ws15_memory.tools (tools that worked, in order of first use, without logins and supervisor tools; no grade, task text or argument).
The older reader sees single calls only and misses the policy's lists, many-page reads and repeated reads. Self-check on stored practice sessions: 506 of 506 older sessions give the same tools."""
import collections, glob, json, os, pathlib, sys
PK = pathlib.Path(__file__).resolve().parents[2]; sys.path.insert(0, str(PK / "tools/rq")); import ws8_memory as M8


def tools(d):
    C, E, out = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list)
    for l in open(f"{d}/events.jsonl"):
        x = json.loads(l)
        if x.get("type") == "call": C[x["task"], x["step"]].append((x.get("route"), x.get("inner") or x["name"]))
        elif x.get("type") == "result": E[x["task"], x["step"]].append(x["error"])
    for (t, s), c in C.items():
        for (r, n), bad in zip(c, E.get((t, s), [])):
            if not bad and r in ("run", "gather", "declared") and "__" in n and not n.startswith("tools__") and not M8.core(n) and n not in out[t]: out[t].append(n)
    return out


if __name__ == "__main__":
    import ws15_memory as M
    n = same = 0
    for d in glob.glob(str(PK / "inputs/pilot/local/runs-ws8/sc*-pol_nocon-p1-c*")):
        if not (os.path.exists(d + "/events.jsonl") and os.path.exists(d + "/stats.json")): continue
        o = tools(d)
        for t, r in json.load(open(d + "/stats.json"))["tasks"].items():
            if r.get("exception") != "Stop": n += 1; same += M.tools(d, t) == o.get(t, [])
    print(same, "of", n, "older sessions give the same tools in the same order")
