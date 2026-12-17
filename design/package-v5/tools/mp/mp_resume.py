"""Pilot P: which task records count, and what is left to run (INT-T-157, checkpoint-4 task 4). Offline; no model request; no network.
Every attempt of a set of tasks runs in its OWN run directory (a rerun inside one directory would merge tool lists and calls). This module reads the run directories
written by `v5_pilot_mp.py` and decides, per task, one of:
  valid          the record's exception is None or TaskCap AND the task has an entry in evaluation.json (or in its per_task_errors: the evaluator itself failed, which a rerun
                 does not fix). A run killed before its evaluation leaves records without evaluation: they are NOT valid, the driver runs those tasks again.
  unplaceable    the record's exception is SeedUnplaceable: a seed of the plan could not be placed, no request was made, the task counts as MISSING in this arm and is listed.
                 It is settled (never rerun): the same plan would fail the same way.
  interrupted    exception Hold or Stop (throttling, a stop, a memory wait): not a failure of the task; no attempt is counted.
  failed         any other exception (counts as an attempt; after `max_attempts` the driver gives the task up and lists it).
  unevaluated    a clean record whose run never reached its evaluation (killed): not valid, not an attempt of the task.
WHICH RECORD COUNTS when a task has several valid ones (a run that was killed after the evaluation and rerun, a manual rerun): the FIRST complete one: runs are ordered by
the `started` time of their run-meta (ties by directory name); the first record that has an evaluation entry wins, and the others are listed as unused. Analysis and the
store builder apply the same rule through `pick_first_complete`, so they cannot disagree with the driver.
"""
import json
import os
import sys

sys.dont_write_bytecode = True
VALID_EXC = (None, "TaskCap")


def _json(path):
    with open(path) as f:
        return json.load(f)


def read_stats(d):
    """(stats, None) or (None, reason): a missing or unreadable stats.json (a run killed while writing it) is reported, never guessed."""
    p = os.path.join(d, "stats.json")
    if not os.path.exists(p):
        return None, "no stats.json"
    try:
        return _json(p), None
    except (ValueError, OSError) as e:
        return None, f"stats.json unreadable ({type(e).__name__})"


def read_evaluation(d):
    p = os.path.join(d, "evaluation.json")
    if not os.path.exists(p):
        return None
    try:
        return _json(p)
    except (ValueError, OSError):
        return None


def started(d):
    try:
        return str((_json(os.path.join(d, "run-meta.json")) or {}).get("started") or "")
    except (ValueError, OSError):
        return ""


def ordered_dirs(dirs):
    """Run directories in the order that decides which record counts: start time, then name; a directory listed twice counts once."""
    seen, out = set(), []
    for d in dirs:
        r = os.path.realpath(d)
        if r not in seen:
            seen.add(r)
            out.append(d)
    return sorted(out, key=lambda d: (started(d), os.path.basename(os.path.normpath(d))))


def task_states(d):
    """{task: {"status": ..., "rec": the stats record}} for one run directory; {} with a reason when its stats cannot be read."""
    stats, why = read_stats(d)
    if stats is None:
        return {}, why
    ev = read_evaluation(d)
    individual = (ev or {}).get("individual", {}) or {}
    errors = (ev or {}).get("per_task_errors", {}) or {}
    out = {}
    for t, rec in (stats.get("tasks") or {}).items():
        exc = rec.get("exception")
        if exc in VALID_EXC:
            status = "valid" if (t in individual or t in errors) else "unevaluated"
        elif exc == "SeedUnplaceable":
            status = "unplaceable"
        elif exc in ("Hold", "Stop"):
            status = "interrupted"
        else:
            status = "failed"
        out[t] = {"status": status, "rec": rec}
    return out, None


def settle(dirs, tasks=None, max_attempts=3):
    """Per-task settlement over the run directories of ONE arm (and one population).
    Returns {"valid": {task: dir}, "unused": {task: [dirs]}, "unplaceable": {task: dir}, "failed_attempts": {task: n}, "given_up": [task], "unreadable": {dir: why}}.
    With `tasks`, only those tasks are considered."""
    want = set(tasks) if tasks is not None else None
    valid, unused, unpl, attempts, unreadable = {}, {}, {}, {}, {}
    for d in ordered_dirs(dirs):
        states, why = task_states(d)
        if why and os.path.isdir(d) and os.path.exists(os.path.join(d, "run-meta.json")):
            unreadable[d] = why
        for t, st in states.items():
            if want is not None and t not in want:
                continue
            s = st["status"]
            if s == "valid":
                if t in valid:
                    unused.setdefault(t, []).append(d)
                else:
                    valid[t] = d
            elif s == "unplaceable":
                unpl.setdefault(t, d)
            elif s == "failed":
                attempts[t] = attempts.get(t, 0) + 1
    unpl = {t: d for t, d in unpl.items() if t not in valid}
    given_up = sorted(t for t, n in attempts.items() if n >= max_attempts and t not in valid and t not in unpl)
    return {"valid": valid, "unused": unused, "unplaceable": unpl, "failed_attempts": attempts, "given_up": given_up, "unreadable": unreadable}


def remaining(dirs, tasks, max_attempts=3):
    """The tasks of `tasks` (in their given order) that still need a run: no valid record, not unplaceable, not given up."""
    s = settle(dirs, tasks, max_attempts)
    done = set(s["valid"]) | set(s["unplaceable"]) | set(s["given_up"])
    return [t for t in tasks if t not in done], s


def pick_first_complete(cands):
    """cands: [(dir, rec, has_evaluation)] in the order of ordered_dirs. The first candidate with an evaluation wins; without any, the first. Returns (chosen, unused)."""
    if not cands:
        return None, []
    for i, c in enumerate(cands):
        if c[2]:
            return c, cands[:i] + cands[i + 1:]
    return cands[0], cands[1:]
