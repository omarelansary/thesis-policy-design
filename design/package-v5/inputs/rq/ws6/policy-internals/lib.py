"""Shared loaders for the WS6 policy-internals analyses (standard library only; run with python3 -I -B).
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/<script>.py"""
import collections, json, math, os, random, sys, pickle

ROOT = os.getcwd()
WS6 = os.path.join(ROOT, "inputs/rq/ws6")
OUT = os.path.join(WS6, "policy-internals")
R, W = 0.08, 4.0
BOOT, SEED = 2000, 20261213
HELPERS = ("tools__search", "tools__call")
SWITCH_TS = "2026-12-18T08:41:00Z"
sys.path.insert(0, OUT)


def is_core(n):
    return n.startswith("supervisor__") or n.endswith("__login") or n in HELPERS


def load_tp():
    rows = [json.loads(l) for l in open(os.path.join(WS6, "data/taskpasses.jsonl"))]
    d = {}
    for r in rows:
        d[(r["model"], r["arm"], r["task"])] = r
    return rows, d


def load_calls():
    c = collections.defaultdict(list)
    for l in open(os.path.join(WS6, "data/calls.jsonl")):
        r = json.loads(l)
        c[(r["model"], r["arm"], r["task"])].append(r)
    return c


def refbill(prompt, cached, out):
    return (prompt - cached) + R * cached + W * out


def load_events(folder, tasks):
    ev = collections.defaultdict(list)
    p = os.path.join(ROOT, folder, "events.jsonl")
    if not os.path.exists(p):
        return ev
    for l in open(p):
        e = json.loads(l)
        if e["task"] in tasks:
            ev[e["task"]].append(e)
    return ev


def load_queries(folder, tasks):
    q = collections.defaultdict(list)
    p = os.path.join(ROOT, folder, "queries.jsonl")
    if os.path.exists(p):
        for l in open(p):
            e = json.loads(l)
            if e["task"] in tasks:
                q[e["task"]] = e["searches"]
    return q


def build_traj(cache=None):
    """traj[(model,arm,task)] = {"reqs":[{prompt,cached,out,ncalls,names,all_err,n_search,ts,finish}], "pred": {prompt,cached,out} or None,
    "events": [...]}.  Request j (1-based, agent requests only) corresponds to events step j+1.  all_err: every tool call of the request
    returned an error flag (the harness's err_requests signal); ncalls=0 means text-only."""
    cache = cache or "/tmp/claude-1000/s/323883559803/scratchpad/traj.pkl"
    if os.path.exists(cache):
        return pickle.load(open(cache, "rb"))
    rows, tp = load_tp()
    calls = load_calls()
    byfolder = collections.defaultdict(set)
    for r in rows:
        byfolder[r["folder"]].add(r["task"])
    traj = {}
    misalign = 0
    evcache = {}
    for r in rows:
        k = (r["model"], r["arm"], r["task"])
        f = r["folder"]
        if f not in evcache:
            evcache.clear()
            evcache[f] = load_events(f, byfolder[f])
        ev = evcache[f][r["task"]]
        calls_by_step = collections.defaultdict(list)
        res_by_step = collections.defaultdict(list)
        for e in ev:
            if e["type"] == "call":
                calls_by_step[e["step"]].append(e)
            elif e["type"] == "result":
                res_by_step[e["step"]].append(e)
        ok = [c for c in calls[k] if c["status"] == "ok"]
        pred = None
        if r["pred_n"] and ok and ok[0]["n_tools"] == 0:
            pred = {"prompt": ok[0]["prompt"], "cached": ok[0]["cached"], "out": ok[0]["completion"]}
            ok = ok[1:]
        reqs = []
        for j, c in enumerate(ok, start=1):
            ce = calls_by_step.get(j + 1, [])
            re_ = res_by_step.get(j + 1, [])
            names = [e["name"] for e in ce]
            if names != list(c["tool_calls"]):
                misalign += 1
            n = len(ce)
            all_err = bool(n) and len(re_) >= 1 and all(e.get("error") for e in re_)
            reqs.append({"prompt": c["prompt"], "cached": c["cached"], "out": c["completion"], "ncalls": n, "names": names, "all_err": all_err,
                         "n_search": sum(1 for e in ce if e["name"] == "tools__search"), "ts": c["ts"], "finish": c["finish"]})
        traj[k] = {"reqs": reqs, "pred": pred, "events": ev}
    traj["_misalign"] = misalign
    pickle.dump(traj, open(cache, "wb"))
    return traj


# ---------------------------------------------------------------- statistics (scenario-clustered)
def scen_of(task):
    return task.split("_")[0]


def clusters(keys, scen):
    c = collections.defaultdict(list)
    for k in keys:
        c[scen(k)].append(k)
    return c


def boot_stat(keys, scen, stat, B=BOOT, seed=SEED):
    """percentile bootstrap over scenarios of stat(list_of_keys) -> (est, lo, hi)."""
    sc = clusters(keys, scen)
    cl = sorted(sc)
    est = stat(list(keys))
    rnd = random.Random(seed)
    bs = []
    for _ in range(B):
        ks = [k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]
        v = stat(ks)
        if v == v:
            bs.append(v)
    bs.sort()
    if not bs:
        return est, float("nan"), float("nan")
    return est, bs[int(0.025 * len(bs))], bs[max(0, int(0.975 * len(bs)) - 1)]


def ratio(A, B, keys):
    b = sum(B[k] for k in keys)
    return sum(A[k] for k in keys) / b if b else float("nan")


def boot_ratio(A, B, keys, scen=scen_of, **kw):
    return boot_stat(keys, scen, lambda ks: ratio(A, B, ks), **kw)


def fmt(t, d=3):
    e, lo, hi = t
    return "%.*f (%.*f to %.*f)" % (d, e, d, lo, d, hi)
