"""Pilot P: the resumable run driver (INT-T-157, checkpoint-4 tasks 4, 5, 6, 9). It RUNS NOTHING by itself in the build: the tests use a fake harness or the mock harness.
A live use needs the human's written go and a new AUTH row (the harness refuses without a go file); this file only orders, restarts and records.

What it does, in the human's run order (2026-12-17):
  step a1                 A1 ONCE on all 147 train+dev tasks (shared by every population);
  steps primary-<pop>     the four primary arms (m_own, m_plc, m_rand, m_orac) on population <pop> (beta 8 first, then beta 0); a report is written at the end and the run CONTINUES;
  steps optall-<pop>      m_all (every earlier tool of the user, no cap) and m_plc_all (its matched placebo), right after the primary arms, beta 8 before beta 0;
  steps opt2-<pop>        m_task, m_gate70c2, m_plc_task, m_plc_own, beta 8 before beta 0 (m_plc_fam needs scheme A: not run);
  steps optgate-<pop>     m_gate and m_plc_gate, LAST, beta 8 before beta 0 (AUTH-086, INT-T-162: in all 12 of 12 sessions of smoke 2 m_gate offered exactly the tools of m_own, theta 0.35 is "not a gate",
                          so the pair mostly repeats the primary pair; the move was decided from the deterministic seed plan, before any outcome; the $35 cap may cut this last group).
  After every step the run folder is backed up to a second local folder (L3).
Resumable everywhere: all progress is read from the run directories (mp_resume), not from a counter. A restart runs only the tasks that have no valid record; every attempt is a
NEW run directory `<pop>-<arm>-w<wave>-<n>` (chunks of at most `chunk_tasks` tasks, so a kill loses at most one chunk); the analysis and the store builder merge the directories
and count the first complete record of a task. A task that fails `max_attempts` times with an exception is given up and listed.
Exactly one harness process at a time: the driver holds `driver.lock` for its whole life and the harness holds `harness.lock`. Before every launch the driver checks the available
memory against `mem_floor_mb` and waits below it; the harness checks again before every task (exit 6) and the driver waits and starts again.
Harness exit codes: 0 done; 3 stop (hard cap, spend anomaly, wrong provider, refused endpoint: STOPS THE DRIVER and is reported to the human); 4 two task exceptions in a row
(retried; no progress three times stops the driver); 5 hold (throttling or outage: the driver waits `hold_wait_s`, clears HOLD.json and resumes; after `max_holds` in a row it exits
leaving HOLD.json); 6 memory below the floor (waits); 7 stop requested by a signal (the driver exits). SIGINT/SIGTERM to the driver are forwarded: the harness finishes its task first.
The seed plans exist only after the shared A1 run (they are built from the A1 logs), so the go file cannot name their hashes in advance: after step a1 the driver builds the stores and
plans, writes AWAITING-GO.json with the hashes and exits (code 10) unless the go file already lists them; the lead adds them to the go file and the driver is started again.

Pauses (AUTH-087): `run --stop-after-step <step-id>` stops the driver, with exit code 0 and the log line `PAUSE: step <id> done`, once that step is done and its records are
written; the next start resumes at the next step. A stop after a step that was already done pauses at once and runs nothing. `status` reads the driver state and the ledger and
prints, per step, done / partly done / not started, the task-runs valid of planned, the dollars spent of the cap, the last exit code and the holds in a row (no outcome numbers).
"""
import argparse
import datetime
import random
import hashlib
import json
import os
import signal
import subprocess
import sys
import time

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mp_backup as BK  # noqa: E402
import mp_budget as MPB  # noqa: E402
import mp_data as D  # noqa: E402
import mp_resources as RES  # noqa: E402
import mp_resume as RS  # noqa: E402
import mp_schedule as SC  # noqa: E402
import mp_seed_rules as R  # noqa: E402
import mp_store as ST  # noqa: E402

HARNESS = os.path.join(HERE, "v5_pilot_mp.py")
LIVE_DIR = os.path.expanduser("~/r3-work/mp-pilot")
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
PRIMARY = ["m_own", "m_plc", "m_rand", "m_orac"]
OPT_FIRST = ["m_gate", "m_plc_gate"]
OPT_ALL = ["m_all", "m_plc_all"]          # INT-T-157 add-on: hand over every earlier tool, and its matched placebo; right after the primary arms (AUTH-086)
OPT_REST = ["m_task", "m_gate70c2", "m_plc_task", "m_plc_own"]          # m_plc_fam needs scheme A (home families): not run
CONTROL_N = 20                      # F2 (CP4 audit): the fixed set of A1 control tasks
CONTROL_SEED = 20261217             # drawn by a seeded random draw BEFORE the run, never from outcomes; the seed and the list are hashed into the plan; the human fixes it at pre-registration
EXIT = {"done": 0, "stopped": 3, "held": 5, "memory": 6, "signal": 7, "awaiting_go": 10, "no_progress": 11, "stopped_for_test": 12, "go_incomplete": 13}


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def sha256_text(t):
    return hashlib.sha256(t.encode()).hexdigest()


def dump(path, obj):
    tmp = path + ".tmp"
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, sort_keys=True)
        f.write("\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, path)


def load(path):
    with open(path) as f:
        return json.load(f)


# ---------------------------------------------------------------- the plan
def default_steps(pops, primary=PRIMARY, opt_first=OPT_FIRST, opt_rest=OPT_REST, opt_all=OPT_ALL, controls=True):
    """The human's run order (revised 2026-12-18, AUTH-086): A1; primary; m_all + m_plc_all; m_task, m_gate70c2, m_plc_task, m_plc_own; m_gate + m_plc_gate LAST (`opt_first` is the
    m_gate pair; the name is kept). `controls`: after each group (both populations done) a re-run of A1 on the fixed control tasks (F2): ctl1 after the primary arms, ctl2 after
    m_all / m_plc_all, ctl3 after the rest, ctl4 after the m_gate pair (the end)."""
    steps = [{"id": "a1", "kind": "a1"}]
    groups = [("primary", primary, True), ("optall", opt_all, False), ("opt2", opt_rest, False), ("optgate", opt_first, False)]
    for j, (gid, arms, report) in enumerate(groups, 1):
        steps += [{"id": f"{gid}-{p}", "kind": "arms", "pop": p, "arms": list(arms), **({"report": True} if report else {})} for p in pops]
        if controls:
            steps.append({"id": f"ctl{j}", "kind": "control", "prefix": f"ctl{j}", "after": f"{gid}-{pops[-1]}"})
    return steps


def a1_task_ids_for(root, scope, manifest_paths):
    tasks = D.load_tasks(root)
    if scope == "all":
        return sorted(tasks)
    ids = set()
    for p in manifest_paths:
        man = load(p)
        ids |= {s["task"] for u in man["users"] for s in u["sessions"]}
    return sorted(ids)


def draw_control(task_ids, n=CONTROL_N, seed=CONTROL_SEED):
    """The fixed control set: a seeded random draw of n of the A1 tasks (all of them if there are fewer), sorted. Hashed into the plan."""
    ids = sorted(task_ids)
    if n <= 0:
        return []
    return sorted(random.Random(f"pilotP-control-tasks|{seed}").sample(ids, min(n, len(ids))))


def make_plan(populations, model, provider, base, price, root=None, a1_scope="all", m=3, block_mode="defs", gate="any", seed=1, chunk_tasks=5, mem_floor_mb=2000,
              hold_wait_s=1800, max_holds=8, max_attempts=3, hard_cap=MPB.HARD_CAP_MAX, report_at=MPB.REPORT_AT_DEFAULT, retry_wait_s=70.0, steps=None, backup_dir=None, preset="full", control_n=CONTROL_N, control_seed=CONTROL_SEED):
    """`populations` = {label: manifest path}. Returns the plan dict (hashed). Nothing is run or written."""
    pops = {}
    for label, path in populations.items():
        man = load(path)
        if not D.check_hashed(man, "manifest_sha256"):
            raise ValueError(f"{label}: the manifest hash does not match its content")
        pops[label] = {"manifest": os.path.abspath(path), "manifest_sha256": man["manifest_sha256"], "scheme": man.get("scheme"), "U": man.get("U"), "n": man.get("n")}
    ctl_tasks = draw_control(a1_task_ids_for(root, a1_scope, [p["manifest"] for p in pops.values()]), control_n, control_seed) if preset != "smoke" else []
    body = {"kind": "pilot-P run plan", "model": model, "provider": provider, "base": base, "price": price, "data_root": os.path.abspath(root) if root else None,
            "a1_scope": a1_scope, "m": m, "block_mode": block_mode, "gate": gate, "seed": seed, "chunk_tasks": chunk_tasks, "mem_floor_mb": mem_floor_mb,
            "hold_wait_s": hold_wait_s, "max_holds": max_holds, "max_attempts": max_attempts, "hard_cap": hard_cap, "report_at": report_at, "retry_wait_s": retry_wait_s,
            "backup_dir": os.path.abspath(backup_dir) if backup_dir else None, "populations": pops,
            "control": {"n": control_n, "seed": control_seed, "tasks": ctl_tasks, "tasks_sha256": D.sha256_bytes(D.canonical(ctl_tasks))},
            "steps": steps or (smoke_steps(sorted(pops)[0]) if preset == "smoke" else default_steps(sorted(pops, reverse=True), controls=bool(ctl_tasks)))}
    for s in body["steps"]:
        if s["kind"] == "control" and not ctl_tasks:
            raise ValueError(f"step {s['id']}: the plan has no control tasks")
        if s["kind"] == "arms":
            if s["pop"] not in pops:
                raise ValueError(f"step {s['id']}: unknown population {s['pop']}")
            for a in s["arms"]:
                if a not in R.ARMS and a not in R.OPTIONAL_ARMS:
                    raise ValueError(f"step {s['id']}: unknown arm {a}")
    MPB.check_caps(report_at, hard_cap)
    return {**body, "plan_sha256": D.sha256_bytes(D.canonical(body))}


def a1_prefix(plan):
    """Run-directory prefix of the shared A1 runs (the smoke plan uses its own, so its A1 never mixes with the main run's)."""
    return next((s.get("prefix") or "a1" for s in plan["steps"] if s["kind"] == "a1"), "a1")


def smoke_steps(pop, arms=None):
    """Step 0 of the human's order: one user, every arm, with its own A1 (prefix smoke-a1)."""
    return [{"id": "a1", "kind": "a1", "prefix": "smoke-a1"},
            {"id": "smoke-arms", "kind": "arms", "pop": pop, "arms": list(arms or (PRIMARY + OPT_ALL + OPT_REST + OPT_FIRST))}]


def plan_arms(plan, pop):
    """Every seeded arm that any step runs on `pop`: the seed plan of the population covers all of them (one hash per population)."""
    return sorted({a for s in plan["steps"] if s["kind"] == "arms" and s["pop"] == pop for a in s["arms"]})


# ---------------------------------------------------------------- paths
class Paths:
    def __init__(self, state_dir, mock):
        self.state = os.path.abspath(state_dir)
        self.mock = mock
        self.runs = os.path.join(self.state, "runs")
        self.work = os.path.join(self.state, "work")
        self.ledger = os.path.join(self.state, "ledger-mock.jsonl" if mock else "ledger.jsonl")
        self.ledger_arg = os.path.join(self.state, "ledger.jsonl")
        self.driver_state = os.path.join(self.state, "driver-state.json")
        self.hold = os.path.join(self.state, "HOLD.json")

    def pop_dir(self, pop):
        return os.path.join(self.work, f"pop-{pop}")

    def step_dir(self, step):
        return os.path.join(self.work, f"step-{step}")

    def run_dirs(self, prefix):
        if not os.path.isdir(self.runs):
            return []
        return sorted(os.path.join(self.runs, n) for n in os.listdir(self.runs) if n.startswith(prefix) and os.path.isdir(os.path.join(self.runs, n)))


# ---------------------------------------------------------------- preparing the artifacts that do not depend on A1
def all_task_ids(plan):
    return a1_task_ids_for(plan["data_root"], plan["a1_scope"], [pop["manifest"] for pop in plan["populations"].values()])


def write_once(path, obj):
    """Write a JSON artifact; if it exists it must be identical (an artifact that changed between sessions is an error, not an overwrite)."""
    if os.path.exists(path):
        if D.canonical(load(path)) != D.canonical(obj):
            raise RuntimeError(f"{path} exists and differs from what the plan produces: refusing to overwrite")
        return path
    dump(path, obj)
    return path


def prepare(plan, paths):
    """Task files and schedules (deterministic from the plan). Returns {"a1": task file, step id: {(wave, arm): task file}} and writes them under work/."""
    out = {}
    a1 = {"kind": "pilot-P task file (a1, shared)", "scope": plan["a1_scope"], "tasks": all_task_ids(plan), "k": {}}
    out["a1"] = write_once(os.path.join(paths.step_dir("a1"), "tasks-a1.json"), a1)
    for s in plan["steps"]:
        if s["kind"] == "control":       # F2: A1 again on the fixed control tasks; own run directories ctl<j>; never the baseline of anything
            ctl = {"kind": "pilot-P task file (a1 drift control)", "control_tasks_sha256": plan["control"]["tasks_sha256"], "tasks": list(plan["control"]["tasks"]), "k": {}}
            out[s["id"]] = write_once(os.path.join(paths.step_dir(s["id"]), "tasks-control.json"), ctl)
            continue
        if s["kind"] != "arms":
            continue
        man = load(plan["populations"][s["pop"]]["manifest"])
        sched = SC.make_schedule(man, s["arms"], plan["seed"])
        d = paths.step_dir(s["id"])
        write_once(os.path.join(d, "schedule.json"), sched)
        files = SC.write_wave_task_files(os.path.join(d, "waves"), man, sched)
        out[s["id"]] = {f"{j}|{a}": p for (j, a), (p, _h) in sorted(files.items())}
    return out


def needed_hashes(plan, paths, files):
    """Everything the go file must name before the run (the seed-plan hashes are added after the A1 step)."""
    tf = {os.path.basename(files["a1"]) + "(a1)": D.sha256_file(files["a1"])}
    for s in plan["steps"]:
        if s["kind"] == "control":
            tf[f"{s['id']}(control)"] = D.sha256_file(files[s["id"]])
        elif s["kind"] == "arms":
            for key, p in files[s["id"]].items():
                tf[f"{s['id']}/{key}"] = D.sha256_file(p)
    return {"task_file_sha256": sorted(set(tf.values())), "harness_sha256": D.sha256_file(HARNESS), "by_file": tf}


def go_problems(go, plan, paths, files, need_plans=None):
    """What the go file lacks for this plan (empty = complete). Plan hashes are checked only when `need_plans` ({pop: sha}) is given."""
    p = []
    h = needed_hashes(plan, paths, files)
    have = {str(x).lower() for x in (go.get("task_file_sha256") if isinstance(go.get("task_file_sha256"), list) else [go.get("task_file_sha256")])}
    miss = [k for k, v in h["by_file"].items() if v.lower() not in have]
    if miss:
        p.append(f"task_file_sha256 lacks {len(miss)} task files, e.g. {miss[:3]}")
    if str(go.get("harness_sha256", "")).lower() != h["harness_sha256"].lower():
        p.append("harness_sha256 is not the current harness")
    if need_plans:
        sp = go.get("seed_plan_sha256")
        have_p = {str(x).lower() for x in (sp if isinstance(sp, list) else [sp])}
        missing = {pop: v for pop, v in need_plans.items() if v.lower() not in have_p}
        if missing:
            p.append(f"seed_plan_sha256 lacks {missing}")
    for k, want in (("m", plan["m"]), ("block_mode", plan["block_mode"]), ("price", plan["price"]), ("model", plan["model"]), ("provider", plan["provider"])):
        if go.get(k) != want:
            p.append(f"{k} in the go file is not the plan's")
    return p


# ---------------------------------------------------------------- one population: store and seed plan, pinned after A1
def ensure_population(plan, paths, state, pop):
    """Build (once) the store from the shared A1 logs and the seed plan of the population; later restarts verify and reuse them (the plan is pre-registered once written)."""
    pd = paths.pop_dir(pop)
    plan_path, store_path = os.path.join(pd, "seed-plan.json"), os.path.join(pd, "store.json")
    man = load(plan["populations"][pop]["manifest"])
    pins = state.setdefault("artifacts", {}).setdefault(pop, {})
    if os.path.exists(plan_path):
        obj = load(plan_path)
        if not D.check_hashed(obj, "seeds_sha256"):
            raise RuntimeError(f"{plan_path}: the seed plan's hash does not match its content")
        if pins.get("seed_plan_sha256") and pins["seed_plan_sha256"] != obj["seeds_sha256"]:
            raise RuntimeError(f"{plan_path} is not the plan pinned in the driver state")
        pins["seed_plan_sha256"] = obj["seeds_sha256"]
        return plan_path, obj["seeds_sha256"]
    tasks = D.load_tasks(plan["data_root"])
    stores = ST.build(man, paths.run_dirs(a1_prefix(plan) + "-"), plan["gate"], allow_missing=True)
    os.makedirs(pd, exist_ok=True)
    pins["store_sha256"] = ST.write(store_path, stores)
    arms = {a: (R.ARMS[a] if a in R.ARMS else R.OPTIONAL_ARMS[a]) for a in plan_arms(plan, pop)}
    cat = sorted({n for t in tasks.values() for n in t["need"]}, key=D.api_key)
    sp = R.plan_seeds(man, stores, tasks, cat, plan["m"], arms, seed=plan["seed"])
    sha = D.write_hashed(plan_path, sp, "seeds_sha256")
    pins["seed_plan_sha256"] = sha
    pins["written"] = utc()
    return plan_path, sha


# ---------------------------------------------------------------- state
def read_state(paths):
    if os.path.exists(paths.driver_state):
        return load(paths.driver_state)
    return {"kind": "pilot-P driver state", "created": utc(), "steps": {}, "attempts": [], "holds_in_a_row": 0, "backups": [], "artifacts": {}}


def save_state(paths, state):
    state["updated"] = utc()
    dump(paths.driver_state, state)


class Stopper:
    """SIGINT/SIGTERM: remember it; the running harness is asked to finish its task first."""

    def __init__(self):
        self.flag = False
        self.child = None

    def handler(self, sig, frm):
        self.flag = True
        if self.child is not None and self.child.poll() is None:
            self.child.send_signal(signal.SIGTERM)

    def install(self):
        self.old = (signal.signal(signal.SIGINT, self.handler), signal.signal(signal.SIGTERM, self.handler))

    def restore(self):
        if getattr(self, "old", None):
            signal.signal(signal.SIGINT, self.old[0])
            signal.signal(signal.SIGTERM, self.old[1])


# ---------------------------------------------------------------- running the harness
def next_tag(paths, prefix):
    n = len(paths.run_dirs(prefix + "-")) + 1
    return f"{prefix}-{n:03d}"


def harness_cmd(plan, paths, args, arm, tag, task_file, ids, plan_path=None, plan_sha=None):
    cmd = ["nice", "-n", "19", args.python, "-B", args.harness, "--tag", tag, "--arm", arm, "--model", plan["model"], "--provider", plan["provider"], "--base", plan["base"],
           "--task-file", task_file, "--ids", *ids, "--price", plan["price"], "--hard-cap", f"{plan['hard_cap']:g}", "--report-at", f"{plan['report_at']:g}",
           "--mem-floor-mb", str(plan["mem_floor_mb"]), "--retry-wait-s", f"{plan['retry_wait_s']:g}", "--max-requests-total", "0"]
    if plan_path:
        cmd += ["--seed-plan", plan_path, "--seed-plan-sha256", plan_sha, "--m", str(plan["m"]), "--block-mode", plan["block_mode"]]
    if paths.mock:
        cmd += ["--mock", "--runs-root", paths.runs, "--ledger", paths.ledger_arg] + list(args.mock_args)
    else:
        cmd += ["--go-file", args.go_file]
    return cmd


def child_env(paths):
    env = dict(os.environ)
    if paths.mock:
        for k in ("OPENROUTER_API_KEY", "SCADS_API_KEY", "OPENAI_API_KEY"):
            env.pop(k, None)
    return env


def wait_for_memory(plan, stopper, sleep, log, max_wait_s=6 * 3600):
    waited = 0
    while not RES.enough(plan["mem_floor_mb"]):
        if stopper.flag or waited >= max_wait_s:
            return False
        log(f"memory: {RES.mem_available_mb()} MB available, floor {plan['mem_floor_mb']} MB; waiting 60 s before starting a harness process")
        sleep(60)
        waited += 60
    return True


def run_unit(plan, paths, state, args, stopper, log, sleep, prefix, arm, task_file, tasks, plan_path=None, plan_sha=None):
    """Run every task of `tasks` that has no valid record, chunk by chunk, each chunk in a new run directory. Returns (status, info)."""
    no_progress, mem_exits = 0, 0
    while True:
        dirs = paths.run_dirs(prefix + "-")
        todo, settled = RS.remaining(dirs, tasks, plan["max_attempts"])
        if not todo:
            return "done", settled
        if stopper.flag:
            return "signal", settled
        if args.stop_after_runs is not None and state.get("runs_this_session", 0) >= args.stop_after_runs:
            return "stopped_for_test", settled
        if not wait_for_memory(plan, stopper, sleep, log):
            return ("signal" if stopper.flag else "memory"), settled
        chunk = todo[:plan["chunk_tasks"]]
        tag = next_tag(paths, prefix)
        cmd = harness_cmd(plan, paths, args, arm, tag, task_file, chunk, plan_path, plan_sha)
        if args.print_only:
            log("WOULD RUN: " + " ".join(cmd))
            return "stopped_for_test", settled
        t0 = utc()
        log(f"run {tag}: arm {arm}, {len(chunk)} of {len(todo)} remaining tasks")
        child = subprocess.Popen(cmd, env=child_env(paths), cwd=HERE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        stopper.child = child
        rc = child.wait()
        stopper.child = None
        state["runs_this_session"] = state.get("runs_this_session", 0) + 1
        state["attempts"].append({"tag": tag, "arm": arm, "tasks": len(chunk), "rc": rc, "started": t0, "finished": utc()})
        save_state(paths, state)
        after, _ = RS.remaining(paths.run_dirs(prefix + "-"), tasks, plan["max_attempts"])
        progressed = len(after) < len(todo)
        if stopper.flag and rc != 3:
            return "signal", settled
        if rc == 0:
            state["holds_in_a_row"] = 0
        elif rc == 3:
            return "stopped", settled
        elif rc == 5:
            state["holds_in_a_row"] = state.get("holds_in_a_row", 0) + 1
            save_state(paths, state)
            if state["holds_in_a_row"] >= plan["max_holds"]:
                return "held", settled
            log(f"hold {state['holds_in_a_row']} of {plan['max_holds']}: waiting {plan['hold_wait_s']} s, then resuming")
            sleep(plan["hold_wait_s"])
            if os.path.exists(paths.hold):
                os.replace(paths.hold, os.path.join(paths.state, f"HOLD-cleared-{utc().replace(':', '')}.json"))
        elif rc == 6:
            mem_exits += 1
            if mem_exits >= 20:
                return "memory", settled
            log("the harness stopped before a task: memory below the floor; waiting")
            sleep(60)
        elif rc == 7 or stopper.flag:
            return "signal", settled
        if rc in (0, 4) or rc < 0 or rc > 7:
            no_progress = 0 if progressed else no_progress + 1
            if no_progress >= 3:
                return "no_progress", settled


# ---------------------------------------------------------------- steps
def step_summary(plan, paths, step):
    out = {"step": step["id"], "ledger_total_dollars": None, "arms": {}}
    try:
        out["ledger_total_dollars"] = round(MPB.ledger_total(paths.ledger), 4) if os.path.exists(paths.ledger) else None
    except MPB.BudgetStop:
        pass
    if step["kind"] == "a1":
        groups = {"a1": (a1_prefix(plan) + "-", all_task_ids(plan))}
    elif step["kind"] == "control":
        groups = {step["id"]: (step["prefix"] + "-", list(plan["control"]["tasks"]))}
    else:
        man = load(plan["populations"][step["pop"]]["manifest"])
        groups = {}
        for a in step["arms"]:
            tl = [s["task"] for u in man["users"] for s in u["sessions"] if s["k"] >= 1]
            groups[a] = (f"{step['pop']}-{a}-", tl)
    for a, (pre, tl) in groups.items():
        s = RS.settle(paths.run_dirs(pre), tl, plan["max_attempts"])
        out["arms"][a] = {"tasks": len(tl), "valid": len(s["valid"]), "not_run_unplaceable_seeds": sorted(s["unplaceable"]), "given_up": s["given_up"],
                          "valid_records_not_used": len(s["unused"]), "unreadable_run_dirs": sorted(os.path.basename(d) for d in s["unreadable"])}
    return out


def run_step(plan, paths, state, args, stopper, log, sleep, step, files, go):
    st = state["steps"].setdefault(step["id"], {"status": "pending"})
    st.update(status="running", started=st.get("started") or utc())
    save_state(paths, state)
    if step["kind"] == "a1":
        status, _ = run_unit(plan, paths, state, args, stopper, log, sleep, a1_prefix(plan), "a1", files["a1"], load(files["a1"])["tasks"])
    elif step["kind"] == "control":
        if not paths.mock:
            miss = go_problems(go, plan, paths, files)
            if miss:
                dump(os.path.join(paths.state, "AWAITING-GO.json"), {"written": utc(), "step": step["id"], "problems": miss})
                st["status"] = "awaiting_go"
                save_state(paths, state)
                return "awaiting_go"
        status, _ = run_unit(plan, paths, state, args, stopper, log, sleep, step["prefix"], "a1", files[step["id"]], load(files[step["id"]])["tasks"])
    else:
        pop = step["pop"]
        plan_path, plan_sha = ensure_population(plan, paths, state, pop)
        save_state(paths, state)
        if not paths.mock:
            miss = go_problems(go, plan, paths, files, {pop: plan_sha})
            if miss:
                dump(os.path.join(paths.state, "AWAITING-GO.json"), {"written": utc(), "step": step["id"], "problems": miss, "seed_plan_sha256": {pop: plan_sha}})
                st["status"] = "awaiting_go"
                save_state(paths, state)
                return "awaiting_go"
        status = "done"
        by_wave = {}
        for key, p in files[step["id"]].items():
            j, a = key.split("|", 1)
            by_wave.setdefault(int(j), []).append((a, p))
        for j in sorted(by_wave):
            for a, tf in sorted(by_wave[j]):
                status, _ = run_unit(plan, paths, state, args, stopper, log, sleep, f"{pop}-{a}-w{j}", a, tf, load(tf)["tasks"], plan_path, plan_sha)
                if status != "done":
                    break
            if status != "done":
                break
    summary = step_summary(plan, paths, step)
    st["summary"] = summary
    if status == "done":
        st.update(status="done", finished=utc())
        os.makedirs(os.path.join(paths.state, "reports"), exist_ok=True)
        dump(os.path.join(paths.state, "reports", f"step-{step['id']}.json"), {**summary, "written": utc(), "continues": True,
             "note": "a report at the end of the step; the run goes on with the next step (INT-T-157)" if step.get("report") else "end of step"})
        if plan.get("backup_dir"):
            res = BK.sync(paths.state, plan["backup_dir"])
            state["backups"].append({"after": step["id"], "at": utc(), **res})
            log(f"backup after {step['id']}: {res['copied']} files copied, key files same {res['all_key_files_same']}")
    else:
        st["status"] = status
    save_state(paths, state)
    return status


def run(plan, state_dir, args, log=print, sleep=time.sleep):
    paths = Paths(state_dir, args.mock)
    stop_after = getattr(args, "stop_after_step", None)
    if stop_after is not None and stop_after not in [s["id"] for s in plan["steps"]]:
        raise SystemExit(f"--stop-after-step {stop_after!r} is not a step of this plan: {[s['id'] for s in plan['steps']]}; nothing was run")
    if not args.mock:
        if os.path.abspath(state_dir) != os.path.abspath(LIVE_DIR):
            raise SystemExit("a live driver run works in ~/r3-work/mp-pilot only (the harness refuses a live --runs-root)")
        if not args.go_file:
            raise SystemExit("a live driver run needs --go-file (the human's written go recorded by the lead); nothing was run")
    elif os.path.abspath(state_dir) == os.path.abspath(LIVE_DIR):
        raise SystemExit("a mock driver run must not write into the live run folder")
    os.makedirs(paths.state, exist_ok=True)
    lock = RES.hold_lock(os.path.join(paths.state, "driver.lock"))      # one driver, hence one harness process, at a time
    stopper = Stopper()
    stopper.install()
    try:
        state = read_state(paths)
        state["holds_in_a_row"] = 0
        if os.path.exists(paths.hold):                       # a new session means the human or the clock has cleared the cause: keep the old file, start again
            os.replace(paths.hold, os.path.join(paths.state, f"HOLD-cleared-{utc().replace(':', '')}.json"))
        if state.get("plan_sha256") not in (None, plan["plan_sha256"]):
            raise SystemExit("the driver state belongs to another plan; refusing to continue")
        state["plan_sha256"] = plan["plan_sha256"]
        state["runs_this_session"] = 0
        state.pop("paused_after", None)

        def finish(rc, why):
            """Record how this driver session ended (read by `status`) and return the exit code."""
            state["last_exit"] = {"code": rc, "why": why, "at": utc(), "stop_after_step": stop_after}
            save_state(paths, state)
            return rc

        files = prepare(plan, paths)
        for d in paths.run_dirs(""):                          # a run killed while it wrote stats.json leaves a torn file: set it aside, its tasks have no valid record and run again
            stats, why = RS.read_stats(d)
            if stats is None and why and why.startswith("stats.json unreadable"):
                os.replace(os.path.join(d, "stats.json"), os.path.join(d, "stats.json.torn"))
                state.setdefault("quarantined", []).append(os.path.basename(d))
                log(f"quarantined a torn stats.json in {os.path.basename(d)}")
        go = load(args.go_file) if (not paths.mock and args.go_file) else {}
        if not paths.mock:
            miss = go_problems(go, plan, paths, files)
            if miss:
                log("THE GO FILE IS INCOMPLETE: " + "; ".join(miss))
                return finish(EXIT["go_incomplete"], "go file incomplete")
        for step in plan["steps"]:
            st = state["steps"].get(step["id"], {})
            if st.get("status") == "done" and not args.recheck:
                if step["id"] == stop_after:
                    log(f"step {step['id']} was already done before this session; nothing was run")
            else:
                status = run_step(plan, paths, state, args, stopper, log, sleep, step, files, go)
                if status != "done":
                    log(f"driver stops at step {step['id']}: {status}")
                    return finish(EXIT.get(status, 1), f"step {step['id']}: {status}")
            if step["id"] == stop_after:
                state["paused_after"] = step["id"]
                log(f"PAUSE: step {step['id']} done")
                return finish(EXIT["done"], f"pause after step {step['id']}")
        log("all steps done")
        return finish(EXIT["done"], "all steps done")
    finally:
        stopper.restore()
        RES.release_lock(lock)


def controls_for_analysis(plan, paths):
    """F2: the A1 drift controls in the form `mp_analysis.analyse(controls=...)` takes: the run directories of each control, the fixed control tasks, and the arms that had
    run before it (the arm-vs-A1 contrasts of those arms get the control printed beside them)."""
    out, covers = [], []
    for s in plan["steps"]:
        if s["kind"] == "arms":
            covers = sorted(set(covers) | set(s["arms"]))
        elif s["kind"] == "control":
            out.append({"id": s["id"], "after_step": s.get("after"), "covers": list(covers), "dirs": paths.run_dirs(s["prefix"] + "-"), "tasks": list(plan["control"]["tasks"])})
    return out


def status(plan, state_dir, mock=False):
    paths = Paths(state_dir, mock)
    return [step_summary(plan, paths, s) for s in plan["steps"]]


def status_report(plan, state_dir, mock=False):
    """AUTH-087: a reading of the driver state and the ledger for the pauses: per step done / partly done / not started, valid task-runs of planned, dollars of the cap, the last exit
    code and the holds in a row. Read-only (nothing is written); no outcome number (no success rate, no bill ratio) is computed here."""
    paths = Paths(state_dir, mock)
    state = read_state(paths)
    rows, planned_all, valid_all = [], 0, 0
    for step in plan["steps"]:
        sm = step_summary(plan, paths, step)
        planned = sum(a["tasks"] for a in sm["arms"].values())
        valid = sum(a["valid"] for a in sm["arms"].values())
        st = state["steps"].get(step["id"], {}).get("status", "pending")
        kind = "done" if st == "done" else ("not started" if valid == 0 else "partly done")
        rows.append({"step": step["id"], "kind": kind, "driver_status": st, "task_runs_valid": valid, "task_runs_planned": planned,
                     "not_run_unplaceable_seeds": sum(len(a["not_run_unplaceable_seeds"]) for a in sm["arms"].values()),
                     "given_up": sum(len(a["given_up"]) for a in sm["arms"].values())})
        planned_all += planned
        valid_all += valid
    spent = sm["ledger_total_dollars"]
    last_rc = (state.get("attempts") or [{}])[-1]
    rep = {"plan_sha256": plan["plan_sha256"], "steps": rows, "task_runs_valid": valid_all, "task_runs_planned": planned_all,
           "dollars_spent_ledger": spent, "dollars_report_at": plan.get("report_at"), "dollars_hard_cap": plan.get("hard_cap"),
           "last_driver_exit": state.get("last_exit"), "last_harness_run": ({"tag": last_rc.get("tag"), "rc": last_rc.get("rc"), "finished": last_rc.get("finished")} if last_rc else None),
           "holds_in_a_row": state.get("holds_in_a_row", 0), "max_holds": plan.get("max_holds"), "paused_after": state.get("paused_after"),
           "projected_total_dollars": None}
    if spent is not None and valid_all:
        rep["projected_total_dollars"] = round(spent / valid_all * planned_all, 2)
    return rep


def format_status(rep):
    out = [f"plan {rep['plan_sha256']}", f"{'step':<14}{'state':<13}{'driver':<13}{'task-runs valid / planned':>26}  not placed / given up"]
    for r in rep["steps"]:
        out.append(f"{r['step']:<14}{r['kind']:<13}{r['driver_status']:<13}{r['task_runs_valid']:>12} / {r['task_runs_planned']:<11}  {r['not_run_unplaceable_seeds']} / {r['given_up']}")
    out.append(f"task-runs valid {rep['task_runs_valid']} of {rep['task_runs_planned']} planned")
    sp = rep["dollars_spent_ledger"]
    out.append("dollars spent (ledger): " + ("no ledger yet" if sp is None else f"${sp:.4f}") + f"; hard cap ${rep['dollars_hard_cap']}, report-only level ${rep['dollars_report_at']}" + ("" if sp is None else f" ({sp / rep['dollars_hard_cap'] * 100:.1f}% of the cap)"))
    out.append("projected total at the dollars per valid task-run so far (the ledger also holds tasks not yet valid, so early values run high): " + ("none yet" if rep["projected_total_dollars"] is None else f"${rep['projected_total_dollars']}"))
    le = rep["last_driver_exit"]
    out.append("last driver exit: " + ("none recorded" if not le else f"{le['code']} ({le['why']}) at {le['at']}"))
    lh = rep["last_harness_run"]
    out.append("last harness run: " + ("none" if not lh else f"{lh['tag']} rc {lh['rc']} at {lh['finished']}"))
    out.append(f"holds in a row: {rep['holds_in_a_row']} of {rep['max_holds']}" + (f"; paused after step {rep['paused_after']}" if rep["paused_after"] else ""))
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = ap.add_subparsers(dest="cmd", required=True)
    mp = sub.add_parser("make-plan", help="write the run plan from the manifests (nothing is run)")
    mp.add_argument("--population", action="append", required=True, help="LABEL=manifest.json (repeat; the label order is the run order only through the steps)")
    mp.add_argument("--model", required=True)
    mp.add_argument("--provider", required=True)
    mp.add_argument("--base", default="https://openrouter.ai/api/v1")
    mp.add_argument("--price", required=True, help="fresh,cached,output dollars per million tokens as given to the harness")
    mp.add_argument("--root", default=None)
    mp.add_argument("--a1-scope", default="all", choices=["all", "manifests"])
    mp.add_argument("--seed", type=int, default=1)
    mp.add_argument("--chunk-tasks", type=int, default=5)
    mp.add_argument("--mem-floor-mb", type=int, default=2000)
    mp.add_argument("--backup-dir", default=None)
    mp.add_argument("--preset", default="full", choices=["full", "smoke"], help="full = the human's run order; smoke = step 0: one population, A1 plus every arm (own A1 prefix smoke-a1)")
    mp.add_argument("--hard-cap", type=float, default=MPB.HARD_CAP_MAX, help="dollars; the only stop (the smoke uses 3)")
    mp.add_argument("--report-at", type=float, default=MPB.REPORT_AT_DEFAULT, help="dollars; report-only level (the smoke uses 2)")
    mp.add_argument("--control-n", type=int, default=CONTROL_N, help="F2: size of the fixed A1 control set (0 = no controls)")
    mp.add_argument("--control-seed", type=int, default=CONTROL_SEED, help="F2: seed of the random draw of the control tasks (fixed before the run, hashed into the plan)")
    mp.add_argument("--out", required=True)
    il = sub.add_parser("init-ledger", help="create the live ledger and the provider-usage baseline (one GET /key; needs the go file and the key); --print-only shows the command")
    il.add_argument("--plan", required=True)
    il.add_argument("--go-file", required=True)
    il.add_argument("--python", default=VENV_PY)
    il.add_argument("--print-only", action="store_true")
    cp = sub.add_parser("controls", help="write the A1 drift controls (run directories, fixed tasks, arms covered) for mp_analysis.py --controls-json")
    cp.add_argument("--plan", required=True)
    cp.add_argument("--state-dir", required=True)
    cp.add_argument("--mock", action="store_true")
    cp.add_argument("--out", required=True)
    for name in ("prepare", "run", "status"):
        sp = sub.add_parser(name)
        sp.add_argument("--plan", required=True)
        sp.add_argument("--state-dir", required=True)
        sp.add_argument("--mock", action="store_true", help="offline: the mock model, scratch folders, no go file (tests and dry runs only)")
        if name == "status":
            sp.add_argument("--json", action="store_true", help="the report as JSON")
        if name == "run":
            sp.add_argument("--go-file", default="")
            sp.add_argument("--python", default=VENV_PY)
            sp.add_argument("--harness", default=HARNESS)
            sp.add_argument("--recheck", action="store_true")
            sp.add_argument("--print-only", action="store_true", help="show the first harness command and stop (nothing is run)")
            sp.add_argument("--stop-after-runs", type=int, default=None, help="tests: stop the driver after this many harness runs (a forced stop)")
            sp.add_argument("--stop-after-step", default=None, help="pause: exit 0 with the line `PAUSE: step <id> done` once this step is done and its records are written (default: none)")
            sp.add_argument("--mock-arg", dest="mock_args", action="append", default=[], help="extra harness argument in --mock runs (repeat)")
    a = ap.parse_args(argv)
    if a.cmd == "make-plan":
        pops = dict(x.split("=", 1) for x in a.population)
        plan = make_plan(pops, a.model, a.provider, a.base, a.price, a.root, a.a1_scope, seed=a.seed, chunk_tasks=a.chunk_tasks, mem_floor_mb=a.mem_floor_mb, backup_dir=a.backup_dir, preset=a.preset, control_n=a.control_n, control_seed=a.control_seed, hard_cap=a.hard_cap, report_at=a.report_at)
        dump(a.out, plan)
        print(f"plan {plan['plan_sha256']}: steps {[s['id'] for s in plan['steps']]}")
        return 0
    plan = load(a.plan)
    body = {k: v for k, v in plan.items() if k != "plan_sha256"}
    if D.sha256_bytes(D.canonical(body)) != plan["plan_sha256"]:
        raise SystemExit("the plan's hash does not match its content")
    if a.cmd == "init-ledger":
        cmd = [a.python, "-B", HARNESS, "--init-ledger", "--go-file", a.go_file, "--base", plan["base"]]
        if a.print_only:
            print(" ".join(cmd))
            return 0
        return subprocess.call(cmd, cwd=HERE)
    if a.cmd == "controls":
        dump(a.out, controls_for_analysis(plan, Paths(a.state_dir, a.mock)))
        return 0
    if a.cmd == "prepare":
        paths = Paths(a.state_dir, a.mock)
        files = prepare(plan, paths)
        print(json.dumps(needed_hashes(plan, paths, files), indent=1))
        return 0
    if a.cmd == "status":
        rep = status_report(plan, a.state_dir, a.mock)
        print(json.dumps(rep, indent=1) if a.json else format_status(rep))
        return 0
    a.mock_args = list(a.mock_args)
    return run(plan, a.state_dir, a)


if __name__ == "__main__":
    sys.exit(main())
