#!/usr/bin/env python3
"""WS10: bill test of the version 2 modules (protocol: inputs/rq/ws10/PROTOCOL-2026-12-24.md). Same driver, launcher and loader as ws9_run.py.
  ws10_run.py plan          write task files, plans and phase files (offline; refuses to overwrite)
  ws10_run.py run MODEL     dsflash | glmflash; resumable; a model that reaches its request ceiling stops there"""
import json, pathlib, random, sys, threading, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws10"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws10"
ARMS = ["pol_nocon", "m2_a", "m2_b", "m2_abc", "m2_rabc"]; CEIL = {"dsflash": 100000, "glmflash": 100000}; EST = {"dsflash": 18, "glmflash": 12}


def plan():
    if (W / "plans/split.json").exists(): sys.exit("plans exist; nothing was changed")
    P8, P9 = PK / "inputs/rq/ws8/plans", PK / "inputs/rq/ws9/plans"; seen = {m: {x["task"] for v in r.values() for x in v} for m, r in json.load(open(P9 / "tasks.json")).items()}; out = {}
    for mt in CEIL:
        for sp in ("train", "dev"):
            base = json.load(open(P8 / f"tasks-{sp}-test.json")); ids = sorted(base["tasks"]); random.Random(20261225).shuffle(ids); new, old = [t for t in ids if t not in seen[mt]], [t for t in ids if t in seen[mt]]; out[f"{mt}/{sp}"] = {"main": new, "used_in_small_test": old}
            json.dump({**base, "tasks": new + old}, open(W / f"plans/tasks-{mt}-{sp}.json", "w"), indent=1)
            q = json.load(open(P9 / f"ws9-{mt}-{sp}.json")); ph = json.load(open(P9 / f"phase-ws9-{mt}-{sp}.json"))
            ph.update(NOTE="WS10 bill test of the version 2 modules (AUTH-093 as extended, INT-T-185); placed by the lead", arms=ARMS, request_ceiling=CEIL[mt], phase_dir=f"{REL}/live/phase-{mt}"); json.dump(ph, open(W / f"plans/phase-ws10-{mt}-{sp}.json", "w"), indent=1)
            mod = {**q["models"][mt], "phase_file": f"{REL}/plans/phase-ws10-{mt}-{sp}.json", "ceiling": CEIL[mt], "processes": 2}
            q.update(name=f"ws10-{mt}-{sp}", task_file=f"{REL}/plans/tasks-{mt}-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws10", phase_label=f"m10{sp[0]}", arms=ARMS, chunk=2, passes=2, models={mt: mod}, arm_args={a: q["arm_args"]["pol_nocon"] + (["--mem-file", f"design/package-v5/inputs/rq/ws8/plans/mem-{mt}-pol_mtool.json"] if a == "m2_rabc" else []) for a in ARMS}, est_requests_per_task={mt: {a: EST[mt] for a in ARMS}})
            json.dump(q, open(W / f"plans/ws10-{mt}-{sp}.json", "w"), indent=1); print(mt, sp, len(new), "+", len(old))
    json.dump(out, open(W / "plans/split.json", "w"), indent=1)


def run(mt):
    import run_drive as D
    D.runner_cmd = lambda plan, m: [sys.executable, "-I", str(HERE / "ws9_run.py"), "launch", "--phase-file", str(PK.parents[1] / plan["models"][m]["phase_file"]), "--price", plan["models"][m]["price"], "--"]
    P = [D.load_plan(W / f"plans/ws10-{mt}-{sp}.json") for sp in ("train", "dev")]; left = lambda: sum(len(set(u["ids"]) - D.done_all(p, u["tag"])) for p in P for u in D.units(p, mt)); used = lambda: sum(D.attempts(p, mt) for p in P)
    say = lambda x: print(time.strftime("%FT%TZ", time.gmtime()), f"[{mt}]", x, flush=True); ceil = lambda: min(D.ceiling(p, mt) for p in P); idle = 0
    while idle < 12:
        n = left(); say(f"{n} task runs left, {used()} of {ceil()} requests used")
        if not n: return say("done")
        if used() + 2 * EST[mt] > ceil(): return say("done (request ceiling reached)")
        for f in (W / f"live/phase-{mt}").glob("STOP-*"): time.sleep(150); f.rename(f.with_name(f"cleared-{int(time.time())}-{f.name}"))
        T = [threading.Thread(target=D.run, args=(p, [mt])) for p in P]; [t.start() for t in T]; [t.join() for t in T]
        if left() == n: idle += 1; time.sleep(min(1800, 120 * idle))
        else: idle = 0
    say("NOT complete: no progress in 12 rounds")


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""; plan() if c == "plan" else run(sys.argv[2]) if c == "run" else sys.exit(__doc__)
