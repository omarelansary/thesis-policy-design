"""INT-T-228 (AUTH-104): the three small tests of ws19/PROTOCOL-2026-12-26.md on stored requests. python3 -I ws19_ask.py save | 1 | 2 | 3. The key is never printed. Requests go to the free university server only."""
import collections, json, os, pickle, random, re, sys, time, urllib.error, urllib.request, concurrent.futures as cf
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S
B = "/home/omar/Documents/thesis-policy-design/"; TMP = B + ".claude/worktrees/_work-tmp/ws19-states.pkl"; OUT = B + "design/package-v5/inputs/rq/ws19/live/"; KEY = open(os.path.expanduser("~/.e-probe/scads.key")).read().strip()
SEARCH = "Find tools that are not in your list. Your list is only a selection: the apps you have access to have many more tools.\nSearch before you decide that something is not possible, before you work around a missing tool, and again when the task needs something new.\nDescribe one thing you need in a few keywords. The best matches come back with their full definitions; run them with tools__call."
CALL = "Run one tool by its exact name. Use it for every tool that is not in your own list, such as those found with tools__search. Never invent a tool name: if you do not have it, search first."
ARG = {"name": "exact tool name, as returned by tools__search", "arguments": "one object with the arguments from that tool's definition"}
DRY = "Not run: the last two searches found nothing new. Go on with the tools you have; if a part cannot be done with them, say so and finish the rest."
WHY = 500
def ask(x, seed=100, **kw):
    b = {k: x[k] for k in ("model", "messages", "tools", "tool_choice", "parallel_tool_calls") if k in x}; b.update(temperature=0, seed=seed, max_tokens=6000, **kw); e = ""
    for w in (0, 5, 15, 30, 45):
        time.sleep(w)
        try:
            r = json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions", data=json.dumps(b).encode(), headers={"Authorization": "Bearer " + KEY, "Content-Type": "application/json"}), timeout=120)); c = r["choices"][0]; m = c["message"]
            return {"calls": m.get("tool_calls") or [], "text": (m.get("content") or "")[:400], "why": (m.get("reasoning_content") or "")[-WHY:], "finish": c.get("finish_reason"), "out": (r.get("usage") or {}).get("completion_tokens")}
        except urllib.error.HTTPError as z: e = f"HTTP {z.code} {z.read()[:160]!r}"
        except Exception as z: e = type(z).__name__
        if e.startswith("HTTP 400"): break
    return {"error": e, "calls": []}
def go(jobs, name, workers=7):
    t = time.time()
    with cf.ThreadPoolExecutor(workers) as p: O = list(p.map(lambda j: (j[0], ask(j[1], **j[2])), jobs))
    os.makedirs(OUT, exist_ok=True); json.dump(O, open(OUT + name, "w")); print(name, len(O), "requests,", round(time.time() - t), "s, errors", collections.Counter(o[1]["error"][:60] for o in O if "error" in o[1]), flush=True); return O
def newtext(x):
    T = json.loads(json.dumps(x["tools"]))
    for d in T:
        f = d["function"]
        if f["name"] == "tools__search": f["description"] = SEARCH
        if f["name"] == "tools__call":
            f["description"] = CALL
            for k, v in ARG.items():
                if k in f["parameters"].get("properties", {}): f["parameters"]["properties"][k]["description"] = v
    return {**x, "tools": T}
def after(x, call, text): return {**x, "messages": x["messages"] + [{"role": "assistant", "content": None, "tool_calls": [{"id": "call_ws19", "type": "function", "function": {k: call["function"][k] for k in ("name", "arguments")}}]}, {"role": "tool", "tool_call_id": "call_ws19", "content": text}]}
def own(x):
    """id values that successful changing calls of this task carried"""
    ms = x["messages"]; r = max([i for i, q in enumerate(ms) if q.get("role") == "user" and "Real Task Instruction" in str(q.get("content"))] or [0]); R = {q.get("tool_call_id"): str(q.get("content")) for q in ms[r:] if q.get("role") == "tool"}
    return {str(v) for q in ms[r:] for c in q.get("tool_calls") or [] for n, a in [S.inner(c)] if not S.READ(n) and not S.bad(R.get(c["id"], "error")) for k, v in a.items() if k.endswith("_id")}
def words(tool, reader, items, mine):
    """The new stop text, for any tool; items = the reading tool's answer as text"""
    try: j = json.loads(items)
    except ValueError: j = None
    rows = j if isinstance(j, list) else next((v for v in j.values() if isinstance(v, list) and v and isinstance(v[0], dict)), None) if isinstance(j, dict) else None
    s = f"Not run yet; this is a check, not an error. {tool} would act on everything that is stored now. {reader} shows: {items}. "
    if not rows: return s + f"If this is what the task asks for, call {tool} again."
    f = [q for q in rows if not {str(v) for k, v in q.items() if k.endswith("_id")} & mine]; name = lambda q: str(next((v for k, v in q.items() if "name" in k or "title" in k), None) or next(iter(q.values())))
    return s + (f"Not added by you in this task: {'; '.join(name(q) for q in f[:20])}. If the task does not mean these, take them out first or use another way. If it does, call {tool} again." if f else f"Everything in it was added by you in this task. Call {tool} again to run it.")
if __name__ == "__main__":
    k = sys.argv[1]
    if k == "save":
        import ws17_statefirst as W
        s = dict(S.build()); s["wrong"] = W.wrong(); pickle.dump(s, open(TMP, "wb")); print({a: len(b) for a, b in s.items()})
    else:
        s = pickle.load(open(TMP, "rb")); rnd = random.Random(1); pick = lambda g, n: [z for m in ("ds", "gl", "gp") for z in [q for q in s[g] if q[0] == m][:n]]
        if k == "1": go([((g, m, t, c), x, {"tool_choice": c} if False else {}) if c == "auto" else ((g, m, t, c), {**x, "tool_choice": "required"}, {}) for g, L in (("equal", s["equal"]), ("plain", pick("plain", 40))) for m, t, x, a, i in L for c in ("auto", "required")], "test1.json")
        if k == "2":
            go([((g, m, t, c, i.get("last"), n), x if c == "old" else newtext(x), {}) for g, L in (("giveup", s["giveup"]), ("enough", pick("enough", 40))) for n, (m, t, x, a, i) in enumerate(L) for c in ("old", "new")], "test2.json")
            go([(("third", m, t, n), after(newtext(x), next(c for c in a["tool_calls"] if c["function"]["name"] == "tools__search"), DRY), {}) for n, (m, t, x, a, i) in enumerate(s["third"])], "test2-stop.json", 4)
        if k == "3":
            J = []
            for g, m, t, tl, rd, x, o, items in s["wrong"]:
                mine = {str(json.loads(items)[0]["product_id"])}
                for c, txt in (("old", f"Not run yet. This call acts on stored items that you have not looked at in this task. {rd} shows now: {items}. Call it again to run it on exactly these."), ("new", words(tl, rd, items, mine))): J += [(("v3 wrong", m, t, tl, c, seed), after(x, o, txt), {"seed": seed}) for seed in (100, 101, 102)]
            for n, (m, t, x, a, i) in enumerate(s["stop"]):
                q = str(x["messages"][-1]["content"]); z = re.match(r"Not run yet\. .*? in this task\. (\w+) shows now: (.*)\. Call it again to run it on exactly these\.", q, re.S); tl = S.inner(x["messages"][-2]["tool_calls"][-1])[0]
                y = {**x, "messages": x["messages"][:-1] + [{**x["messages"][-1], "content": words(tl, z[1], z[2], own(x))}]}
                for c, v in (("old", x), ("new", y)): J += [(("v4 stop", m, t, tl, c, seed, y["messages"][-1]["content"][-420:]), v, {"seed": seed}) for seed in (100, 101, 102)]
            go(J, "test3.json")
