"""Event watcher for the two long runs (AUTH-062): D4 (GLM-5.3 on the university API) and D5 (held-out run on DeepSeek). Read-only: it only reads counters, the driver's progress file, process names and file times.
Usage: python3 -I design/package-v5/tools/watch_runs.py [--once]      (meant to be run by a Monitor; prints ONE line per event, nothing otherwise; state is kept in local/watch.state.json so that a restart does not repeat old events)
Events: WATCH up (one line when it starts), cell complete, task milestones, driver lines (exit, STOP, MISSING, waiting for the provider, terminated), DRIVER DOWN (not running, not finished, no stop file),
STALL (a harness is alive but no request row was written for too long), ERRORS (a burst of failed requests), DONE. A heartbeat file local/watch.heartbeat is rewritten every cycle (its time shows the watcher is alive).
It never opens a D5 run's AppWorld output, a task file of a test split, an evaluation report or a per-task outcome: it reads evaluation.json's list of scored ids and the aggregate counters only."""
import glob
import json
import os
import subprocess
import sys
import time

L = "design/package-v5/inputs/pilot/local"
RUNS = {
    "D4P2": dict(runs=f"{L}/runs-scads", prefix="d4p2-glm", prog=f"{L}/d4p2.progress", driver="run_scripts/d4p2_plan.sh", harness="v5_pilot_scads_glm.py", done=f"{L}/d4p2-done", cells=9, total=171,
                 stop=f"{L}/D4P2-STOP", resume="d4p2_resume.sh", stall=45 * 60, step=25),
    "D5K0": dict(runs=f"{L}/runs-d5", prefix="d5-ds-k0", prog=f"{L}/d5.progress", driver="run_scripts/d5_plan.sh", harness="v5_pilot_scads_d5.py", done=f"{L}/d5-done", cells=3, total=168,
                 stop=f"{L}/D5-STOP", resume="d5_resume.sh (with D5_ARMS=k0 in the environment)", stall=20 * 60, step=25),
}
STATE = f"{L}/watch.state.json"
HEART = f"{L}/watch.heartbeat"
PERIOD = 60


def alive(pat):
    return subprocess.run(["pgrep", "-f", pat], capture_output=True).returncode == 0


def done_tasks(c):
    n = set()
    for d in glob.glob(f"{c['runs']}/{c['prefix']}-*"):
        try:
            st = json.load(open(f"{d}/stats.json"))["tasks"]
            ev = json.load(open(f"{d}/evaluation.json"))
        except Exception:  # noqa: BLE001
            continue
        sc = set(ev["scored"]) if "scored" in ev else set(ev.get("individual", {}))
        n |= {(d.split(c["prefix"] + "-")[1].rsplit("-r", 1)[0], t) for t, r in st.items() if r.get("exception") in (None, "TaskCap") and t in sc}
    return len(n)


def last_row_age(c):
    fs = glob.glob(f"{c['runs']}/{c['prefix']}-*/trace/calls.jsonl")
    return time.time() - max((os.path.getmtime(f) for f in fs), default=0)


def recent_errors(c, secs=600):
    n = tot = 0
    for f in glob.glob(f"{c['runs']}/{c['prefix']}-*/trace/calls.jsonl"):
        if time.time() - os.path.getmtime(f) > secs:
            continue
        try:
            for r in list(map(json.loads, open(f)))[-60:]:
                tot += 1
                n += r.get("status") == "error"
        except Exception:  # noqa: BLE001
            pass
    return n, tot


def say(msg):
    print(time.strftime("%H:%MZ", time.gmtime()) + " " + msg, flush=True)


def main(once):
    try:
        S = json.load(open(STATE))
    except Exception:  # noqa: BLE001
        S = {}
    first = True
    while True:
        for k, c in RUNS.items():
            s = S.setdefault(k, dict(cells=0, milestone=0, prog_lines=0, flags={}, down=False))
            nd = done_tasks(c)
            nc = len([f for f in os.listdir(c["done"]) if f.startswith(c["prefix"]) and not f.endswith(".missing")]) if os.path.isdir(c["done"]) else 0
            drv, har = alive(c["driver"]), alive(c["harness"])
            if first:
                say(f"WATCH up {k}: {nd}/{c['total']} task runs done, {nc}/{c['cells']} cells, driver {'running' if drv else 'NOT running'}, harness {'running' if har else 'idle'}")
            if nc > s["cells"]:
                say(f"{k} cell complete: {nc} of {c['cells']} cells, {nd}/{c['total']} task runs")
            s["cells"] = nc
            if nd // c["step"] > s["milestone"]:
                say(f"{k} milestone: {nd}/{c['total']} task runs done")
            s["milestone"] = nd // c["step"]
            try:
                lines = open(c["prog"]).read().splitlines()
            except Exception:  # noqa: BLE001
                lines = []
            if first and k == "D5K0" and s["prog_lines"] == 0:
                s["prog_lines"] = len(lines)      # D5's own history is not replayed as K0 events
            for ln in lines[s["prog_lines"]:]:
                if any(w in ln for w in (" exit ", "STOP", "MISSING", "failed; waiting", "terminated", " DONE", "STOPPED")):
                    say(f"{k} driver: {ln[21:200]}")
            s["prog_lines"] = len(lines)
            finished = nc >= c["cells"]
            if finished and not s["flags"].get("done"):
                say(f"{k} DONE: all {c['cells']} cells closed; run the analysis")
                s["flags"]["done"] = True
            down = (not drv) and (not finished) and (not os.path.exists(c["stop"]))
            if down and not s["down"]:
                say(f"ALERT {k} DRIVER DOWN (not finished, no stop file): run design/package-v5/tools/run_scripts/{c['resume']}")
            s["down"] = down
            if har and drv and last_row_age(c) > c["stall"]:      # a live driver is required: a finished run's files are old by definition
                if not s["flags"].get("stall"):
                    say(f"ALERT {k} STALL: a harness is running but no request row for {int(last_row_age(c) / 60)} min")
                s["flags"]["stall"] = True
            else:
                s["flags"]["stall"] = False
            e, t = recent_errors(c)
            if e >= 4 and e * 4 >= t:
                if time.time() - s["flags"].get("err_at", 0) > 1800:
                    say(f"ALERT {k} ERRORS: {e} failed requests among the last {t} rows ({int(100 * e / max(t, 1))}%)")
                    s["flags"]["err_at"] = time.time()
        first = False
        json.dump(S, open(STATE, "w"))
        open(HEART, "w").write(time.strftime("%FT%TZ", time.gmtime()) + "\n")
        if once:
            return
        time.sleep(PERIOD)


if __name__ == "__main__":
    main("--once" in sys.argv)
