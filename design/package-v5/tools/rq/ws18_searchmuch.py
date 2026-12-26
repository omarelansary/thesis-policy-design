"""INT-T-225: do agents search without end? Searches per run, runs of searches without anything else between, searches that bring nothing new, share of runs that end at the step limit. Default agent, v0, version 3 (WS14, WS15). Offline."""
import collections, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
R = collections.defaultdict(list)
for l in open(C.P + "rq/ws16/live/steps.jsonl"):
    r = json.loads(l); seen = set(); n = new = row = best = 0; ns = len(r["steps"])
    for s in r["steps"]:
        q = [c for c in s["calls"] if c[1] == "tools__search"]; o = [c for c in s["calls"] if c[1] != "tools__search"]
        sh = {x for z in s["res"] for x in (z.get("shown") or [])}
        if q: n += len(q); new += not (sh - seen); seen |= sh
        row = row + 1 if q and not o else 0; best = max(best, row)
    R[r["arm"], r["m"]].append((n, new, best, ns, bool(r["ok"]), r["t"]))
print("version, model: runs | searches per run mean, 95%, most | runs with 10 or more | longest row of search-only steps: 5 or more, most | searches that showed nothing new per run | at the step limit, of these with 10 or more searches")
for k in sorted(R):
    v = R[k]; s = sorted(x[0] for x in v); print("  ", *k, len(v), "|", round(sum(s) / len(s), 1), s[int(.95 * len(s))], s[-1], "|", sum(x >= 10 for x in s), "|", sum(x[2] >= 5 for x in v), max(x[2] for x in v), "|", round(sum(x[1] for x in v) / len(v), 2), "|", sum(x[3] >= 48 for x in v), sum(x[3] >= 48 and x[0] >= 10 for x in v))
print("version 3, runs with 10 or more searches:", [(k[1], x[5], x[0], x[3], "solved" if x[4] else "failed") for k in R if k[0] == "v3" for x in R[k] if x[0] >= 10])
