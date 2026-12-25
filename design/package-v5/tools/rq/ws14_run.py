#!/usr/bin/env python3
"""WS14: default agent, v0, version 2 and version 3 side by side on all practice tasks (protocol: inputs/rq/ws14/PROTOCOL-2026-12-25.md). Same driver and launcher as ws13_run.py; harness tools/v5_policy_cmp.py.
  ws14_run.py plan          write plans and phase files (offline; refuses to overwrite)
  ws14_run.py run MODEL     dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws14"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws14"
import ws13_run as R
ARMS = ["a1", "pol_nocon", "m2_rabc", "m3_rabk"]; CEIL = 40000; SRC = {"dsflash": "ws10", "glmflash": "ws10", "gptoss": "ws9"}


def plan():
    if list((W / "plans").glob("ws14-*")): sys.exit("plans exist; nothing was changed")
    for sp in ("train", "dev"):
        src, tst = (json.load(open(PK / f"inputs/rq/ws8/plans/tasks-{sp}-{k}.json")) for k in ("source", "test")); T = set(src["tasks"] + tst["tasks"]); K = sorted({t.split("_")[0] for t in T}, key=lambda k: hashlib.sha256(("ws14" + k).encode()).hexdigest()); ids = [f"{k}_{i}" for k in K for i in (1, 2, 3)]; assert set(ids) == T and len(ids) == len(T)
        json.dump({"split": sp, "kind": "comparison", "rule": "whole kinds in hash order; _1 = new kind of task (no memory), _2 and _3 = repeated kind", "tasks": ids}, open(W / f"plans/tasks-{sp}.json", "w"), indent=1); print(sp, len(K), "kinds", len(ids), "tasks")
        for mt, ws in SRC.items():
            q = json.load(open(PK / f"inputs/rq/{ws}/plans/{ws}-{mt}-{sp}.json")); ph = json.load(open(PK / f"inputs/rq/{ws}/plans/phase-{ws}-{mt}-{sp}.json")); v0 = q["arm_args"]["pol_nocon"]; mem = v0 + ["--mem-file", f"design/package-v5/inputs/rq/ws8/plans/mem-{mt}-pol_mtool.json"]
            if "m2_rabc" in q["arm_args"]: assert q["arm_args"]["m2_rabc"] == mem
            ph.update(NOTE="WS14 comparison of the versions on practice tasks (AUTH-093 as extended, INT-T-200, INT-T-201); placed by the lead", arms=ARMS, request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}"); json.dump(ph, open(W / f"plans/phase-ws14-{mt}-{sp}.json", "w"), indent=1)
            mod = {**q["models"][mt], "phase_file": f"{REL}/plans/phase-ws14-{mt}-{sp}.json", "ceiling": CEIL, "processes": 2}
            q.update(name=f"ws14-{mt}-{sp}", task_file=f"{REL}/plans/tasks-{sp}.json", runs_root="design/package-v5/inputs/pilot/local/runs-ws14", phase_label=f"m14{sp[0]}", arms=ARMS, chunk=3, passes=1, models={mt: mod}, arm_args={"a1": [], "pol_nocon": v0, "m2_rabc": mem, "m3_rabk": mem}, est_requests_per_task={mt: {a: 14 for a in ARMS}})
            json.dump(q, open(W / f"plans/ws14-{mt}-{sp}.json", "w"), indent=1)


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_cmp.py"'), "run_launch(cmp)", "exec"), g); g["main"](argv)


def run(mt):
    """ws13_run.run with this test's plans and this file as launcher."""
    s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; assert s.count('"ws13_run.py"') == 1 and s.count("plans/ws13-") == 1
    g = {**vars(R), "W": W, "HERE": HERE}; exec(compile("def run(mt):" + s.replace('"ws13_run.py"', '"ws14_run.py"').replace("plans/ws13-", "plans/ws14-"), "ws13_run.run(ws14)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""; plan() if c == "plan" else run(sys.argv[2]) if c == "run" else launch(sys.argv[2:]) if c == "launch" else sys.exit(__doc__)
