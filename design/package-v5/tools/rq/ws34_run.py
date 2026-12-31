#!/usr/bin/env python3
"""WS34, version 6 and ODFuse once on the 168 tasks of the second test (protocol: inputs/rq/ws34/PROTOCOL-2026-12-31.md; AUTH-132). Harness tools/v5_policy_ws34.py; task files of WS23, plans made from those of WS25. Made from ws28_test.py.
  ws34_run.py plan | check | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root
First the first task of all 56 kinds; then version 6's reused lists from its own first sessions; then the two later tasks."""
import json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import ws25_run as X
R, PK, HERE, W, REL = X.R, X.PK, X.HERE, X.PK / "inputs/rq/ws34", "design/package-v5/inputs/rq/ws34"; ARMS, RUNS, P, FZ = ["m7_step", "ca_odf"], "runs-ws34", W / "plans", W / "FROZEN.json"
PACE = {"dsflash": (120, 60000), "glmflash": (60, 9000), "gptoss": (60, 10800)}      # requests and output tokens per minute, as for Executor on 30 December; 30% below the limits the server reports


def plan():
    if P.exists() or FZ.exists(): sys.exit("plans exist; nothing was changed")
    old = json.load(open(PK / "inputs/rq/ws33/FROZEN-main.json")); bad = [f for f, h in old.items() if f.startswith("tools/") and X.sha(PK / f) != h]
    if bad: sys.exit(f"an agent has changed since the practice runs: {bad}")
    P.mkdir(); (P / "mem-empty.json").write_text("{}\n")
    for part in ("first", "later"):
        for mt in X.MT:
            q, ph = (json.load(open(X.W / f"plans/{x}{part}-{mt}.json")) for x in ("", "phase-")); mem = f"{REL}/plans/mem-empty.json" if part == "first" else f"{REL}/live/mem-{mt}.json"
            ph.update(NOTE="WS34 (AUTH-132, INT-T-272); placed by the lead", auth="AUTH-132", arms=["ca", "ca_odf", "m5_rabk", "m7_step"], phase_dir=f"{REL}/live/phase-{mt}"); ph["max_requests_per_min"], ph["out_tokens_per_min"] = PACE[mt]
            v = q["arm_args"]["m6_tool"]; assert v[-2] == "--mem-file" and "--loo-history" not in v; q["models"][mt].update(phase_file=f"{REL}/plans/phase-{part}-{mt}.json", processes=4, min_interval=2)
            q.update(name=f"ws34-{part}-{mt}", runs_root=f"design/package-v5/inputs/pilot/local/{RUNS}", arms=ARMS, arm_args={"ca_odf": [], "m7_step": [*v[:-1], mem]}, est_requests_per_task={mt: {a: 18 for a in ARMS}})
            (P / f"phase-{part}-{mt}.json").write_text(json.dumps(ph, indent=1)); (P / f"{part}-{mt}.json").write_text(json.dumps(q, indent=1))
    N = [*json.load(open(X.W / "FROZEN.json"))["sha256"], "tools/v5_policy_v6.py", "tools/rq/policy_modules_lean.py", "tools/v5_policy_ws34.py", "tools/rq/ws34_run.py", "tools/rq/ws34_analyze.py", "tools/rq/ws31_analyze.py", "inputs/rq/ws34/PROTOCOL-2026-12-31.md"] + sorted(str(p.relative_to(PK)) for p in P.glob("*"))
    FZ.write_text(json.dumps({x: X.sha(PK / x) for x in dict.fromkeys(N)}, indent=1)); print(168 * 3 * len(ARMS), "runs;", len(set(N)), "frozen files")


def check():
    bad = [f for f, h in json.load(open(FZ)).items() if X.sha(PK / f) != h]
    if bad: sys.exit(f"frozen files differ: {bad}; nothing was run")


def launch(argv):
    check(); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws34.py"'), "run_launch(ws34)", "exec"), g); g["main"](argv)


def lists(dirs, first, tools=X.tools):
    """ws25_run.memory, word for word the same rule: only sessions that ended by their own completion; no grade is read."""
    src = {}
    for d in dirs:
        if not (d / "stats.json").exists(): continue
        L = tools(d)
        for t, r in json.load(open(d / "stats.json"))["tasks"].items():
            if r.get("exception") != "Stop": assert t not in src; src[t] = (r["terminated"], L.get(t, []))
    assert set(src) == set(first), "first sessions missing"
    return {t[:-1] + v: {"tools": src[t][1], "source": t} for t in first for v in "23" if src[t][0] == "completed_called" and src[t][1]}


def memory(mt):
    out = W / f"live/mem-{mt}.json"
    if out.exists(): return
    first = json.load(open(X.OLD / "plans/test-first/tasks.json"))["tasks"]; mem = lists(sorted((PK / "inputs/pilot/local" / RUNS).glob(f"sc{X.M[mt]}-g1-m7_step-p1-c*")), first)
    out.write_text(json.dumps(mem, indent=1)); print(f"[{mt}] m7_step: later tasks with a reused list: {len(mem)} of {2 * len(first)}; sha256 {X.sha(out)}", flush=True)


def run(mt):
    import run_drive as D
    check(); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    for part in ("first", "later"):
        if part == "later": memory(mt)
        f = P / f"{part}-{mt}.json"; g = {**vars(R), "W": W, "HERE": HERE, "PLAN": f, "PHASE": W / f"live/phase-{mt}"}
        exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws34_run.py"').replace(b, "[D.load_plan(PLAN)]").replace(ph, "PHASE"), "ws13_run.run(ws34)", "exec"), g); g["run"](mt); p = D.load_plan(f)
        if any(set(u["ids"]) - D.done_all(p, u["tag"]) for u in D.units(p, mt)): sys.exit(f"[{mt}] {part}: not complete, stopped before the next part")


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan()
    elif c[0] == "check": check(); print("all frozen files unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in X.MT: run(c[1])
    else: sys.exit(__doc__)
