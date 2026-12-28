#!/usr/bin/env python3
"""WS25, the second test with six agents (protocol: inputs/rq/ws25/PROTOCOL-2026-12-28.md; AUTH-118). Harness tools/v5_policy_ws25.py; task files of WS23, unchanged.
  ws25_run.py plan | check | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root
First the first task of all 56 kinds; then each policy's reused lists from its own first sessions; then the two later tasks."""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W, OLD = PK / "inputs/rq/ws25", PK / "inputs/rq/ws23"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws25"
import ws13_run as R
ARMS, MT, M, RUNS = ["a1", "m5_rabk", "m6_tool", "m5_noexp", "ca", "k0"], ("dsflash", "glmflash", "gptoss"), {"dsflash": "ds", "glmflash": "gl", "gptoss": "gp"}, "runs-ws25"; OWN = {"m5_rabk": "", "m6_tool": "-m6"}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def plan():
    P = W / "plans"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    P.mkdir(parents=True); (P / "mem-empty.json").write_text("{}\n"); F = json.load(open(OLD / "FROZEN.json"))["sha256"]; bad = [f for f, h in F.items() if sha(PK / f) != h]; assert not bad, bad
    for part in ("first", "later"):
        for mt in MT:
            q, ph = (json.load(open(OLD / f"plans/test-{part}/{x}{mt}.json")) for x in ("", "phase-")); pf = f"{REL}/plans/phase-{part}-{mt}.json"; v = lambda mem: ["--history-file", "design/package-v5/inputs/rq/train-history-v0.json", "--policy-mode", "v0", "--mem-file", mem]; empty = f"{REL}/plans/mem-empty.json"
            ph.update(NOTE="WS25 (AUTH-118, INT-T-249); placed by the lead", auth="AUTH-118", arms=ARMS, phase_dir=f"{REL}/live/phase-{mt}"); (P / f"phase-{part}-{mt}.json").write_text(json.dumps(ph, indent=1)); q["models"][mt]["phase_file"] = pf
            q.update(name=f"ws25-{part}-{mt}", runs_root=f"design/package-v5/inputs/pilot/local/{RUNS}", arms=ARMS, est_requests_per_task={mt: {a: 18 for a in ARMS}}, arm_args={"a1": [], "ca": [], "k0": [], "m5_noexp": v(empty), **{a: v(empty if part == "first" else f"{REL}/live/mem-{mt}{x}.json") for a, x in OWN.items()}}); (P / f"{part}-{mt}.json").write_text(json.dumps(q, indent=1))
    N = [*F, "tools/v5_policy_ws25.py", "tools/v5_policy_code.py", "tools/rq/policy_modules_code.py", "inputs/rq/ws18/plans/stop-tools.json", "tools/rq/ws25_run.py", "tools/rq/ws25_analyze.py", "tools/rq/ws23_analyze.py", "inputs/rq/ws25/PROTOCOL-2026-12-28.md"] + sorted(str(p.relative_to(PK)) for p in P.glob("*"))
    (W / "FROZEN.json").write_text(json.dumps({"note": "All programs and inputs of the second test with six agents, fixed before its first request.", "sha256": {x: sha(PK / x) for x in dict.fromkeys(N)}}, indent=1)); print(168 * len(ARMS) * len(MT), "runs;", len(set(N)), "frozen files")


def check():
    bad = [f for f, h in json.load(open(W / "FROZEN.json"))["sha256"].items() if sha(PK / f) != h]
    if bad: sys.exit(f"frozen files differ: {bad}; nothing was run")


def launch(argv):
    check(); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws25.py"'), "run_launch(ws25)", "exec"), g); g["main"](argv)


def tools(d):
    """ws23_memory.tools, word for word the same rule and order; tools that worked inside a program count too, at the step of that program."""
    import collections, ws8_memory as M8
    C, E, I, at, out = collections.defaultdict(list), collections.defaultdict(list), collections.defaultdict(list), {}, collections.defaultdict(list)
    for l in open(f"{d}/events.jsonl"):
        x = json.loads(l); t = x.get("task")
        if x.get("type") == "call": at[t] = (t, x["step"]); C[at[t]].append((x.get("route"), x.get("inner") or x["name"]))
        elif x.get("type") == "result": E[t, x["step"]].append(x["error"])
        elif x.get("type") == "program" and t in at: I[at[t]] += [n for n, how in x["calls"] if how == "ok"]
    for (t, s), c in C.items():
        for n in [n for (r, n), bad in zip(c, E.get((t, s), [])) if not bad and r in ("run", "gather", "declared")] + I[t, s]:
            if "__" in n and not n.startswith("tools__") and not M8.core(n) and n not in out[t]: out[t].append(n)
    return out


def memory(mt, arm):
    """Only sessions that ended by their own completion; no grade is read."""
    import ws23_memory as X
    out = W / f"live/mem-{mt}{OWN[arm]}.json"; first = json.load(open(OLD / "plans/test-first/tasks.json"))["tasks"]; src = {}
    if out.exists(): return
    for d in sorted((PK / "inputs/pilot/local" / RUNS).glob(f"sc{M[mt]}-g1-{arm}-p1-c*")):
        if not (d / "stats.json").exists(): continue
        L = (tools if arm == "m6_tool" else X.tools)(d)
        for t, r in json.load(open(d / "stats.json"))["tasks"].items():
            if r.get("exception") != "Stop": assert t not in src; src[t] = (r["terminated"], L.get(t, []))
    assert set(src) == set(first), "first sessions missing"
    mem = {t[:-1] + v: {"tools": src[t][1], "source": t} for t in first for v in "23" if src[t][0] == "completed_called" and src[t][1]}
    out.write_text(json.dumps(mem, indent=1)); print(f"[{mt}] {arm}: later tasks with a reused list: {len(mem)} of {2 * len(first)}; sha256 {sha(out)}", flush=True)


def run(mt):
    import run_drive as D
    check(); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    for part in ("first", "later"):
        if part == "later": [memory(mt, a) for a in OWN]
        f = W / f"plans/{part}-{mt}.json"; g = {**vars(R), "W": W, "HERE": HERE, "PLAN": f, "PHASE": W / f"live/phase-{mt}"}
        exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws25_run.py"').replace(b, "[D.load_plan(PLAN)]").replace(ph, "PHASE"), "ws13_run.run(ws25)", "exec"), g); g["run"](mt); p = D.load_plan(f)
        if any(set(u["ids"]) - D.done_all(p, u["tag"]) for u in D.units(p, mt)): sys.exit(f"[{mt}] {part}: not complete, stopped before the next part")


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan()
    elif c[0] == "check": check(); print("all frozen files unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in MT: run(c[1])
    else: sys.exit(__doc__)
