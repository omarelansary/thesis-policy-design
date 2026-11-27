"""AUTH-067: do the two AppWorld scoring functions agree? The dev studies scored each task with evaluate_tasks(..., include_details=True); the D5 harness scores with evaluate_task(..., save_report=False) after CachedDBHandler.reset().
This re-scores the tasks of ONE FINISHED DEV run from its stored AppWorld outputs both ways and compares both with the success flag stored at the time. No model request; no report is written; dev tasks only.
Usage: ~/r3-work/venv/bin/python design/package-v5/tools/check_scoring_functions.py RUN_FOLDER      (a folder of runs-scads, e.g. .../runs-scads/d4-glm-a1-c0; run it once per folder)"""
import json, os, pathlib, sys
run = pathlib.Path(sys.argv[1]).resolve()
os.environ.update({"APPWORLD_ROOT": str(run), "PYTHON_DOTENV_DISABLED": "1"})
from appworld.evaluator import CachedDBHandler, evaluate_task, evaluate_tasks
ev = json.load(open(run / "evaluation.json"))["individual"]
exp = run.name
n = ab = as_ = bs = 0
for tid, stored in ev.items():
    CachedDBHandler.reset()
    a = bool(evaluate_task(task_id=tid, experiment_name=exp, suppress_errors=True, save_report=False).success)
    CachedDBHandler.reset()
    b = bool(evaluate_tasks(task_ids=[tid], experiment_name=exp, suppress_errors=True, include_details=True, save_reports=False)["individual"][tid]["success"])
    CachedDBHandler.reset()
    s = bool(stored.get("success"))
    n += 1; ab += a == b; as_ += a == s; bs += b == s
print(f"{exp}: {n} tasks | evaluate_task = evaluate_tasks: {ab} | evaluate_task = stored flag: {as_} | evaluate_tasks = stored flag: {bs}", flush=True)
