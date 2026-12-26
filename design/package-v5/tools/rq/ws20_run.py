#!/usr/bin/env python3
"""WS20: practice run of version 5 beside version 3 (protocol: inputs/rq/ws20/PROTOCOL-2026-12-26.md; AUTH-105). Harness tools/v5_policy_v5.py for both; the versions alternate task kind by task kind.
  ws20_run.py plan               choose the tasks, write plans and phase files (offline; refuses to overwrite)
  ws20_run.py run MODEL          dsflash | glmflash | gptoss; both versions; resumable; start from the repository root
  ws20_run.py trial MODEL        version 5 on one task kind that is not in the test"""
import collections, hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws20"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws20"
import ws13_run as R
ARMS, SPLITS, MT = ("m5_rabk", "m3_rabk"), ("train", "dev", "test_challenge"), ("dsflash", "glmflash", "gptoss"); CEIL = 12000
QUOTA = (("equal, step limit", 5), ("cart", 4), ("tool", 3), ("wrong id", 1), ("loop", 1), ("file", 1), ("equal", 1), ("solved", 4))


def choose():
    """20 kinds of 3 tasks that were NOT in the test of version 4: whole kinds in hash order within each group; a kind counts for the first group that takes it. Groups from version 3's stored runs."""
    import re, ws17_census as C
    X = json.load(open(C.P + "rq/ws17/live-census.json")); G = collections.defaultdict(set); key = {"4": "cart", "3": "loop", "5": "file", "1": "tool"}; old = json.load(open(C.P + "rq/ws18/plans/chosen.json")); used = set(old["kinds"]) | {old["trial"]}
    for x in X:
        k = x["t"].split("_")[0]; [G[key[f.split(" ")[0]]].add(k) for f in x["fam"] if f.split(" ")[0] in key]
    for (src, m, t), r in C.S.items():
        n = collections.Counter(n for _, n, a, _, b in C.calls(r) if not b and not re.search(r"__(show|search|login|gather)|complete_task", n)); k = t.split("_")[0]
        if any(re.search(r"does not (exist|belong)", q["t"]) for s in r["steps"] for q in s["res"]): G["wrong id"].add(k)
        if m == "gp" and n and max(n.values()) >= 8: G["equal"].add(k); G["equal, step limit"] |= {k} if len(r["steps"]) >= 48 else set()
    allk = {t.split("_")[0] for _, _, t in C.S}; G["solved"] = allk - {x["t"].split("_")[0] for x in X}
    H = lambda k: hashlib.sha256(("ws20" + k).encode()).hexdigest(); got = {}
    for g, n in QUOTA:
        for k in [k for k in sorted(G[g] - used, key=H) if k not in got][:n]: got[k] = g
    trial = next(k for k in sorted((G["equal"] | G["tool"]) - used, key=H) if k not in got); return got, trial


def plan():
    if list((W / "plans").glob("ws20-*")): sys.exit("plans exist; nothing was changed")
    got, trial = choose(); src = {"train": json.load(open(PK / "inputs/rq/ws14/plans/tasks-train.json")), "dev": json.load(open(PK / "inputs/rq/ws14/plans/tasks-dev.json")), "test_challenge": json.load(open(PK / "inputs/rq/ws15/plans/heldout-part1.json"))}
    json.dump({"kinds": got, "trial": trial}, open(W / "plans/chosen.json", "w"), indent=1); n = 0
    for sp in SPLITS:
        for lab, keep in (("", set(got)), ("trial-", {trial})):
            T = [t for t in src[sp]["tasks"] if t.split("_")[0] in keep]
            if lab and not T: continue
            f = W / f"plans/{lab}tasks-{sp}.json"; json.dump({**src[sp], "rule": "ws20_run.choose", "tasks": T}, open(f, "w"), indent=1); sha = hashlib.sha256(f.read_bytes()).hexdigest(); n += 0 if lab else len(T); print(lab, sp, len(T), "tasks")
            if sp == "test_challenge": (W / "plans/part1.sha256").write_text(sha + "\n")
            for mt in MT:
                h = sp == "test_challenge"; q = json.load(open(PK / (f"inputs/rq/ws15/plans/ws15-{mt}.json" if h else f"inputs/rq/ws14/plans/ws14-{mt}-{sp}.json"))); ph = json.load(open(PK / (f"inputs/rq/ws15/plans/phase-ws15-{mt}.json" if h else f"inputs/rq/ws14/plans/phase-ws14-{mt}-{sp}.json")))
                ph.update(NOTE="WS20 practice run of version 5 (AUTH-105, INT-T-229); placed by the lead", auth="AUTH-105", expires="2026-12-31", split=sp, arms=list(ARMS), request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}")
                if h: ph["task_file_sha256"] = sha
                pf = f"{REL}/plans/phase-ws20-{lab}{mt}-{sp}.json"; json.dump(ph, open(PK.parents[1] / pf, "w"), indent=1)
                for A in [ARMS[:1] if lab else ARMS]:
                    p = json.loads(json.dumps(q)); a = q["arm_args"]["m3_rabk"]
                    p.update(name=f"ws20-{lab}{mt}-{sp}", split=sp, task_file=f"{REL}/plans/{lab}tasks-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws20", phase_label=("t20" if lab else "m20") + {"train": "t", "dev": "d", "test_challenge": "h"}[sp], arms=list(A), chunk=3, passes=1, arm_args={arm: a for arm in A}, est_requests_per_task={mt: {arm: 18 for arm in A}},
                             models={mt: {**q["models"][mt], "phase_file": pf, "ceiling": CEIL, "processes": {"train": 1, "dev": 1, "test_challenge": 2 if mt == "gptoss" else 1}[sp], "min_interval": 5}})
                    if h: p["task_file_sha256"] = sha
                    json.dump(p, open(W / f"plans/ws20-{lab}{mt}-{sp}.json", "w"), indent=1)
    print(n, "tasks"); print({k: v for k, v in got.items()}, "trial:", trial)


def launch(argv):
    bad = [f for f, h in json.load(open(W / "FROZEN-V5.json"))["sha256"].items() if hashlib.sha256((PK / f).read_bytes()).hexdigest() != h]
    if bad: sys.exit(f"version 5 is frozen and these files differ: {bad}; nothing was run")
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_v5.py"'), "run_launch(v5)", "exec"), g); g["main"](argv)


def run(mt, names):
    """ws13_run.run with the given plans and this file as launcher."""
    s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; b = '[D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")]'; assert s.count('"ws13_run.py"') == 1 and s.count(b) == 1
    g = {**vars(R), "W": W, "HERE": HERE, "NAMES": names}; exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws20_run.py"').replace(b, "[D.load_plan(W / f'plans/{n}') for n in NAMES]"), "ws13_run.run(ws20)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1:] or [""]; P = lambda x: sorted(f.name for f in (W / "plans").glob(x))
    if c[0] == "plan": plan()
    elif c[0] == "launch": launch(c[1:])
    elif c[0] == "trial" and c[1] in MT: run(c[1], P(f"ws20-trial-{c[1]}-*"))
    elif c[0] == "run" and c[1] in MT: run(c[1], P(f"ws20-{c[1]}-*.json"))
    else: sys.exit(__doc__)
