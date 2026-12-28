#!/usr/bin/env python3
"""WS23, the second test: five agents on the 168 tasks of test_normal (protocol: inputs/rq/ws23/PROTOCOL-2026-12-28.md; AUTH-116). Harness tools/v5_policy_ws23.py.
  ws23_run.py plan              task files, plans, phase files, frozen hashes (offline; reads task ids only; refuses to overwrite)
  ws23_run.py check             every frozen file unchanged? (offline)
  ws23_run.py trial MODEL       practice tasks (dev, 3 kinds)
  ws23_run.py run MODEL         the test; dsflash | glmflash | gptoss; resumable; start from the repository root
Each stage has two parts: the first task of every kind, then the reused lists are taken from the policy's own first sessions, then the two later tasks of every kind."""
import hashlib, json, os, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws23"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws23"
import ws13_run as R
ARMS, MT, CEIL, M = ["a1", "m5_rabk", "m5_noexp", "ca", "k0"], ("dsflash", "glmflash", "gptoss"), 60000, {"dsflash": "ds", "glmflash": "gl", "gptoss": "gp"}
sha = lambda p: hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest(); order = lambda t: (hashlib.sha256(("ws23" + t.rsplit("_", 1)[0]).encode()).hexdigest(), t); RUNS = {"trial": "runs-ws23-trial", "test": "runs-ws23"}


def plan():
    P = W / "plans"
    if P.exists(): sys.exit("plans exist; nothing was changed")
    data = pathlib.Path.home() / "r3-work"; tn = sorted((data / "aw-root-tn/data/datasets/test_normal.txt").read_text().split(), key=order); dev = sorted(json.load(open(PK / "inputs/rq/ws8/plans/tasks-dev-source.json"))["tasks"], key=order)[:3]; dev = [t[:-1] + v for t in dev for v in "123"]
    old = {t for n in ("train", "dev") for t in (data / f"aw-root/data/datasets/{n}.txt").read_text().split()} | set((data / "aw-root-tn/data/datasets/test_challenge.txt").read_text().split())
    assert len(tn) == len(set(tn)) == 168 and not set(tn) & old and not {t[:-2] for t in tn} & {t[:-2] for t in old} and {t[-1] for t in tn} == set("123")
    P.mkdir(parents=True); (P / "mem-empty.json").write_text("{}\n")
    for st, ids in (("trial", dev), ("test", tn)):
        for part, keep, chunk in (("first", "1", 3), ("later", "23", 2)):
            D = P / f"{st}-{part}"; D.mkdir(); f = D / "tasks.json"; f.write_text(json.dumps({"note": f"WS23 {st}, {part} tasks of every kind", "tasks": [t for t in ids if t[-1] in keep]})); H = sha(f); (D / "part1.sha256").write_text(H + "\n"); sp = "dev" if st == "trial" else "test_challenge"
            for mt in MT:
                q, ph = (json.load(open(PK / f"inputs/rq/ws21/plans/{x}ws21-{mt}.json")) for x in ("", "phase-")); pf = f"{REL}/plans/{st}-{part}/phase-{mt}.json"; v = lambda mem: ["--history-file", "design/package-v5/inputs/rq/train-history-v0.json", "--policy-mode", "v0", "--mem-file", mem]; empty = f"{REL}/plans/mem-empty.json"
                ph.update(NOTE=f"WS23 {st} (AUTH-116, INT-T-244); placed by the lead", auth="AUTH-116", expires="2027-01-31", split=sp, task_file_sha256=H, arms=ARMS, request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{st}-{mt}"); (D / f"phase-{mt}.json").write_text(json.dumps(ph, indent=1))
                q.update(name=f"ws23-{st}-{part}-{mt}", split=sp, task_file=f"{REL}/plans/{st}-{part}/tasks.json", task_file_sha256=H, runs_root=f"design/package-v5/inputs/pilot/local/{RUNS[st]}", phase_label={"first": "g1", "later": "g2"}[part], arms=ARMS, chunk=chunk, passes=1, est_requests_per_task={mt: {a: 18 for a in ARMS}}, models={mt: {**q["models"][mt], "phase_file": pf, "ceiling": CEIL, "processes": 3}},
                         arm_args={"a1": [], "ca": [], "k0": [], "m5_noexp": v(empty), "m5_rabk": v(empty if part == "first" else f"{REL}/live/mem-{st}-{mt}.json")}); (D / f"{mt}.json").write_text(json.dumps(q, indent=1))
    F = list(json.load(open(PK / "inputs/rq/ws21/FROZEN-FINAL.json"))["sha256"]) ; F = [x for x in F if "/ws21/plans/" not in x] + ["tools/v5_policy.py", "tools/v5_policy_ws23.py", "tools/rq/ws23_run.py", "tools/rq/ws23_memory.py", "inputs/rq/ws23/PROTOCOL-2026-12-28.md"] + sorted(str(p.relative_to(PK)) for p in P.rglob("*") if p.is_file())
    (W / "FROZEN.json").write_text(json.dumps({"note": "All programs and inputs of the second test, fixed before its first request.", "sha256": {x: sha(PK / x) for x in dict.fromkeys(F)}}, indent=1)); print(len(dev) * 15, "trial runs;", len(tn) * 15, "test runs;", len(F), "frozen files")


def check():
    bad = [f for f, h in json.load(open(W / "FROZEN.json"))["sha256"].items() if sha(PK / f) != h]
    if bad: sys.exit(f"frozen files differ: {bad}; nothing was run")


def launch(argv):
    check(); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_ws23.py"'), "run_launch(ws23)", "exec"), g); g["main"](argv)


def memory(st, mt):
    """Rule of the final test: the tools that worked in the first task of a kind, if that session ended by its own completion; no grade is read. Here the session is the policy's own."""
    import ws23_memory as X
    out = W / f"live/mem-{st}-{mt}.json"; first = json.load(open(W / f"plans/{st}-first/tasks.json"))["tasks"]; src = {}
    if out.exists(): return
    for d in sorted((PK / "inputs/pilot/local" / RUNS[st]).glob(f"sc{M[mt]}-g1-m5_rabk-p1-c*")):
        if not (d / "stats.json").exists(): continue
        L = X.tools(d)
        for t, r in json.load(open(d / "stats.json"))["tasks"].items():
            if r.get("exception") != "Stop": assert t not in src; src[t] = (r["terminated"], L.get(t, []))
    assert set(src) == set(first), "first sessions missing"
    mem = {t[:-1] + v: {"tools": src[t][1], "source": t} for t in first for v in "23" if src[t][0] == "completed_called" and src[t][1]}
    out.write_text(json.dumps(mem, indent=1)); print(f"[{mt}] later tasks with a reused list: {len(mem)} of {2 * len(first)}; sha256 {sha(out)}", flush=True)


def run(st, mt):
    import run_drive as D
    check(); s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; ph = 'W / f"live/phase-{mt}"'; assert s.count('"ws13_run.py"') == s.count(b) == s.count(ph) == 1
    for part in ("first", "later"):
        if part == "later": memory(st, mt)
        f = W / f"plans/{st}-{part}/{mt}.json"; g = {**vars(R), "W": W, "HERE": HERE, "PLAN": f, "PHASE": W / f"live/phase-{st}-{mt}"}
        exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws23_run.py"').replace(b, "[D.load_plan(PLAN)]").replace(ph, "PHASE"), "ws13_run.run(ws23)", "exec"), g); g["run"](mt)
        p = D.load_plan(f)
        if any(set(u["ids"]) - D.done_all(p, u["tag"]) for u in D.units(p, mt)): sys.exit(f"[{mt}] {st} {part}: not complete, stopped before the next part")


if __name__ == "__main__":
    c = sys.argv[1:] or [""]
    if c[0] == "plan": plan()
    elif c[0] == "check": check(); print("all frozen files unchanged")
    elif c[0] == "launch": launch(c[1:])
    elif c[0] in ("trial", "run") and c[1] in MT: run({"trial": "trial", "run": "test"}[c[0]], c[1])
    else: sys.exit(__doc__)
