"""INT-T-225: stop rules for searching, replayed on stored runs. A rule refuses a search; harm = the refused search showed, for the first time, a tool that the run really used later (called by name, through tools__call or tools__gather). Offline.
Assumption: the run goes on as it did, so this shows what a rule would touch, not what the agent would then do.
 dry k   the last k searches showed no tool that was not shown before
 idle k  the last k searches brought no tool that was used before the next search was asked for (known at run time)"""
import collections, json, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
RULES = [("dry", 1), ("dry", 2), ("dry", 3), ("idle", 3), ("idle", 4), ("idle", 5), ("idle", 6), ("idle", 8)]
D = collections.defaultdict(lambda: [0, 0, 0, set(), set(), set()]); U = collections.defaultdict(lambda: [0, 0, 0, 0])
def real(c):
    n, a = c[1], c[2]
    if isinstance(a, str):
        try: a = json.loads(a)
        except ValueError: a = {}
    return str((a or {}).get("name") or n) if n in ("tools__call", "tools__gather") else n
for l in open(C.P + "rq/ws16/live/steps.jsonl"):
    r = json.loads(l); k0 = (r["arm"], r["m"]); st = r["steps"]; used = [{real(c) for c in s["calls"]} for s in st]; seen, before, shown_unused, dry, idle, last = set(), set(), set(), 0, 0, None
    U[k0][2] += 1
    for i, s in enumerate(st):
        q = any(c[1] == "tools__search" for c in s["calls"])
        if q:
            if last is not None: idle = 0 if last & before else idle + 1      # did the run use anything the previous search showed first?
            sh = {x for w in s["res"] for x in (w.get("shown") or [])}; new = sh - seen; hit = {x for x in new - before if any(x in u for u in used[i + 1:])}
            U[k0][0] += len(new); U[k0][1] += len(hit); U[k0][3] += 1; only = all(c[1] == "tools__search" for c in s["calls"])
            for kind, k in RULES:
                if (dry if kind == "dry" else idle) >= k:
                    d = D[k0, kind, k]; d[0] += 1; d[1] += bool(hit); d[2] += only; d[3].add((r["src"], r["t"])); (d[4] if r["ok"] else d[5]).add((r["src"], r["t"]))
            dry = 0 if new else dry + 1; seen |= sh; last = new
        before |= used[i]
for k0 in sorted(U):
    if k0[0] not in ("a1", "v0", "v3"): continue
    u = U[k0]; print(*k0, "runs", u[2], "| search steps", u[3], "| new tools shown", u[0], "used later", u[1], f"({u[1] / max(1, u[0]):.0%})")
    for kind, k in RULES:
        d = D[k0, kind, k]; print(f"    {kind} {k}: refuses {d[0]:4} search steps ({d[2]} with nothing else in the step), of these {d[1]:3} would have found a tool used later | runs touched {len(d[3])}: solved {len(d[4])}, failed {len(d[5])}")
