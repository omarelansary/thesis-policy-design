#!/usr/bin/env python3
"""WS13, offline: how often does a run ask again for exactly what it already has? All stored WS10 runs, no model request.
Repeat = a reading call, login or tool search with the same arguments as an earlier successful one, with no successful changing call in between. Counted per run, split by solved and failed."""
import collections, glob, json, re, statistics as st
import v3_tool_stages as V, ws12_check as K
TOK = re.compile(r"eyJ[\w-]+\.[\w-]+\.[\w-]+")
def dialog(tag, t, runs="runs-ws10"):
    f = glob.glob(f"{V.LOCAL}/{runs}/{tag}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")
    if not f: return None
    L = [x for x in map(json.loads, open(f[0])) if x["input"].get("tools")]
    return (L[-1]["input"]["messages"] + [L[-1]["output"]["choices"][0]["message"]], len(L[0]["input"]["messages"]), L) if L else None
def scan(ms, start):
    """[(step, tool, kind, step of the first one, same result?)] of exact repeats, and the number of steps."""
    have, out, step, i = {}, [], 0, start; res = {m.get("tool_call_id"): str(m.get("content")) for m in ms if m["role"] == "tool"}
    for m in ms[start:]:
        if m["role"] != "assistant": continue
        step += 1; batch = {}
        for c in m.get("tool_calls") or []:
            n, a = K.inner(c); txt = res.get(c["id"]); 
            if txt is None: continue
            bad = "Traceback" in txt[:200] or txt.startswith(("Execution failed", "error"))
            quiet = K.read_only(n) or n in ("tools__search", "tools__gather"); k = (n, json.dumps(a, sort_keys=True))
            if not quiet:
                if not bad: have, batch = {}, {}
                continue
            if k in have: out.append((step, n, "login" if n.endswith("__login") else "read", have[k][0], have[k][1] == txt, bad))
            else: batch[k] = (step, txt)
        have.update(batch)
    return out, step
if __name__ == "__main__":
    A = collections.defaultdict(list); logins = collections.Counter()
    for r in V.rows():
        if r["runs"] != "runs-ws10": continue
        d = dialog(r["tag"], r["t"])
        if not d: continue
        rep, n = scan(d[0], d[1]); A[r["m"], r["arm"], r["ok"]].append((r["t"], rep, n, r["end"], d[2]))
        for x in rep:
            if x[2] == "login": logins[r["m"], r["arm"], "same text" if x[4] else "other text"] += 1
    print("repeated logins, result against the first one:", dict(logins))
    for m in ("ds", "gl"):
        for ok in (True, False):
            X = [(a, *x) for (mm, a, o), v in A.items() if mm == m and o == ok for x in v]; H = [x for x in X if x[2]]
            print(f"\n{m} {'solved' if ok else 'FAILED'}: {len(X)} runs, with an exact repeat {len(H)} ({len(H)/len(X):.0%}), repeats per such run {st.mean(len(x[2]) for x in H) if H else 0:.1f}, result differed in {sum(not y[4] for x in H for y in x[2])} of {sum(len(x[2]) for x in H)}")
            for x in sorted(H, key=lambda x: -len(x[2]))[:10 if ok else 14]:
                print("   ", x[0], x[1], x[4], f"steps {x[3]}, repeats {len(x[2])}, first at step {x[2][0][0]}", collections.Counter(y[1].split('__')[-1] for y in x[2]).most_common(3))
