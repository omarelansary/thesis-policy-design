"""Evaluate, offline and without any model request, the tasks whose run process ended before the harness wrote evaluation.json.

Why (2026-12-13): v5_phasec.py evaluates only at the end of a process. A process that was stopped (429 stop flag, two failed calls, SIGTERM at a window close or a cap change) has finished tasks with saved outputs but no evaluation entry, and stagec_analysis.py read the missing entry as a failure.
This script runs the same appworld evaluator, on the saved outputs of the run folder, for tasks that finished (exception None or TaskCap) and have no entry, and writes the result into the run's evaluation.json under the same keys (plus "offline_evaluated": [task ids]). Existing entries are never overwritten.

Usage (needs the AppWorld environment):  ~/r3-work/venv/bin/python tools/stagec_eval_missing.py RUN_DIR [RUN_DIR ...] [--check N]
  --check N   validation mode: re-evaluate N tasks that already have an entry, print stored against recomputed success, write nothing.
"""
import json, os, sys

args = [a for a in sys.argv[1:] if not a.startswith("--")]
check = int(sys.argv[sys.argv.index("--check") + 1]) if "--check" in sys.argv else 0
if check: args = [a for a in args if a != str(check)]
for run in args:
    run = os.path.abspath(run); tag = os.path.basename(run)
    os.environ["APPWORLD_ROOT"] = run; os.environ["PYTHON_DOTENV_DISABLED"] = "1"
    from appworld.evaluator import evaluate_tasks   # noqa: E402  (after APPWORLD_ROOT is set)
    try: stats = json.load(open(run + "/stats.json"))["tasks"]
    except Exception: print(tag, "no stats.json; skipped"); continue
    try: ev = json.load(open(run + "/evaluation.json"))
    except Exception: ev = {"individual": {}, "per_task_errors": {}}
    ev.setdefault("individual", {}); ev.setdefault("per_task_errors", {})
    done = [t for t, r in stats.items() if r.get("exception") in (None, "TaskCap")]
    if check:
        have = [t for t in done if t in ev["individual"]][:check]
        for t in have:
            new = evaluate_tasks(task_ids=[t], experiment_name=tag, suppress_errors=True, include_details=True, save_reports=False)["individual"][t]
            print(tag, t, "stored", bool(ev["individual"][t].get("success")), "recomputed", bool(new.get("success")))
        continue
    todo = [t for t in done if t not in ev["individual"]]
    got = []
    for t in todo:
        try:
            ev["individual"][t] = evaluate_tasks(task_ids=[t], experiment_name=tag, suppress_errors=True, include_details=True, save_reports=True)["individual"][t]; got.append(t)
        except Exception as e:
            ev["per_task_errors"][t] = f"{type(e).__name__}: {e}"
    if got or todo:
        ev["offline_evaluated"] = sorted(set(ev.get("offline_evaluated", [])) | set(got))
        open(run + "/evaluation.json", "w").write(json.dumps(ev, indent=1, default=str))
    print(tag, "finished tasks", len(done), "missing", len(todo), "evaluated now", len(got), "successes among them", sum(bool(ev["individual"][t].get("success")) for t in got))
