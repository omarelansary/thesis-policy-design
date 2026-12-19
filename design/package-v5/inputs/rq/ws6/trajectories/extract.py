"""WS6 trajectories: per-task-pass behavioural metrics. Offline, stdlib only.  Run: python3 -I extract.py  (writes behaviour.jsonl next to this file)
Sources: data/taskpasses.jsonl, data/calls.jsonl, <run folder>/queries.jsonl, tasks/<task>/logs/environment_io.md."""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__))
WS6 = os.path.dirname(HERE)
PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
R, W = 0.08, 4.0
def bill_row(p, c, o): return (p - c) + R * c + W * o

tp = [json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl"))]
calls = collections.defaultdict(list)
for l in open(os.path.join(WS6, "data", "calls.jsonl")):
    d = json.loads(l); calls[(d["model"], d["arm"], d["task"])].append(d)
QCACHE = {}
def queries(folder):
    if folder not in QCACHE:
        m = {}
        f = os.path.join(PKG, folder, "queries.jsonl")
        if os.path.exists(f):
            for l in open(f):
                d = json.loads(l); m.setdefault(d["task"], []).extend(d["searches"])
        QCACHE[folder] = m
    return QCACHE[folder]
BLK = re.compile(r"### Environment Interaction (\d+)(?:\.(\d+))?\n-+\n```python\n(.*?)\n```\n\n```\n(.*?)\n```", re.S)
def parse_env(path):
    try: t = open(path, errors="replace").read()
    except OSError: return None
    out = []
    for m in BLK.finditer(t):
        turn, sub, code, res = int(m.group(1)), m.group(2), m.group(3), m.group(4)
        b = {"turn": turn, "code": code, "out": res, "line": t[:m.start()].count("\n") + 1}
        mm = re.match(r"print\((\w+)\(", code)
        if mm: b["kind"], b["name"] = "call", mm.group(1)
        elif code.strip() == "": b["kind"], b["name"] = "empty", None
        elif code.startswith("print('[{\"function\"") or code.startswith("print('no_match'"): b["kind"], b["name"] = "search", "tools__search"
        elif "is not a direct tool" in res: b["kind"], b["name"] = "friction", None
        else: b["kind"], b["name"] = "other_text", None
        if res.startswith("Execution failed"):
            b["err"] = "exception"; s = re.search(r"status code is (\d+)", res); b["http"] = s.group(1) if s else None
            if b["http"] == "401": b["err"] = "exc401"
        elif res.startswith("error:"): b["err"] = "friction" if "not a direct tool" in res else "toolerr"
        else: b["err"] = None
        if b["kind"] == "search": b["nomatch"] = (res.strip() == "no_match")
        out.append(b)
    return out
def is_setup(name): return name is not None and (name.startswith("supervisor__") or name.endswith("__login"))
rows = []
miss = 0
for r in tp:
    key = (r["model"], r["arm"], r["task"])
    folder = r["folder"]
    env = os.path.join(PKG, folder, "experiments", "outputs", os.path.basename(folder), "tasks", r["task"], "logs", "environment_io.md")
    B = parse_env(env)
    if B is None: miss += 1; continue
    cs = sorted(calls.get(key, []), key=lambda d: d["i"])
    ok = [c for c in cs if c["status"] == "ok"]
    pred = [c for c in ok if c["n_tools"] == 0]
    agent = [c for c in ok if c["n_tools"] > 0]
    d = {k: r.get(k) for k in ("model", "arm", "task", "scen", "variant", "success", "klass", "terminated", "bill", "steps", "seconds", "fresh", "cached", "completion", "reasoning", "pred_bill", "pred_n", "searches", "no_matches", "place_order", "place_order_calls", "place_order_errors", "gt_difficulty", "gt_num_apps", "gt_num_api_calls", "first_ts", "policy_stop", "n_err", "friction_calls")}
    d["folder"] = folder
    d["bill_calls_ok"] = sum(bill_row(c["prompt"], c["cached"], c["completion"]) for c in ok)
    d["n_agent_turns"] = len(agent); d["n_err_requests"] = len(cs) - len(ok)
    d["pred_reasoning"] = sum(c["reasoning"] for c in pred); d["pred_completion"] = sum(c["completion"] for c in pred)
    d["agent_reasoning"] = sum(c["reasoning"] for c in agent); d["agent_completion"] = sum(c["completion"] for c in agent)
    d["agent_prompt"] = sum(c["prompt"] for c in agent); d["agent_cached"] = sum(c["cached"] for c in agent)
    nt = [c["n_tool_calls"] for c in agent]
    d["text_only_turns"] = sum(1 for x in nt if x == 0); d["calls_per_turn"] = (sum(nt) / len(nt)) if nt else None
    d["parallel_turns"] = sum(1 for x in nt if x >= 2); d["max_calls_in_turn"] = max(nt) if nt else 0
    d["finish_length"] = sum(1 for c in agent if c["finish"] == "length")
    d["reasoning_per_turn"] = d["agent_reasoning"] / len(agent) if agent else None
    d["completion_per_turn"] = d["agent_completion"] / len(agent) if agent else None
    d["last_prompt"] = agent[-1]["prompt"] if agent else None
    calls_b = [b for b in B if b["kind"] == "call"]
    nonempty = [b for b in B if b["kind"] != "empty"]
    d["n_blocks"] = len(B); d["n_env_turns"] = max((b["turn"] for b in B), default=0)
    d["env_outputs"] = len(nonempty)
    d["err_exception"] = sum(1 for b in nonempty if b["err"] in ("exception", "exc401")); d["err_401"] = sum(1 for b in nonempty if b["err"] == "exc401")
    d["err_friction"] = sum(1 for b in nonempty if b["err"] == "friction"); d["err_toolerr"] = sum(1 for b in nonempty if b["err"] == "toolerr")
    d["err_total"] = d["err_exception"] + d["err_friction"] + d["err_toolerr"]
    d["err_share"] = d["err_total"] / len(nonempty) if nonempty else None
    d["empty_blocks"] = sum(1 for b in B if b["kind"] == "empty")
    cnt = collections.Counter(b["code"] for b in calls_b if b["name"] != "supervisor__complete_task")
    d["calls_total"] = len(calls_b); d["calls_unique"] = len(cnt)
    d["repeat_calls"] = sum(v - 1 for v in cnt.values()); d["max_identical"] = max(cnt.values(), default=0)
    seen = {}; rep_after_err = 0
    for b in calls_b:
        if b["name"] == "supervisor__complete_task": continue
        if b["code"] in seen and seen[b["code"]]: rep_after_err += 1
        seen[b["code"]] = bool(b["err"])
    d["repeat_after_error"] = rep_after_err
    byturn = collections.defaultdict(list)
    for b in B: byturn[b["turn"]].append(b)
    run = best = 0
    for t in sorted(byturn):
        if all(b["err"] for b in byturn[t]): run += 1; best = max(best, run)
        else: run = 0
    d["longest_all_error_run"] = best
    sb = [b for b in B if b["kind"] == "search"]
    d["n_search_env"] = len(sb); d["nomatch_env"] = sum(1 for b in sb if b["nomatch"])
    qs = queries(folder).get(r["task"], [])
    d["queries"] = [q["query"] for q in qs]; d["query_returned_n"] = [len(q["returned"]) for q in qs]
    d["query_words"] = (sum(len(q["query"].split()) for q in qs) / len(qs)) if qs else None
    d["search_repeat_queries"] = len(qs) - len(set(q["query"] for q in qs))
    d["search_turns"] = len({b["turn"] for b in sb})
    names = [(b["turn"], b["name"]) for b in calls_b]
    d["login_calls"] = sum(1 for t, n in names if n.endswith("__login")); d["login_apps"] = len({n for t, n in names if n.endswith("__login")})
    d["cred_calls"] = sum(1 for t, n in names if n.startswith("supervisor__") and n != "supervisor__complete_task")
    work = [b for b in calls_b if not is_setup(b["name"])]
    d["first_work_turn"] = min((b["turn"] for b in work), default=None)
    d["first_work_name"] = work[0]["name"] if work else None
    d["first_work_turn_incl_search"] = min([b["turn"] for b in work] + [b["turn"] for b in sb], default=None)
    d["first_search_turn"] = min((b["turn"] for b in sb), default=None)
    d["work_calls"] = len(work); d["setup_calls"] = len(calls_b) - len(work)
    ct = [b for b in calls_b if b["name"] == "supervisor__complete_task"]
    d["complete_called"] = bool(ct); d["complete_turn"] = ct[0]["turn"] if ct else None
    types = {}
    for t, bl in byturn.items():
        nm = [b for b in bl if b["kind"] != "empty"]
        if not nm: types[t] = "textonly"
        elif any(b["name"] == "supervisor__complete_task" for b in bl): types[t] = "complete"
        elif any(b["err"] == "friction" for b in nm): types[t] = "friction"
        elif any(b["err"] for b in nm): types[t] = "error"
        elif all(b["kind"] == "search" for b in nm): types[t] = "search"
        elif all(b["kind"] == "search" or is_setup(b["name"]) for b in nm): types[t] = "setup"
        else: types[t] = "work"
    bt = collections.defaultdict(float); aligned = 0; tc = collections.Counter()
    for k, c in enumerate(agent, 1):
        ty = types.get(k, "textonly" if c["n_tool_calls"] == 0 else "unmatched")
        tc[ty] += 1
        bt[ty] += bill_row(c["prompt"], c["cached"], c["completion"])
        if c["n_tool_calls"] > 0 and k in byturn and len(byturn[k]) == c["n_tool_calls"]: aligned += 1
    d["turn_types"] = dict(tc)
    d["bill_by_turn_type"] = dict(bt); d["bill_pred_calls"] = sum(bill_row(c["prompt"], c["cached"], c["completion"]) for c in pred)
    d["align_ok"] = aligned; d["align_n"] = sum(1 for c in agent if c["n_tool_calls"] > 0)
    rows.append(d)
with open(os.path.join(HERE, "behaviour.jsonl"), "w") as f:
    for d in rows: f.write(json.dumps(d) + "\n")
print("rows", len(rows), "missing env_io", miss)
