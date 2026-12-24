#!/usr/bin/env python3
"""Module D, analysis without any model request: what happens when a kept program that takes NO argument is simply run on the later tasks of its kind (variants _2 and _3)?
The benchmark's grader judges the result; it is used for this analysis only, never for the decision to keep a program. Train and dev tasks.
  ws11_replay.py all            writes inputs/rq/ws11/replay-no-arguments.json
  ws11_replay.py one FILE       internal (AppWorld python)"""
import concurrent.futures as cf, json, os, pathlib, shutil, subprocess, sys
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws11"; VENV = os.path.expanduser("~/r3-work/venv/bin/python"); ROOT = os.path.expanduser("~/r3-work/aw-root")
TAIL = '''
try:
    _a = run(ARGS)
    _r = supervisor__complete_task(answer=_a) if _a is not None else supervisor__complete_task()
    print("##ok")
except Exception as _e:
    print("##error", type(_e).__name__, str(_e)[:300])
'''


def one(path):
    q = json.load(open(path)); from appworld import AppWorld, update_root; update_root(os.environ["APPWORLD_ROOT"])
    with AppWorld(task_id=q["task"], experiment_name=q["exp"], random_seed=100, raise_on_extra_parameters=True, include_direct_functions=True, direct_function_separator="__") as w:
        out = w.execute(q["code"] + TAIL.replace("ARGS", repr(q.get("args", {})))); ev = w.evaluate(); print("##R" + json.dumps({"ran": "##ok" in out, "out": out[-300:], "right": bool(ev.success)}))


def job(k):
    mt, s, i, code, *a = k; t = f"{s}_{i}"; tag = f"replay-{mt}-{t}"; f = W / f"programs/{tag}.json"; f.write_text(json.dumps({"task": t, "code": code, "exp": tag, "args": a[0] if a else {}})); tmp = W / f"programs/root-{tag}"; tmp.mkdir(exist_ok=True)
    for x in os.listdir(ROOT):
        if x != "experiments" and not (tmp / x).exists(): os.symlink(f"{ROOT}/{x}", tmp / x)
    p = subprocess.run([VENV, "-I", str(HERE / "ws11_replay.py"), "one", str(f)], capture_output=True, text=True, timeout=300, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "APPWORLD_ROOT": str(tmp)}, cwd=str(tmp)); f.unlink(); shutil.rmtree(tmp, ignore_errors=True)
    L = [l for l in p.stdout.splitlines() if l.startswith("##R")]; return {"model": mt, "task": t, **(json.loads(L[-1][3:]) if L else {"ran": None, "right": None, "out": p.stderr[-300:]})}


if __name__ == "__main__":
    if sys.argv[1:2] == ["one"]: one(sys.argv[2])
    elif sys.argv[1:] == ["all"]:
        sys.path.insert(0, str(HERE)); import ws8_memory as M
        K = [(mt, t.split("_")[0], i, r["code"]) for mt in ("dsflash", "glmflash") for t, r in json.load(open(W / f"programs/{mt}.json")).items() if r["kept"] and not r["args_here"] for i in (1, 2, 3)]
        with cf.ThreadPoolExecutor(3) as ex: R = list(ex.map(job, K))
        for r in R: r["same_text"] = M.instr(r["task"]) == M.instr(r["task"].split("_")[0] + "_1")
        json.dump(R, open(W / "replay-no-arguments.json", "w"), indent=1)
        for mt in ("dsflash", "glmflash"):
            own = [r for r in R if r["model"] == mt and r["task"].endswith("_1")]; print(mt, "own task right", sum(bool(r["right"]) for r in own), "of", len(own))
            for st in (True, False):
                X = [r for r in R if r["model"] == mt and not r["task"].endswith("_1") and r["same_text"] == st]; print("   later tasks,", "same wording" if st else "other wording", len(X), "| right", sum(bool(r["right"]) for r in X), "| ran without error but wrong", [r["task"] for r in X if r["ran"] and not r["right"]], "| stopped with an error", [r["task"] for r in X if not r["ran"]])
    else: sys.exit(__doc__)
