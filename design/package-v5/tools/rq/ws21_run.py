#!/usr/bin/env python3
"""WS21, the final test: default agent, version 3 and version 5 on held-out parts 2 and 3 (protocol: inputs/rq/ws21/PROTOCOL-2026-12-27.md; AUTH-111). Harness tools/v5_policy_final.py.
  ws21_run.py plan          task file, memory, plans, phase files, frozen hashes (offline; reads task ids and the tools of stored version 0 sessions, no task text, no grade; refuses to overwrite)
  ws21_run.py check         every frozen file unchanged? (offline)
  ws21_run.py run MODEL     dsflash | glmflash | gptoss; resumable; start from the repository root"""
import collections, glob, hashlib, json, os, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws21"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws21"
import ws13_run as R
ARMS, MT, CEIL = ["a1", "m3_rabk", "m5_rabk"], ("dsflash", "glmflash", "gptoss"), 40000
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def memory(first):
    """The rule of ws15_memory.py on the first tasks of parts 2 and 3."""
    import ws15_memory as M
    for mt, (m, arm) in M.V0.items():
        src = collections.defaultdict(list); mem = {}
        for d in sorted(glob.glob(str(M.RUNS / f"sc{m}-c1-{arm}-p1-c*"))):
            if not re.search(rf"-{arm}-p1-c\d+", d) or not os.path.exists(d + "/stats.json"): continue
            for t, r in json.load(open(d + "/stats.json"))["tasks"].items():
                if t in first and r.get("exception") != "Stop": src[t].append((d, r["terminated"]))
        for t in first:
            if src[t] and src[t][-1][1] == "completed_called":
                L = M.tools(src[t][-1][0], t)
                if L: mem.update({t[:-1] + v: {"tools": L, "source": t} for v in "23"})
        (W / f"plans/mem-{mt}.json").write_text(json.dumps(mem, indent=1)); print(mt, "stored first sessions", sum(bool(src[t]) for t in first), "of", len(first), "| later tasks with memory", len(mem), "of", 2 * len(first))


def plan():
    if list((W / "plans").glob("*")): sys.exit("plans exist; nothing was changed")
    ids = [t for i in (2, 3) for t in json.load(open(PK / f"inputs/rq/ws15/plans/heldout-part{i}.json"))["tasks"]]; one = set(json.load(open(PK / "inputs/rq/ws15/plans/heldout-part1.json"))["tasks"]); assert len(ids) == len(set(ids)) == 276 and not one & set(ids)
    f = W / "plans/heldout-parts23.json"; f.write_text(json.dumps({"note": "WS21 final test: held-out parts 2 and 3, whole kinds, order of ws15_split.py", "tasks": ids})); H = sha(f); (W / "plans/part1.sha256").write_text(H + "\n"); memory({t for t in ids if t.endswith("_1")})
    for mt in MT:
        q, ph = (json.load(open(PK / f"inputs/rq/ws15/plans/{x}ws15-{mt}.json")) for x in ("", "phase-")); pf = f"{REL}/plans/phase-ws21-{mt}.json"; v = ["--history-file", "design/package-v5/inputs/rq/train-history-v0.json", "--policy-mode", "v0", "--mem-file", f"{REL}/plans/mem-{mt}.json"]
        ph.update(NOTE="WS21 final test on held-out parts 2 and 3 (AUTH-111, INT-T-238); placed by the lead", auth="AUTH-111", expires="2026-12-31", split="test_challenge", task_file_sha256=H, arms=ARMS, request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}"); (W / f"plans/phase-ws21-{mt}.json").write_text(json.dumps(ph, indent=1))
        q.update(name=f"ws21-{mt}", split="test_challenge", task_file=f"{REL}/plans/heldout-parts23.json", task_file_sha256=H, runs_root="design/package-v5/inputs/pilot/local/runs-ws21", phase_label="f1", arms=ARMS, chunk=3, passes=1, arm_args={"a1": [], "m3_rabk": v, "m5_rabk": v}, est_requests_per_task={mt: {a: 18 for a in ARMS}}, models={mt: {**q["models"][mt], "phase_file": pf, "ceiling": CEIL, "processes": 3}})
        (W / f"plans/ws21-{mt}.json").write_text(json.dumps(q, indent=1))
    F = list(json.load(open(PK / "inputs/rq/ws20/FROZEN-V5.json"))["sha256"]) + ["tools/v5_policy_final.py"] + [f"tools/rq/{x}.py" for x in ("run_hooks", "run_launch", "run_drive", "run_split", "ws8_memory", "policy_waste_guard", "policy_exposure", "policy_config", "policy_control", "ws13_run")] + ["inputs/rq/train-history-v0.json"] + sorted(str(p.relative_to(PK)) for p in (W / "plans").glob("*"))
    (W / "FROZEN-FINAL.json").write_text(json.dumps({"note": "All programs and inputs of the final test, fixed before the first request (WD-239).", "sha256": {x: sha(PK / x) for x in dict.fromkeys(F)}}, indent=1)); print(len(ids), "tasks,", len(ids) * 9, "runs")


def check():
    bad = [f for f, h in json.load(open(W / "FROZEN-FINAL.json"))["sha256"].items() if sha(PK / f) != h] + [f for f, h in json.load(open(PK / "inputs/rq/ws20/FROZEN-V5.json"))["sha256"].items() if sha(PK / f) != h]
    if bad: sys.exit(f"frozen files differ: {bad}; nothing was run")


def launch(argv):
    check(); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_final.py"'), "run_launch(final)", "exec"), g); g["main"](argv)


def run(mt):
    check(); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; assert s.count('"ws13_run.py"') == 1 and s.count(b) == 1
    g = {**vars(R), "W": W, "HERE": HERE}; exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws21_run.py"').replace(b, '[D.load_plan(W / f"plans/ws21-{mt}.json")]'), "ws13_run.run(final)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan()
    elif c[0] == "check": check(); print("all frozen files unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in MT: run(c[1])
    else: sys.exit(__doc__)
