#!/usr/bin/env python3
"""WS9: small use test of the version 2 modules (protocol: inputs/rq/ws9/PROTOCOL-2026-12-24.md). Reuses the frozen driver (run_drive.py) and launcher (run_launch.py); only the harness file differs.
  ws9_run.py plan             choose the tasks from the recorded runs, write plans and phase files (offline; refuses to overwrite)
  ws9_run.py run MODEL        dsflash | gptoss | glmflash; resumable
  ws9_run.py launch ...       internal: run_launch.py with tools/v5_policy_v2.py as the harness"""
import json, pathlib, random, statistics as S, sys, threading, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws9"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws9"
ARMS = ["pol_nocon", "m2_a", "m2_b", "m2_abc"]; CEIL = {"dsflash": 2800, "gptoss": 1900, "glmflash": 2800}


def history():
    """Per model and task: solved in how many earlier runs (v0, v1 and the memory versions; wrong-memory runs left out), and v0's average bill."""
    f = HERE / "ws8_deep.py"; g = {"__name__": "x", "__file__": str(f)}; a = sys.argv; exec(compile(f.read_text(), str(f), "exec"), g); sys.argv = a; R = g["R"]; src = {m: g["load"](m, "pol_nocon", "s") for m in g["NAME"]}; out = {}
    for m in g["NAME"]:
        D = {k: v for k, v in R.items() if k[0] == m and k[1] not in ("pol_mwrong", "pol_mwchk")}; T = set().union(*D.values())
        for t in T:
            r = [d[t]["ok"] for d in D.values() if t in d]; b = [d[t]["bill"] for k, d in D.items() if k[1] == "pol_nocon" and t in d] + ([src[m][t]["bill"]] if t in src[m] else [])
            if len(r) >= 4 and b: out.setdefault(m, {})[t] = (sum(r) / len(r), S.mean(b), len(r))
    return out


def choose(H):
    """Four tasks of each kind, all from different scenarios. trouble: lowest solved share, then highest bill. typical: always solved, bill closest to the median. random: drawn with a fixed seed from the rest."""
    med = S.median(v[1] for v in H.values()); used = set(); out = {}; rnd = sorted(H); random.Random(20261224).shuffle(rnd)
    for k, L in (("trouble", sorted(H, key=lambda t: (H[t][0], -H[t][1], t))), ("typical", sorted((t for t in H if H[t][0] == 1), key=lambda t: (abs(H[t][1] - med), t))), ("random", rnd)):
        out[k] = []
        for t in L:
            if t.split("_")[0] not in used and len(out[k]) < 4: used.add(t.split("_")[0]); out[k].append(t)
    return out


def plan():
    if (W / "plans/tasks.json").exists(): sys.exit("plans exist; nothing was changed")
    H = history(); rows = {}; P8 = PK / "inputs/rq/ws8/plans"
    for mt, m in (("dsflash", "ds"), ("gptoss", "gp"), ("glmflash", "gl")):
        C = choose(H[m]); rows[mt] = {k: [{"task": t, "solved_share": round(H[m][t][0], 2), "runs": H[m][t][2], "v0_bill": round(H[m][t][1])} for t in v] for k, v in C.items()}
        order = [t for q in zip(*C.values()) for t in q]      # kinds alternate, so a run cut short still has all three
        for sp in ("train", "dev"):
            ids = {x["id"] if isinstance(x, dict) else x for x in json.load(open(P8 / f"tasks-{sp}-test.json"))["tasks"]}; mine = [t for t in order if t in ids]
            base = json.load(open(P8 / f"tasks-{sp}-test.json")); json.dump({**base, "tasks": mine}, open(W / f"plans/tasks-{mt}-{sp}.json", "w"), indent=1)
            q = json.load(open(P8 / f"ws8-{mt}-{sp}-test.json")); ph = json.load(open(P8 / f"phase-ws8-{mt}-{sp}.json"))
            ph.update(NOTE="WS9 small use test of the version 2 modules (AUTH-093 as extended, INT-T-184); placed by the lead", arms=ARMS, request_ceiling=CEIL[mt], phase_dir=f"{REL}/live/phase-{mt}"); json.dump(ph, open(W / f"plans/phase-ws9-{mt}-{sp}.json", "w"), indent=1)
            mod = {**q["models"][mt], "phase_file": f"{REL}/plans/phase-ws9-{mt}-{sp}.json", "ceiling": CEIL[mt], "processes": 1}
            q.update(name=f"ws9-{mt}-{sp}", task_file=f"{REL}/plans/tasks-{mt}-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws9", phase_label=f"m9{sp[0]}", arms=ARMS, chunk=2, models={mt: mod},
                     arm_args={a: q["arm_args"]["pol_nocon"] for a in ARMS}, est_requests_per_task={mt: {a: 22 for a in ARMS}}); json.dump(q, open(W / f"plans/ws9-{mt}-{sp}.json", "w"), indent=1)
        n = sum(len(json.load(open(W / f"plans/tasks-{mt}-{sp}.json"))["tasks"]) for sp in ("train", "dev")); assert n == 12, n
    json.dump(rows, open(W / "plans/tasks.json", "w"), indent=1)
    for mt, r in rows.items():
        for k, v in r.items(): print(mt, k, [(x["task"], x["solved_share"], x["v0_bill"]) for x in v])


def run(mt):
    import run_drive as D
    D.runner_cmd = lambda plan, m: [sys.executable, "-I", str(HERE / "ws9_run.py"), "launch", "--phase-file", str(PK.parents[1] / plan["models"][m]["phase_file"]), "--price", plan["models"][m]["price"], "--"]
    P = [D.load_plan(W / f"plans/ws9-{mt}-{sp}.json") for sp in ("train", "dev")]; left = lambda: sum(len(set(u["ids"]) - D.done_all(p, u["tag"])) for p in P for u in D.units(p, mt)); say = lambda x: print(time.strftime("%FT%TZ", time.gmtime()), f"[{mt}]", x, flush=True)
    for k in range(12):      # a stop (time-out, 429) is resumed after a pause; finished tasks are never run again
        n = left(); say(f"round {k + 1}: {n} task runs left")
        if not n: break
        for f in (W / f"live/phase-{mt}").glob("STOP-*"): time.sleep(150); f.rename(f.with_name(f"cleared-{int(time.time())}-{f.name}"))
        T = [threading.Thread(target=D.run, args=(p, [mt])) for p in P]; [t.start() for t in T]; [t.join() for t in T]
        if left(): time.sleep(20 if left() < n else 180)
    say("done" if not left() else f"NOT complete, {left()} left")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v2.py"'), "run_launch(v2)", "exec"), g); g["main"](argv)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    plan() if c == "plan" else run(sys.argv[2]) if c == "run" else launch(sys.argv[2:]) if c == "launch" else sys.exit(__doc__)
