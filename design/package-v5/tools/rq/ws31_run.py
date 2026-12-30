#!/usr/bin/env python3
"""WS31, version 6 and ODFuse on practice tasks (protocol: inputs/rq/ws31/PROTOCOL-2026-12-30.md; AUTH-128). Harness tools/v5_policy_v6.py.
  ws31_run.py plan STAGE | check STAGE | trial MODEL | trial2 MODEL (version 6 after its repair) | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws31"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws31"
import ws13_run as R
MT, RUNS = ("dsflash", "glmflash", "gptoss"), {"trial": "runs-ws31-trial", "trial2": "runs-ws31-trial2", "main": "runs-ws31"}; ALL = ["ca_odf", "m7_lean", "m7_step"]
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); FILES = ["tools/v5_policy_v6.py", "tools/rq/policy_modules_lean.py", "tools/v5_policy_code.py", "tools/rq/policy_modules_code.py", "tools/v5_policy.py", "tools/v5_policy_v5.py", "tools/rq/policy_modules_v5.py"]


def plan(st):
    P = W / f"plans-{st}"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    ARMS = ALL[1:] if st == "trial2" else ALL; O = PK / f"inputs/rq/ws24/plans-{st[:5].rstrip(chr(50))}"; P.mkdir(parents=True); T = {s: json.load(open(O / f"tasks-{s}.json"))["tasks"] for s in ("dev", "train") if (O / f"tasks-{s}.json").exists()}
    for s in T:
        f = P / f"tasks-{s}.json"; f.write_text((O / f"tasks-{s}.json").read_text()); H = sha(f)
        for mt in MT:
            ph, q = json.load(open(O / f"phase-{mt}-{s}.json")), json.load(open(O / f"{mt}-{s}.json")); v = q["arm_args"]["m6_tool"]
            ph.update(NOTE=f"WS31 {st} (AUTH-128, INT-T-268); placed by the lead", auth="AUTH-128", expires="2027-01-31", split=s, task_file_sha256=H, arms=sorted({*ARMS, "m5_rabk", "ca"}), phase_dir=f"{REL}/live/phase-{st}-{mt}"); (P / f"phase-{mt}-{s}.json").write_text(json.dumps(ph, indent=1))
            q.update(name=f"ws31-{st}-{mt}-{s}", task_file=f"{REL}/plans-{st}/tasks-{s}.json", task_file_sha256=H, runs_root=f"design/package-v5/inputs/pilot/local/{RUNS[st]}", arms=ARMS, arm_args={"ca_odf": [], "m7_lean": v, "m7_step": v}, est_requests_per_task={mt: {a: 14 for a in ARMS}}); q["models"][mt]["phase_file"] = f"{REL}/plans-{st}/phase-{mt}-{s}.json"; (P / f"{mt}-{s}.json").write_text(json.dumps(q, indent=1))
    (W / f"FROZEN-{st}.json").write_text(json.dumps({x: sha(PK / x) for x in FILES + sorted(str(p.relative_to(PK)) for p in P.glob("*"))}, indent=1)); print(st, {s: len(T[s]) for s in T}, "tasks,", sum(map(len, T.values())) * len(ARMS) * 3, "runs")


def check(st):
    bad = [f for f, h in json.load(open(W / f"FROZEN-{st}.json")).items() if sha(PK / f) != h]
    if bad: sys.exit(f"files differ from the plan: {bad}; nothing was run")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v6.py"'), "run_launch(ws31)", "exec"), g); g["main"](argv)


def run(st, mt):
    check(st); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    g = {**vars(R), "HERE": HERE, "PLANS": [W / f"plans-{st}/{mt}-{x}.json" for x in ("dev", "train") if (W / f"plans-{st}/{mt}-{x}.json").exists()], "PHASE": W / f"live/phase-{st}-{mt}"}
    exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws31_run.py"').replace(b, "[D.load_plan(f) for f in PLANS]").replace(ph, "PHASE"), "ws13_run.run(ws31)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]; st = {"trial": "trial", "trial2": "trial2", "run": "main"}
    if c[0] == "plan": plan(c[1])
    elif c[0] == "check": check(c[1]); print("unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] in st and c[1] in MT: run(st[c[0]], c[1])
    else: sys.exit(__doc__)
