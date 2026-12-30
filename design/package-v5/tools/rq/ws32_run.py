#!/usr/bin/env python3
"""WS32, the early choice with programs switched on and off, practice tasks (protocol: inputs/rq/ws32/PROTOCOL-2026-12-30.md; AUTH-129). Harness tools/v5_policy_ws32.py.
  ws32_run.py plan STAGE | check STAGE | trial MODEL | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws32"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws32"
import ws13_run as R
MT, RUNS, ARMS = ("dsflash", "glmflash", "gptoss"), {"trial": "runs-ws32-trial", "main": "runs-ws32"}, {"trial": ["m6_noexp"], "main": ["m6_tool", "m6_noexp"]}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); FILES = ["tools/v5_policy_ws32.py", "tools/v5_policy_code.py", "tools/rq/policy_modules_code.py", "tools/v5_policy.py", "tools/v5_policy_v5.py", "tools/rq/policy_modules_v5.py", "tools/rq/run_hooks.py", "tools/rq/ws32_analyze.py", "tools/rq/ws32_stop.py", "inputs/rq/ws32/stop-limit.json", "inputs/rq/ws32/PROTOCOL-2026-12-30.md"]


def plan(st):
    P, O = W / f"plans-{st}", PK / f"inputs/rq/ws24/plans-{st}"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    P.mkdir(parents=True); n = 0
    for s in ("dev", "train"):
        if not (O / f"tasks-{s}.json").exists(): continue
        old = json.load(open(O / f"tasks-{s}.json"))["tasks"]
        T = old if st == "trial" else [t[:-1] + v for t in json.load(open(PK / f"inputs/rq/ws8/plans/tasks-{s}-source.json"))["tasks"] if t[:-2] not in {x[:-2] for x in old} for v in "123"]
        f = P / f"tasks-{s}.json"; f.write_text(json.dumps({"note": f"WS32 {st}: practice tasks not among the 30 of WS24 and WS31" if st == "main" else "WS32 trial", "tasks": T})); H = sha(f); n += len(T)
        for mt in MT:
            ph, q = json.load(open(O / f"phase-{mt}-{s}.json")), json.load(open(O / f"{mt}-{s}.json")); v = q["arm_args"]["m6_tool"]
            ph.update(NOTE=f"WS32 {st} (AUTH-129, INT-T-269); placed by the lead", auth="AUTH-129", expires="2027-01-31", split=s, task_file_sha256=H, arms=sorted({*ARMS[st], "m5_rabk"}), phase_dir=f"{REL}/live/phase-{st}-{mt}"); (P / f"phase-{mt}-{s}.json").write_text(json.dumps(ph, indent=1))
            q.update(name=f"ws32-{st}-{mt}-{s}", task_file=f"{REL}/plans-{st}/tasks-{s}.json", task_file_sha256=H, runs_root=f"design/package-v5/inputs/pilot/local/{RUNS[st]}", arms=ARMS[st], arm_args={a: v for a in ARMS[st]}, est_requests_per_task={mt: {a: 14 for a in ARMS[st]}})
            q["models"][mt].update(phase_file=f"{REL}/plans-{st}/phase-{mt}-{s}.json", processes=2); (P / f"{mt}-{s}.json").write_text(json.dumps(q, indent=1))
    (W / f"FROZEN-{st}.json").write_text(json.dumps({x: sha(PK / x) for x in FILES + sorted(str(p.relative_to(PK)) for p in P.glob("*"))}, indent=1)); print(st, n, "tasks,", n * len(ARMS[st]) * 3, "runs")


def check(st):
    bad = [f for f, h in json.load(open(W / f"FROZEN-{st}.json")).items() if sha(PK / f) != h]
    if bad: sys.exit(f"files differ from the plan: {bad}; nothing was run")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws32.py"'), "run_launch(ws32)", "exec"), g); g["main"](argv)


def run(st, mt):
    check(st); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    g = {**vars(R), "HERE": HERE, "PLANS": [W / f"plans-{st}/{mt}-{x}.json" for x in ("dev", "train") if (W / f"plans-{st}/{mt}-{x}.json").exists()], "PHASE": W / f"live/phase-{st}-{mt}"}
    exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws32_run.py"').replace(b, "[D.load_plan(f) for f in PLANS]").replace(ph, "PHASE"), "ws13_run.run(ws32)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]; st = {"trial": "trial", "run": "main"}
    if c[0] == "plan": plan(c[1])
    elif c[0] == "check": check(c[1]); print("unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] in st and c[1] in MT: run(st[c[0]], c[1])
    else: sys.exit(__doc__)
