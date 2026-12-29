#!/usr/bin/env python3
"""WS28, the real Executor on practice tasks (protocol: inputs/rq/ws28/PROTOCOL-PRACTICE-2026-12-29.md; AUTH-122). Harness tools/v5_policy_ws28.py. Made from ws27_run.py.
  ws28b_run.py plan | check | trial MODEL | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws28/lessons"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws28/lessons"
import ws13_run as R
MT, RUNS = ("dsflash", "glmflash", "gptoss"), {"trial": "runs-ws28-lessons", "main": "runs-ws28"}; ARMS = {"trial": ["a1_execnone", "a1_execsearch"], "main": ["a1_executor"]}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); FILES = ["tools/v5_policy_ws28b.py", "tools/rq/executor_lessons.py", "tools/rq/ws28b_run.py", "inputs/rq/ws28/lookups.json", "inputs/rq/ws28/ADDENDUM-LESSONS-2026-12-29.md", "tools/v5_policy_ws28.py", "tools/rq/executor_link.py", "tools/rq/ws28_run.py", "inputs/rq/ws28/PROTOCOL-PRACTICE-2026-12-29.md", "tools/rq/policy_modules_code.py", "tools/v5_policy.py"]


def plan(st):
    P = W / f"plans-{st}"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    K = {s: [t for t in json.load(open(PK / f"inputs/rq/ws8/plans/tasks-{s}-source.json"))["tasks"]] for s in ("dev", "train")}; old = json.load(open(PK / "inputs/rq/ws23/plans/trial-first/tasks.json"))["tasks"]
    order = lambda t: hashlib.sha256(("ws24" + t[:-2]).encode()).hexdigest(); pick = sorted((t for s in K for t in K[s] if t not in old), key=order)[:10]
    T = {s: [t[:-1] + v for t in pick if t in K[s] for v in "123"] for s in K} if st == "main" else {"dev": [t[:-1] + v for t in old for v in "123"], "train": []}; P.mkdir(parents=True)
    for s in ("dev", "train"):
        if not T[s]: continue
        f = P / f"tasks-{s}.json"; f.write_text(json.dumps({"note": f"WS28 {st}", "tasks": T[s]})); H = sha(f)
        for mt in MT:
            q, ph = (json.load(open(PK / f"inputs/rq/ws21/plans/{x}ws21-{mt}.json")) for x in ("", "phase-")); mem, hist = f"design/package-v5/inputs/rq/ws8/plans/mem-{mt}-pol_mtool.json", "design/package-v5/inputs/rq/train-history-v0.json"
            v = ["--history-file", hist, "--loo-history", "--policy-mode", "v0", "--mem-file", mem]
            ph.update(NOTE=f"WS28 {st} (AUTH-122, INT-T-259); placed by the lead", auth="AUTH-122", expires="2027-01-31", split=s, task_file_sha256=H, arms=sorted({*ARMS[st], "a1", "m5_rabk"}), request_ceiling=20000, phase_dir=f"{REL}/live/phase-{st}-{mt}"); (P / f"phase-{mt}-{s}.json").write_text(json.dumps(ph, indent=1))
            q.update(name=f"ws28-{st}-{mt}-{s}", split=s, task_file=f"{REL}/plans-{st}/tasks-{s}.json", task_file_sha256=H, runs_root=f"design/package-v5/inputs/pilot/local/{RUNS[st]}", phase_label={"dev": "g1", "train": "g2"}[s], arms=ARMS[st], chunk=3, passes=1, arm_args={"a1_execnone": [], "a1_execsearch": []}, est_requests_per_task={mt: {a: 14 for a in ARMS[st]}},
                     models={mt: {**q["models"][mt], "phase_file": f"{REL}/plans-{st}/phase-{mt}-{s}.json", "ceiling": 20000, "processes": 1}}); (P / f"{mt}-{s}.json").write_text(json.dumps(q, indent=1))
    (W / f"FROZEN-{st}.json").write_text(json.dumps({x: sha(PK / x) for x in FILES + sorted(str(p.relative_to(PK)) for p in P.glob("*"))}, indent=1)); print(st, {s: len(T[s]) for s in T}, "tasks,", sum(map(len, T.values())) * len(ARMS[st]) * 3, "runs")


def check(st):
    bad = [f for f, h in json.load(open(W / f"FROZEN-{st}.json")).items() if sha(PK / f) != h]
    if bad: sys.exit(f"files differ from the plan: {bad}; nothing was run")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws28b.py"'), "run_launch(ws28)", "exec"), g); g["main"](argv)


def run(st, mt):
    check(st); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    g = {**vars(R), "HERE": HERE, "PLANS": [W / f"plans-{st}/{mt}-{x}.json" for x in ("dev", "train") if (W / f"plans-{st}/{mt}-{x}.json").exists()], "PHASE": W / f"live/phase-{st}-{mt}"}
    exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws28b_run.py"').replace(b, "[D.load_plan(f) for f in PLANS]").replace(ph, "PHASE"), "ws13_run.run(ws28)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]; st = {"trial": "trial", "run": "main"}
    if c[0] == "plan": plan(c[1])
    elif c[0] == "check": check(c[1]); print("unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] in st and c[1] in MT: run(st[c[0]], c[1])
    else: sys.exit(__doc__)
