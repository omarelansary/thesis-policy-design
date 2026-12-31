#!/usr/bin/env python3
"""WS36, version 6 that recognises a similar earlier task by its words (protocol: inputs/rq/ws36/PROTOCOL-2026-12-31.md; AUTH-135). Harness tools/v5_policy_v6w.py.
  ws36_run.py store | plan | check | mock | run MODEL      dsflash | glmflash | gptoss; resumable; start from the repository root
store: writes the memory (earlier requests with their tools) and shows, for all 92 later practice tasks and each model, what changes against the task number. The memory holds benchmark text, so it stays outside git; its hash is in FROZEN.json."""
import hashlib, json, pathlib, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws36"; sys.path.insert(0, str(HERE)); REL, LOC = "design/package-v5/inputs/rq/ws36", "design/package-v5/inputs/pilot/local"
import recognise as RC, ws13_run as R, ws8_memory as M
MT, ARM = ("dsflash", "glmflash", "gptoss"), "m7_word"; ST = lambda mt: PK / f"inputs/pilot/local/ws36-memory-{mt}.json"
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); FILES = ["tools/v5_policy_v6w.py", "tools/rq/recognise.py", "tools/v5_policy_v6.py", "tools/rq/policy_modules_lean.py", "tools/v5_policy_code.py", "tools/rq/policy_modules_code.py", "tools/v5_policy.py", "tools/v5_policy_v5.py", "tools/rq/policy_modules_v5.py", "tools/rq/run_hooks.py", "tools/rq/ws36_analyze.py", "inputs/rq/ws36/PROTOCOL-2026-12-31.md"]


def store():
    F = [t for s in ("train", "dev") for t in M.ids(s) if t.endswith("_1")]; L = [t for s in ("train", "dev") for t in M.ids(s) if not t.endswith("_1")]; out = {}
    for mt in MT:
        old = json.load(open(M.W8 / f"plans/mem-{mt}-pol_mtool.json")); tools = {v["source"]: v["tools"] for v in old.values()}
        ST(mt).write_text(json.dumps({"requests": [{"request": M.instr(t), "tools": tools.get(t)} for t in F]}, indent=1)); m = RC.load(ST(mt)); o = out[mt] = {"earlier requests": len(F), "with usable tools": len(tools), "later tasks": len(L), "same start as with the task number": 0, "list lost": [], "other list": [], "list gained": []}
        for t in L:
            a, b = (old.get(t) or {}).get("tools"), RC.find(m, M.instr(t)).get("tools")
            if a == b: o["same start as with the task number"] += 1
            else: o["list lost" if not b else "list gained" if not a else "other list"].append(t)
        o["first tasks that would get a list of another kind"] = sum(bool(RC.find(RC.Memory([x for x in m.items if x["request"] != M.instr(t)]), M.instr(t))) for t in F)
        print(mt, json.dumps(o))
    assert out["dsflash"]["list lost"] == out["glmflash"]["list lost"] == out["gptoss"]["list lost"] and not any(o["other list"] or o["list gained"] for o in out.values()); (W / "offline.json").write_text(json.dumps(out, indent=1))


def plan():
    P, O = W / "plans", PK / "inputs/rq/ws33/plans-main"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    lost = json.load(open(W / "offline.json"))["gptoss"]["list lost"]; P.mkdir(); n = 0
    for s in ("dev", "train"):
        T = [t for t in M.ids(s) if t in lost]; f = P / f"tasks-{s}.json"; f.write_text(json.dumps({**json.load(open(O / f"tasks-{s}.json")), "rule": "the later practice tasks that the comparison of words does not recognise (offline.json)", "tasks": T}, indent=1)); H = sha(f); n += len(T)
        for mt in MT:
            ph, q = json.load(open(O / f"phase-{mt}-{s}.json")), json.load(open(O / f"{mt}-{s}.json")); v = list(q["arm_args"]["m7_step"]); v[v.index("--mem-file") + 1] = f"{LOC}/{ST(mt).name}"
            ph.update(NOTE="WS36 (AUTH-135, INT-T-275); placed by the lead", auth="AUTH-135", task_file_sha256=H, phase_dir=f"{REL}/live/phase-{mt}"); (P / f"phase-{mt}-{s}.json").write_text(json.dumps(ph, indent=1))
            q.update(name=f"ws36-{mt}-{s}", task_file=f"{REL}/plans/tasks-{s}.json", task_file_sha256=H, runs_root=f"{LOC}/runs-ws36", arms=[ARM], arm_args={ARM: v}, est_requests_per_task={mt: {ARM: 14}}); q["models"][mt]["phase_file"] = f"{REL}/plans/phase-{mt}-{s}.json"; (P / f"{mt}-{s}.json").write_text(json.dumps(q, indent=1))
    (W / "FROZEN.json").write_text(json.dumps({x: sha(PK / x) for x in FILES + [str(ST(mt).relative_to(PK)) for mt in MT] + sorted(str(p.relative_to(PK)) for p in P.glob("*"))}, indent=1)); print(n, "tasks,", n * 3, "runs")


def check():
    bad = [f for f, h in json.load(open(W / "FROZEN.json")).items() if sha(PK / f) != h]
    if bad: sys.exit(f"files differ from the plan: {bad}; nothing was run")


def mock():
    """Offline, scripted model, no request: a recognised task, one that is missed, one whose earlier session has no usable tools (gpt-oss memory)."""
    import os, tempfile
    d = pathlib.Path(tempfile.mkdtemp(dir=os.environ["WS36_TMP"])); m = RC.load(ST("gptoss")); T = [t for t in M.ids("train") if not t.endswith("_1")]; hit = lambda t: RC.find(m, M.instr(t))
    lost = json.load(open(W / "offline.json"))["gptoss"]["list lost"]; X = [next(t for t in T if hit(t)), next(t for t in T if t in lost), next(t for t in T if not hit(t) and t not in lost)]
    tf = d / "tasks.json"; tf.write_text(json.dumps({"split": "train", "tasks": X})); v = json.load(open(PK / "inputs/rq/ws33/plans-main/gptoss-train.json"))["arm_args"]["m7_step"]; v = list(v); v[v.index("--mem-file") + 1] = str(ST("gptoss"))
    r = subprocess.run([os.path.expanduser("~/r3-work/venv/bin/python"), str(PK / "tools/v5_policy_v6w.py"), "--mock", "--tag", "mock", "--arm", ARM, "--model", "openai/gpt-oss-120b", "--base", "http://localhost:1/v1", "--split", "train", "--task-file", str(tf), "--price", "0.2,0.02,0.6", "--route-r", "0.08", "--route-output-weight", "4.0", "--runs-root", str(d), *v], capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]}, cwd=str(PK.parents[1]))
    print("exit", r.returncode, (r.stdout + r.stderr)[-1200:] if r.returncode else "")
    for l in open(d / "mock/trace/policy.jsonl"):
        e = json.loads(l)
        if e.get("kind") in ("memory", "exposure"): t = e.get("task"); print(X.index(t) + 1 if t in X else "?", e["kind"], {k: e.get(k) for k in ("hit", "source", "why", "predictor_used", "declared")}, "tools equal the stored list" if e.get("hit") and e["tools"] == hit(t)["tools"] else "")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v6w.py"'), "run_launch(ws36)", "exec"), g); g["main"](argv)


def run(mt):
    check(); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    g = {**vars(R), "HERE": HERE, "PLANS": [W / f"plans/{mt}-{x}.json" for x in ("dev", "train")], "PHASE": W / f"live/phase-{mt}"}
    exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws36_run.py"').replace(b, "[D.load_plan(f) for f in PLANS]").replace(ph, "PHASE"), "ws13_run.run(ws36)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] in ("store", "plan", "mock"): globals()[c[0]]()
    elif c[0] == "check": check(); print("unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "run" and c[1] in MT: run(c[1])
    else: sys.exit(__doc__)
