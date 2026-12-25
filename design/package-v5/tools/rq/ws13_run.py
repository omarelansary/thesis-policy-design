#!/usr/bin/env python3
"""WS13: two repairs on stored cases (protocol: inputs/rq/ws13/PROTOCOL-2026-12-25.md). Same driver and launcher as ws10_run.py; only the harness file differs.
  ws13_run.py plan          choose the tasks, write plans and phase files (offline; refuses to overwrite)
  ws13_run.py run MODEL     dsflash | glmflash; resumable"""
import hashlib, json, pathlib, sys, threading, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws13"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws13"
ARMS = ["m2_abc", "m3_vbc", "m3_abk", "m3_vbk"]; CEIL = 20000


def plan():
    import v3_tool_stages as V
    if (W / "plans/tasks.json").exists(): sys.exit("plans exist; nothing was changed")
    T = {}; out = {}
    for r in V.rows():
        if r["runs"] == "runs-ws10": T.setdefault(r["m"], {}).setdefault(r["t"], {})[r["arm"]] = r["ok"]
    for mt, m, k in (("dsflash", "ds", 5), ("glmflash", "gl", 15)):
        bad = sorted(t for t, d in T[m].items() if not all(d.get(a, True) for a in ("m2_a", "m2_abc", "m2_rabc"))); good = sorted((t for t, d in T[m].items() if len(d) == 5 and all(d.values())), key=lambda t: hashlib.sha256(("ws13" + t).encode()).hexdigest())[:k]
        out[mt] = {"failed_with_names": bad, "always_solved": good}; print(mt, len(bad), len(good))
        for sp in ("train", "dev"):
            q = json.load(open(PK / f"inputs/rq/ws10/plans/ws10-{mt}-{sp}.json")); ph = json.load(open(PK / f"inputs/rq/ws10/plans/phase-ws10-{mt}-{sp}.json")); base = json.load(open(PK / f"inputs/rq/ws10/plans/tasks-{mt}-{sp}.json")); mine = [t for t in base["tasks"] if t in bad + good]
            json.dump({**base, "tasks": mine}, open(W / f"plans/tasks-{mt}-{sp}.json", "w"), indent=1)
            ph.update(NOTE="WS13 two repairs of version 2 on stored cases (AUTH-093 as extended, INT-T-199); placed by the lead", arms=ARMS, request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}"); json.dump(ph, open(W / f"plans/phase-ws13-{mt}-{sp}.json", "w"), indent=1)
            mod = {**q["models"][mt], "phase_file": f"{REL}/plans/phase-ws13-{mt}-{sp}.json", "ceiling": CEIL, "processes": 2}
            q.update(name=f"ws13-{mt}-{sp}", task_file=f"{REL}/plans/tasks-{mt}-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws13", phase_label=f"m13{sp[0]}", arms=ARMS, chunk=2, passes=1, models={mt: mod}, arm_args={a: q["arm_args"]["pol_nocon"] for a in ARMS}, est_requests_per_task={mt: {a: 14 for a in ARMS}})
            json.dump(q, open(W / f"plans/ws13-{mt}-{sp}.json", "w"), indent=1); print("  ", sp, len(mine))
    json.dump(out, open(W / "plans/tasks.json", "w"), indent=1)


def run(mt):
    import run_drive as D
    D.runner_cmd = lambda plan, m: [sys.executable, "-I", str(HERE / "ws13_run.py"), "launch", "--phase-file", str(PK.parents[1] / plan["models"][m]["phase_file"]), "--price", plan["models"][m]["price"], "--"]
    P = [D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]; left = lambda: sum(len(set(u["ids"]) - D.done_all(p, u["tag"])) for p in P for u in D.units(p, mt)); idle = 0
    say = lambda x: print(time.strftime("%FT%TZ", time.gmtime()), f"[{mt}]", x, flush=True)
    while idle < 6:
        n = left(); say(f"{n} task runs left")
        if not n: return say("done")
        for f in (W / f"live/phase-{mt}").glob("STOP-*"): time.sleep(150); f.rename(f.with_name(f"cleared-{int(time.time())}-{f.name}"))
        X = [threading.Thread(target=D.run, args=(p, [mt])) for p in P]; [t.start() for t in X]; [t.join() for t in X]
        if left() == n: idle += 1; time.sleep(120 * idle)
        else: idle = 0
    say("NOT complete: no progress in 6 rounds")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v3.py"'), "run_launch(v3)", "exec"), g); g["main"](argv)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""; plan() if c == "plan" else run(sys.argv[2]) if c == "run" else launch(sys.argv[2:]) if c == "launch" else sys.exit(__doc__)
