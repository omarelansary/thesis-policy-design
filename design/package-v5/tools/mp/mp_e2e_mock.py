"""Pilot P, checkpoint 3: the end-to-end MOCK dry run (AUTH-082; plan "mock end-to-end dry run at 1 worker"). Offline: no model request, no key, no network, no spend.
Chain, on REAL train/dev tasks of the AppWorld data root and the mock model, one process at a time under `nice`, in a scratch folder (never ~/r3-work/mp-pilot):
  manifest (mp_assign) -> pre-run tautology report (mp_tautology) -> task file -> A1 mock run -> stores read from the A1 logs (mp_store) ->
  seed plan (mp_seed_rules; from GOLD stores, because a mock A1 executes no non-core tool, so its real store is empty; BOTH are reported) ->
  arm-order schedule (mp_schedule, R1) and per-wave task files -> mock runs of the seeded arms wave by wave ->
  analysis (mp_analysis, R1 and R2; mock folders are allowed only here and the report says PIPELINE TEST ONLY) -> generation lookup with a FAKE fetcher (L2).
The numbers mean nothing (the mock model is scripted); the point is that every stage reads what the stage before wrote, hashes agree, the tools array is equal in
every run, the seed block appears where the plan offers seeds, and nothing is written outside the scratch folder.
Run with the AppWorld Python: nice -n 19 ~/r3-work/venv/bin/python -B mp_e2e_mock.py --scratch DIR [--root DATA_ROOT] [--users 3] [--n 3]
"""
import argparse
import json
import os
import subprocess
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mp_analysis as AN  # noqa: E402
import mp_assign as AS  # noqa: E402
import mp_data as D  # noqa: E402
import mp_genlookup as GL  # noqa: E402
import mp_schedule as SC  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_store as ST  # noqa: E402
import mp_tasks as MT  # noqa: E402
import mp_tautology as TT  # noqa: E402
import mp_livecheck as LC  # noqa: E402

HARNESS = os.path.join(HERE, "v5_pilot_mp.py")
FORBIDDEN_DIR = os.path.expanduser("~/r3-work/mp-pilot")


def dump(path, obj):
    with open(path, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")


def run_harness(args, env, log):
    r = subprocess.run(["nice", "-n", "19", sys.executable, "-B", HARNESS] + args, capture_output=True, text=True, env=env, timeout=3600, cwd=os.path.dirname(HARNESS))
    log.append((args[1], r.returncode))
    if r.returncode != 0:
        raise SystemExit(f"harness run {args[1]} failed (rc {r.returncode}):\n{(r.stdout + r.stderr)[-2500:]}")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scratch", required=True)
    ap.add_argument("--root", default=None)
    ap.add_argument("--users", type=int, default=3)
    ap.add_argument("--n", type=int, default=3)
    ap.add_argument("--seed", type=int, default=1)
    a = ap.parse_args(argv)
    scratch = os.path.abspath(a.scratch)
    live_before = LC.snapshot()                  # AUTH-086 (audit S5): the run must leave the live folder as it was (it may exist: a finished smoke, a live run)
    if os.path.commonpath([scratch, FORBIDDEN_DIR]) == FORBIDDEN_DIR:
        raise SystemExit("the end-to-end mock run must not write into the live run folder")
    if os.path.exists(scratch) and os.listdir(scratch):
        raise SystemExit("the scratch folder must be new or empty")
    os.makedirs(scratch, exist_ok=True)
    env = {k: v for k, v in os.environ.items() if k not in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY")}   # no key can reach a child
    tasks = D.load_tasks(a.root)
    root = a.root or D.default_root()
    runs, log = os.path.join(scratch, "runs"), []
    ledger = os.path.join(scratch, "ledger.jsonl")
    base = ["--model", "mock/model", "--mock", "--runs-root", runs, "--ledger", ledger]
    out = {"scratch": scratch}

    # 1. manifest and the pre-run report
    man = AS.generate(tasks, "B2", {"beta": 4.0, "nseed": 2}, a.users, a.n, a.seed)
    AS.validate(man, tasks)
    out["manifest_sha256"] = D.write_hashed(os.path.join(scratch, "manifest.json"), man, "manifest_sha256")
    with open(os.path.join(scratch, "manifest.json")) as f:
        man = json.load(f)
    taut = TT.report(man, tasks)
    dump(os.path.join(scratch, "tautology.json"), taut)
    out["tautology_text"] = TT.format_report(taut)

    # 2. A1 over every session of the manifest
    tf_a1 = os.path.join(scratch, "tasks-a1.json")
    MT.write_task_file(tf_a1, man, 0)
    run_harness(["--tag", "a1", "--arm", "a1", "--task-file", tf_a1] + base, env, log)
    a1_dir = os.path.join(runs, "a1")

    # 3. stores: from the A1 logs (real path) and gold (to exercise the seeded arms)
    real = ST.build(man, [a1_dir], "any", allow_missing=False)
    out["real_store_entries_with_tools"] = sum(1 for ents in real["users"].values() for e in ents if e["tools"])
    gold = TT.gold_stores(man, tasks)
    cat = sorted({n for t in tasks.values() for n in t["need"]}, key=D.api_key)
    plan = R.plan_seeds(man, gold, tasks, cat, 3, {k: R.ARMS[k] for k in R.ARMS}, seed=a.seed)
    plan_path = os.path.join(scratch, "seed-plan.json")
    plan_sha = D.write_hashed(plan_path, plan, "seeds_sha256")
    arms = sorted(R.ARMS)
    out["arms"] = arms
    out["seeds_offered_sessions"] = {arm: sum(1 for r in plan["sessions"] if r["offers"][arm]) for arm in arms}

    # 4. the arm-order schedule and the waves
    sched = SC.make_schedule(man, arms, a.seed)
    dump(os.path.join(scratch, "schedule.json"), sched)
    files = SC.write_wave_task_files(os.path.join(scratch, "waves"), man, sched)
    arm_dirs = {"a1": [a1_dir]}
    for (j, arm), (path, _h) in sorted(files.items()):
        tag = f"w{j}-{arm}"
        run_harness(["--tag", tag, "--arm", arm, "--task-file", path, "--seed-plan", plan_path, "--seed-plan-sha256", plan_sha] + base, env, log)
        arm_dirs.setdefault(arm, []).append(os.path.join(runs, tag))

    # 5. checks across every run
    sha, seeds_seen, n_runs = set(), 0, 0
    for dirs in arm_dirs.values():
        for d in dirs:
            n_runs += 1
            with open(os.path.join(d, "stats.json")) as f:
                st = json.load(f)
            assert st["meta"]["mock"] is True
            for t, rec in st["tasks"].items():
                seeds_seen += rec.get("n_seeds", 0) > 0
            with open(os.path.join(d, "trace", "calls.jsonl")) as f:
                sha |= {json.loads(l).get("tools_sha") for l in f if l.strip()}
    out["runs"] = n_runs
    out["distinct_tools_sha"] = sorted(x for x in sha if x)
    assert len(out["distinct_tools_sha"]) == 1, "the tools array differs between runs"
    out["seeded_task_records_with_seeds"] = seeds_seen

    # 6. analysis (mock folders allowed here only)
    rep = AN.analyse(man, arm_dirs, B=400, allow_mock=True)
    dump(os.path.join(scratch, "analysis.json"), rep)
    out["analysis_text"] = AN.format_report(rep)
    out["contrasts"] = [c["contrast"] for c in rep["contrasts"]]

    # 7. L2 with a fake fetcher on one seeded run
    fake = lambda gid: (200, {"data": {"id": gid, "fake": True}})
    gl = GL.fetch_run(arm_dirs[arms[0]][0], fake, sleeper=lambda s: None, log=lambda s: None)
    out["genlookup_fake"] = gl

    # 8. nothing outside the scratch folder
    out["live_folder_unchanged"] = LC.snapshot() == live_before
    assert out["live_folder_unchanged"], "the live run folder changed during the mock run: " + "; ".join(LC.changes(live_before, LC.snapshot()))
    out["harness_runs"] = len(log)
    dump(os.path.join(scratch, "e2e-summary.json"), out)
    print(out["tautology_text"])
    print()
    print(out["analysis_text"])
    print()
    print(f"E2E MOCK OK: {len(log)} harness runs ({n_runs} run folders), arms {arms}, contrasts {out['contrasts']}, one tools_sha {out['distinct_tools_sha'][0][:12]}, "
          f"seed blocks in {seeds_seen} task records, genlookup (fake) {gl}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
