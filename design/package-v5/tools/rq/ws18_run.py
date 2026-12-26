#!/usr/bin/env python3
"""WS18: short test of version 4 (protocol: inputs/rq/ws18/PROTOCOL-2026-12-26.md; AUTH-100). Harness tools/v5_policy_v4.py for both versions; version 4 runs first on all tasks, then version 3 on the same tasks.
  ws18_run.py plan               choose the tasks, write plans and phase files (offline; refuses to overwrite)
  ws18_run.py run MODEL ARM      dsflash | glmflash | gptoss; m4_rabk | m3_rabk; resumable; start from the repository root
  ws18_run.py trial MODEL        version 4 on one kind of practice tasks that is not in the test"""
import collections, hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws18"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws18"
import ws13_run as R
ARMS, SPLITS, MT = ("m4_rabk", "m3_rabk"), ("train", "dev", "test_challenge"), ("dsflash", "glmflash", "gptoss"); CEIL = 12000
QUOTA = (("held1", "cart", 3), ("held1", "wrong id", 2), ("held1", "loop", 2), ("held1", "file", 1), ("held1", "tool", 2), ("held1", "solved", 2), ("practice", "tool", 3), ("practice", "steps", 2), ("practice", "loop", 1), ("practice", "solved", 2))


def choose():
    """20 kinds of 3 tasks: whole kinds in hash order within each group; a kind counts for the first group that takes it."""
    import re, ws17_census as C
    X = json.load(open(C.P + "rq/ws17/live-census.json")); G = collections.defaultdict(set); key = {"4": "cart", "3": "loop", "5": "file", "1": "tool", "6": "steps"}
    for x in X:
        k = x["t"].split("_")[0]; [G[x["src"], key[f.split(" ")[0]]].add(k) for f in x["fam"] if f.split(" ")[0] in key]
        if any(re.search(r"does not (exist|belong)", q["t"]) for s in C.S[x["src"], x["m"], x["t"]]["steps"] for q in s["res"]): G[x["src"], "wrong id"].add(k)
    bad = {(x["src"], x["t"].split("_")[0]) for x in X}
    for s, m, t in C.S:
        if (s, t.split("_")[0]) not in bad: G[s, "solved"].add(t.split("_")[0])
    H = lambda k: hashlib.sha256(("ws18" + k).encode()).hexdigest(); got = {}
    for s, g, n in QUOTA:
        for k in [k for k in sorted(G[s, g], key=H) if k not in got][:n]: got[k] = (s, g)
    trial = next(k for k in sorted(G["practice", "tool"] | G["practice", "solved"], key=H) if k not in got); return got, trial


def plan():
    if list((W / "plans").glob("ws18-*")): sys.exit("plans exist; nothing was changed")
    got, trial = choose(); src = {"train": json.load(open(PK / "inputs/rq/ws14/plans/tasks-train.json")), "dev": json.load(open(PK / "inputs/rq/ws14/plans/tasks-dev.json")), "test_challenge": json.load(open(PK / "inputs/rq/ws15/plans/heldout-part1.json"))}
    json.dump({"kinds": {k: list(v) for k, v in got.items()}, "trial": trial}, open(W / "plans/chosen.json", "w"), indent=1); n = 0
    for sp in SPLITS:
        for lab, keep in (("", set(got)), ("trial-", {trial})):
            T = [t for t in src[sp]["tasks"] if t.split("_")[0] in keep]
            if lab and not T: continue
            f = W / f"plans/{lab}tasks-{sp}.json"; json.dump({**src[sp], "rule": "ws18_run.choose", "tasks": T}, open(f, "w"), indent=1); sha = hashlib.sha256(f.read_bytes()).hexdigest(); n += 0 if lab else len(T); print(lab, sp, len(T), "tasks")
            if sp == "test_challenge": (W / "plans/part1.sha256").write_text(sha + "\n")
            for mt in MT:
                h = sp == "test_challenge"; q = json.load(open(PK / (f"inputs/rq/ws15/plans/ws15-{mt}.json" if h else f"inputs/rq/ws14/plans/ws14-{mt}-{sp}.json"))); ph = json.load(open(PK / (f"inputs/rq/ws15/plans/phase-ws15-{mt}.json" if h else f"inputs/rq/ws14/plans/phase-ws14-{mt}-{sp}.json")))
                ph.update(NOTE="WS18 short test of version 4 (AUTH-100, INT-T-220); placed by the lead", auth="AUTH-100", expires="2026-12-31", split=sp, arms=list(ARMS), request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}")
                if h: ph["task_file_sha256"] = sha
                pf = f"{REL}/plans/phase-ws18-{lab}{mt}-{sp}.json"; json.dump(ph, open(PK.parents[1] / pf, "w"), indent=1)
                for arm in ARMS[:1] if lab else ARMS:
                    p = json.loads(json.dumps(q)); a = q["arm_args"]["m3_rabk"]
                    p.update(name=f"ws18-{lab}{mt}-{sp}-{arm}", split=sp, task_file=f"{REL}/plans/{lab}tasks-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws18", phase_label=("t18" if lab else "m18") + {"train": "t", "dev": "d", "test_challenge": "h"}[sp], arms=[arm], chunk=3, passes=1, arm_args={arm: a}, est_requests_per_task={mt: {arm: 18}},
                             models={mt: {**q["models"][mt], "phase_file": pf, "ceiling": CEIL, "processes": {"train": 1, "dev": 1, "test_challenge": 2 if mt == "gptoss" else 1}[sp], "min_interval": 5}})
                    if h: p["task_file_sha256"] = sha
                    json.dump(p, open(W / f"plans/ws18-{lab}{mt}-{sp}-{arm}.json", "w"), indent=1)
    print(n, "tasks"); print({k: v for k, v in got.items()}, "trial:", trial)


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v4.py"'), "run_launch(v4)", "exec"), g); g["main"](argv)


def run(mt, names):
    """ws13_run.run with the given plans and this file as launcher."""
    s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; assert s.count('"ws13_run.py"') == 1 and s.count(b) == 1
    g = {**vars(R), "W": W, "HERE": HERE, "NAMES": names}; exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws18_run.py"').replace(b, "[D.load_plan(W / f'plans/{n}') for n in NAMES]"), "ws13_run.run(ws18)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]; P = lambda x: sorted(f.name for f in (W / "plans").glob(x))
    if c[0] == "plan": plan()
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "trial" and c[1] in MT: run(c[1], P(f"ws18-trial-{c[1]}-*"))
    elif c[0] == "run" and c[1] in MT and c[2] in ARMS: run(c[1], [n for n in P(f"ws18-{c[1]}-*-{c[2]}.json")])
    else: sys.exit(__doc__)
