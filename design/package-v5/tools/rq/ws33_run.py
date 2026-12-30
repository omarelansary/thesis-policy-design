#!/usr/bin/env python3
"""WS33, ODFuse and version 6 with the step rule on the 108 practice tasks of WS32 (protocol: inputs/rq/ws33/PROTOCOL-2026-12-30.md; AUTH-131). Harness tools/v5_policy_v6.py, unchanged since WS31.
  ws33_run.py plan main | check main | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws33"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws33"
import ws13_run as R
MT, ARMS = ("dsflash", "glmflash", "gptoss"), ["ca_odf", "m7_step"]
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); FILES = ["tools/v5_policy_v6.py", "tools/rq/policy_modules_lean.py", "tools/v5_policy_code.py", "tools/rq/policy_modules_code.py", "tools/v5_policy.py", "tools/v5_policy_v5.py", "tools/rq/policy_modules_v5.py", "tools/rq/run_hooks.py", "tools/rq/ws33_analyze.py", "inputs/rq/ws33/PROTOCOL-2026-12-30.md"]


def plan(st):
    old = json.load(open(PK / "inputs/rq/ws31/FROZEN-main.json")); bad = [f for f in FILES[:7] if old[f] != sha(PK / f)]
    if bad: sys.exit(f"an agent has changed since WS31: {bad}")
    P, O = W / f"plans-{st}", PK / "inputs/rq/ws32/plans-main"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    P.mkdir(parents=True); n = 0
    for s in ("dev", "train"):
        T = json.load(open(O / f"tasks-{s}.json"))["tasks"]; f = P / f"tasks-{s}.json"; f.write_text((O / f"tasks-{s}.json").read_text()); H = sha(f); n += len(T)
        for mt in MT:
            ph, q = json.load(open(O / f"phase-{mt}-{s}.json")), json.load(open(O / f"{mt}-{s}.json")); v = q["arm_args"]["m6_tool"]
            ph.update(NOTE=f"WS33 {st} (AUTH-131, INT-T-271); placed by the lead", auth="AUTH-131", expires="2027-01-31", split=s, task_file_sha256=H, arms=sorted({*ARMS, "m5_rabk", "ca"}), phase_dir=f"{REL}/live/phase-{st}-{mt}"); (P / f"phase-{mt}-{s}.json").write_text(json.dumps(ph, indent=1))
            q.update(name=f"ws33-{st}-{mt}-{s}", task_file=f"{REL}/plans-{st}/tasks-{s}.json", task_file_sha256=H, runs_root="design/package-v5/inputs/pilot/local/runs-ws33", arms=ARMS, arm_args={"ca_odf": [], "m7_step": v}, est_requests_per_task={mt: {a: 14 for a in ARMS}})
            q["models"][mt]["phase_file"] = f"{REL}/plans-{st}/phase-{mt}-{s}.json"; (P / f"{mt}-{s}.json").write_text(json.dumps(q, indent=1))
    (W / f"FROZEN-{st}.json").write_text(json.dumps({x: sha(PK / x) for x in FILES + sorted(str(p.relative_to(PK)) for p in P.glob("*"))}, indent=1)); print(st, n, "tasks,", n * len(ARMS) * 3, "runs")


def check(st):
    bad = [f for f, h in json.load(open(W / f"FROZEN-{st}.json")).items() if sha(PK / f) != h]
    if bad: sys.exit(f"files differ from the plan: {bad}; nothing was run")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v6.py"'), "run_launch(ws33)", "exec"), g); g["main"](argv)


def run(st, mt):
    check(st); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    g = {**vars(R), "HERE": HERE, "PLANS": [W / f"plans-{st}/{mt}-{x}.json" for x in ("dev", "train")], "PHASE": W / f"live/phase-{st}-{mt}"}
    exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws33_run.py"').replace(b, "[D.load_plan(f) for f in PLANS]").replace(ph, "PHASE"), "ws13_run.run(ws33)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan("main")
    elif c[0] == "check": check("main"); print("unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in MT: run("main", c[1])
    else: sys.exit(__doc__)
