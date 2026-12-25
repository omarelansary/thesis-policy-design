#!/usr/bin/env python3
"""WS15: version 3 on held-out part 1 (protocol: inputs/rq/ws15/PROTOCOL-2026-12-26.md; AUTH-094). Same driver and launcher as ws14_run.py; harness tools/v5_policy_heldout1.py.
  ws15_run.py plan        write plans and phase files (offline; refuses to overwrite)
  ws15_run.py run MODEL   dsflash | glmflash | gptoss; resumable; start from the repository root"""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws15"; sys.path.insert(0, str(HERE)); REL = "design/package-v5/inputs/rq/ws15"; PART1 = "1f0df6b7a64d86ab504ffa422966843d626055e0dd69d188f3ffc3bda6ced18c"
import ws13_run as R
ARM, CEIL = "m3_rabk", 10000


def plan():
    if list((W / "plans").glob("ws15-*")): sys.exit("plans exist; nothing was changed")
    assert hashlib.sha256((W / "plans/heldout-part1.json").read_bytes()).hexdigest() == PART1
    for mt in ("dsflash", "glmflash", "gptoss"):
        q = json.load(open(PK / f"inputs/rq/ws14/plans/ws14-{mt}-train.json")); ph = json.load(open(PK / f"inputs/rq/ws14/plans/phase-ws14-{mt}-train.json")); f = f"{REL}/plans/phase-ws15-{mt}.json"
        ph.update(NOTE="WS15 version 3 on held-out part 1 only (AUTH-094, INT-T-210); placed by the lead", auth="AUTH-094", expires="2026-12-31", split="test_challenge", task_file_sha256=PART1, arms=[ARM], request_ceiling=CEIL, phase_dir=f"{REL}/live/phase-{mt}"); json.dump(ph, open(W / f"plans/phase-ws15-{mt}.json", "w"), indent=1)
        q.update(name=f"ws15-{mt}", split="test_challenge", task_file=f"{REL}/plans/heldout-part1.json", task_file_sha256=PART1, runs_root="design/package-v5/inputs/pilot/local/runs-ws15", phase_label="h1", arms=[ARM], chunk=3, passes=1, models={mt: {**q["models"][mt], "phase_file": f, "ceiling": CEIL, "processes": 4}},
                 arm_args={ARM: ["--history-file", "design/package-v5/inputs/rq/train-history-v0.json", "--policy-mode", "v0", "--mem-file", f"{REL}/plans/mem-{mt}-part1.json"]}, est_requests_per_task={mt: {ARM: 18}})
        json.dump(q, open(W / f"plans/ws15-{mt}.json", "w"), indent=1); print(mt, "plan written")


def launch(argv):
    s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1; g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}
    exec(compile(s.replace('"tools/v5_policy.py"', '"tools/v5_policy_heldout1.py"'), "run_launch(heldout1)", "exec"), g); g["main"](argv)


def run(mt):
    """ws13_run.run with this test's one plan and this file as launcher."""
    s = (HERE / "ws13_run.py").read_text().split("def run(mt):")[1].split("def launch(")[0]; a, b = '"ws13_run.py"', 'D.load_plan(W / f"plans/ws13-{mt}-{sp}.json") for sp in ("train", "dev")'; assert s.count(a) == 1 and s.count(b) == 1
    g = {**vars(R), "W": W, "HERE": HERE}; exec(compile("def run(mt):" + s.replace(a, '"ws15_run.py"').replace(b, 'D.load_plan(W / f"plans/ws15-{mt}.json")').replace("P = [D.load_plan", "P = [D.load_plan"), "ws13_run.run(ws15)", "exec"), g); g["run"](mt)


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""; plan() if c == "plan" else run(sys.argv[2]) if c == "run" else launch(sys.argv[2:]) if c == "launch" else sys.exit(__doc__)
