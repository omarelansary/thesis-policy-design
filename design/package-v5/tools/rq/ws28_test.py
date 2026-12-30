#!/usr/bin/env python3
"""WS28, the real Executor on the 168 tasks of the second test (protocol: inputs/rq/ws28/PROTOCOL-TEST-2026-12-30.md; AUTH-123). Harness tools/v5_policy_ws28t.py; task files of WS23, plans made from those of WS25. Made from ws27_test.py.
  ws28_test.py plan | check | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root. Refuses until all runs of the second test are finished."""
import glob, json, sys
import pathlib; sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import ws25_run as X
R, PK, HERE, W, REL = X.R, X.PK, X.HERE, X.PK / "inputs/rq/ws28/test", "design/package-v5/inputs/rq/ws28/test"; ARM, RUNS = "a1_execsearch", "runs-ws28-test"; P, FZ = W / "plans-test", W / "FROZEN-test.json"; PROC = {"dsflash": 3, "glmflash": 2, "gptoss": 3}; PACE = {"dsflash": (120, 60000), "glmflash": (60, 9000), "gptoss": (60, 10800)}      # requests and output tokens per minute; the harness keeps 30% below the limits the server reports


def plan():
    if P.exists() or FZ.exists(): sys.exit("plans exist; nothing was changed")
    P.mkdir()
    for part in ("first", "later"):
        for mt in X.MT:
            q, ph = (json.load(open(X.W / f"plans/{x}{part}-{mt}.json")) for x in ("", "phase-")); pf = f"{REL}/plans-test/phase-{part}-{mt}.json"
            ph.update(NOTE="WS28 test (AUTH-123, INT-T-260); placed by the lead", auth="AUTH-123", arms=["a1", ARM], phase_dir=f"{REL}/live/phase-test-{mt}"); q["models"][mt].update(phase_file=pf, processes=PROC[mt], min_interval=2); ph["max_requests_per_min"], ph["out_tokens_per_min"] = PACE[mt]
            q.update(name=f"ws28-{part}-{mt}", runs_root=f"design/package-v5/inputs/pilot/local/{RUNS}", arms=[ARM], arm_args={ARM: []}, est_requests_per_task={mt: {ARM: 18}})
            (P / f"phase-{part}-{mt}.json").write_text(json.dumps(ph, indent=1)); (P / f"{part}-{mt}.json").write_text(json.dumps(q, indent=1))
    N = [*json.load(open(X.W / "FROZEN.json"))["sha256"], "tools/v5_policy_ws28.py", "tools/v5_policy_ws28t.py", "tools/rq/executor_link.py", "tools/rq/executor_lessons.py", "inputs/rq/ws28/lookups.json", "tools/rq/ws28_test.py", "tools/rq/ws28_test_analyze.py", "inputs/rq/ws28/PROTOCOL-TEST-2026-12-30.md"] + sorted(str(p.relative_to(PK)) for p in P.glob("*"))
    FZ.write_text(json.dumps({x: X.sha(PK / x) for x in dict.fromkeys(N)}, indent=1)); print(168 * 3, "runs;", len(set(N)), "frozen files")


def check():
    bad = [f for f, h in json.load(open(FZ)).items() if X.sha(PK / f) != h]
    if bad: sys.exit(f"frozen files differ: {bad}; nothing was run")


def launch(argv):
    check(); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws28t.py"'), "run_launch(ws28 test)", "exec"), g); g["main"](argv)


def finished():
    """Tasks of the second test that are finished, all models; counts only."""
    n = set()
    for f in glob.glob(str(PK / "inputs/pilot/local/runs-ws25/sc*/stats.json")):
        d = f.split("/")[-2]; n |= {(d[2:4], d.split("-")[2], t) for t, r in json.load(open(f))["tasks"].items() if r.get("exception") != "Stop"}
    return len(n)


def run(mt):
    import run_drive as D
    check(); n = finished()
    if n != 3024: sys.exit(f"the second test is not finished ({n} of 3024); nothing was run")
    s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    for part in ("first", "later"):
        f = P / f"{part}-{mt}.json"; g = {**vars(R), "W": W, "HERE": HERE, "PLAN": f, "PHASE": W / f"live/phase-test-{mt}"}
        exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws28_test.py"').replace(b, "[D.load_plan(PLAN)]").replace(ph, "PHASE"), "ws13_run.run(ws28 test)", "exec"), g); g["run"](mt); p = D.load_plan(f)
        if any(set(u["ids"]) - D.done_all(p, u["tag"]) for u in D.units(p, mt)): sys.exit(f"[{mt}] {part}: not complete, stopped before the next part")


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan()
    elif c[0] == "check": check(); print("all frozen files unchanged; finished runs of the second test:", finished())
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in X.MT: run(c[1])
    else: sys.exit(__doc__)
