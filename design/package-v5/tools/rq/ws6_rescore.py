"""WS6: grade, offline, the held-out task-passes whose run folder was stopped before evaluation.json was written (no model request).

The harness grades every task of a run folder only after the folder's last task (v5_policy.py, the evaluate_tasks call near the end). When a folder is
stopped mid-way, its earlier finished tasks keep their stored AppWorld databases but get no evaluation record, and the frozen loader counts them as
failures. This script grades those tasks with the harness's own call (evaluate_tasks, include_details=True), but with save_reports=False so nothing is
written into the run folder. As a check it also re-grades up to N already-graded tasks from the same folders and compares them with the stored flag.

Usage (one process per folder, because APPWORLD_ROOT is read at import):
  ~/r3-work/venv/bin/python tools/rq/ws6_rescore.py FOLDER TASK[,TASK...] [--check TASK,...]     prints one JSON line
Driver: python3 -I tools/rq/ws6_rescore.py --drive   (reads inputs/rq/ws6/data/taskpasses.jsonl; writes inputs/rq/ws6/data/rescore.json)
"""
import json, os, pathlib, subprocess, sys

VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")


def grade(folder, tasks, check):
    run = pathlib.Path(folder).resolve()
    os.environ.update({"APPWORLD_ROOT": str(run), "PYTHON_DOTENV_DISABLED": "1"})
    from appworld.evaluator import CachedDBHandler, evaluate_tasks
    out = {"folder": folder, "graded": {}, "check": {}}
    for kind, ts in (("graded", tasks), ("check", check)):
        for t in ts:
            CachedDBHandler.reset()
            try:
                r = evaluate_tasks(task_ids=[t], experiment_name=run.name, suppress_errors=True, include_details=True, save_reports=False)["individual"][t]
                out[kind][t] = {"success": bool(r.get("success")), "num_tests": r.get("num_tests"),
                                "passes": len(r.get("passes") or []) if isinstance(r.get("passes"), list) else r.get("passes"),
                                "failures": len(r.get("failures") or []) if isinstance(r.get("failures"), list) else r.get("failures")}
            except Exception as e:
                out[kind][t] = {"error": f"{type(e).__name__}: {e}"}
    print(json.dumps(out))


def drive():
    rows = [json.loads(l) for l in open("inputs/rq/ws6/data/taskpasses.jsonl")]
    byf = {}
    for r in rows:
        if r["num_tests"] is None: byf.setdefault(r["folder"], []).append(r["task"])
    res = []
    for f, ts in sorted(byf.items()):
        try: stored = json.load(open(f + "/evaluation.json"))["individual"]
        except Exception: stored = {}
        chk = sorted(stored)[:2]
        p = subprocess.run([VENV_PY, __file__, f, ",".join(ts), "--check", ",".join(chk)], capture_output=True, text=True, timeout=900,
                           env={k: v for k, v in os.environ.items()} | {"PYTHON_DOTENV_DISABLED": "1"})
        line = [l for l in p.stdout.splitlines() if l.startswith("{")]
        o = json.loads(line[-1]) if line else {"folder": f, "error": p.stderr[-800:]}
        for t, v in o.get("check", {}).items(): v["stored_success"] = bool(stored.get(t, {}).get("success"))
        res.append(o); print(json.dumps(o)[:300], flush=True)
    json.dump(res, open("inputs/rq/ws6/data/rescore.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "--drive": drive()
    else:
        a = sys.argv[1:]; chk = a[a.index("--check") + 1].split(",") if "--check" in a and a[a.index("--check") + 1] else []
        grade(a[0], [t for t in a[1].split(",") if t], chk)
