"""WS20, INT-T-230: searches for a tool the agent ALREADY has in its list. The search looks only through the other tools, so it cannot show it and does not say so. Stored runs of versions 3 and 4, offline.
 named   the query is (nearly) the name of a tool in the agent's own list, app part aside: 'remove_song_from_library'
 after   what the agent did in the next step: search again, call the tool, other"""
import collections, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
T = collections.defaultdict(collections.Counter); EX = collections.defaultdict(list); norm = lambda q: re.sub(r"[^a-z]+", "_", q.lower()).strip("_")
for run, arm in (("runs-ws14", "m3_rabk"), ("runs-ws15", "m3_rabk"), ("runs-ws18", "m3_rabk"), ("runs-ws18", "m4_rabk")):
    for (m, t), L in S.load(run, arm).items():
        own = {d["function"]["name"] for d in L[0][0]["tools"]}; short = {norm(n.split("__")[-1]): n for n in own if not n.startswith(("tools__", "supervisor__")) and not n.endswith("__login")} | {norm(n): n for n in own}; k = T[arm[:2], m]; k["runs"] += 1; any_ = False
        for i, (x, a) in enumerate(L):
            for c in a.get("tool_calls") or []:
                if c["function"]["name"] != "tools__search": continue
                q = str(S.obj(c["function"]["arguments"]).get("query", "")); k["searches"] += 1; hit = short.get(norm(q))
                if not hit: continue
                k["for a tool in the own list"] += 1; any_ = True; nx = [S.inner(z)[0] for z in (L[i + 1][1].get("tool_calls") or [])] if i + 1 < len(L) else []; k["then: " + ("searches again" if "tools__search" in nx else "calls the tool" if hit in nx else "other")] += 1; EX[arm[:2], m].append((t, q, hit))
        k["runs with it"] += any_
for q in sorted(T): print(*q, dict(T[q]), EX[q][:3])
