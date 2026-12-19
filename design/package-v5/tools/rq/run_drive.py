#!/usr/bin/env python3
"""WS5: driver for the policy harness (adapted from tools/stagec_drive.py). Arms are INTERLEAVED BY TASK CHUNK: the tasks of the task file are cut into chunks of `chunk` consecutive tasks; for every chunk all arms run
before the next chunk starts (arm order rotated per chunk and pass, a Latin square), so that a run cut short at any point leaves matched task sets across arms. Both models run in parallel, each with its own phase file,
limiter directory, process pool (at most the phase file's max_processes) and request ceiling; a stop, error or ceiling hit of one model halts that model only. Resumable: a unit is (model, arm, pass, chunk); tasks already
finished (stats.json, exception != Stop) in the unit's tag or any rerun tag (-r2, -r3, ...) are not run again; every (re)start uses the first unused tag. Sends nothing by itself: every request goes through
tools/rq/run_launch.py (key file, phase file) and the gate of tools/v5_policy.py. Offline selftest: `python3 -I tools/rq/run_drive.py selftest`.
  run_drive.py plan   PLAN.json            ordered units, estimated requests per model, interleaving check (offline)
  run_drive.py run    PLAN.json [--models dsflash gptoss] [--only-arm A]   execute (resumable; halts per model on any stop)
  run_drive.py status PLAN.json            attempts, task-passes per arm, matched coverage, projection against the ceiling, rate, ETA
  run_drive.py selftest
PLAN.json keys: name, split, task_file, task_file_sha256 (held-out: required), runs_root, tag_prefix ("sc": stagec_analysis.load finds tags sc{ds|gp}-{phase_label}-{arm}-p{p}-c{c}), phase_label ("c1"), arms [..], passes, chunk,
models {dsflash|gptoss: {phase_file, price, ceiling (optional, stricter than the phase file), processes (optional), min_interval}}, harness_args [shared extra harness args, e.g. route and history flags], arm_args {arm: [..]},
est_requests_per_task {arm: n} per model tag or global. No key appears in a plan."""
import datetime, json, os, pathlib, subprocess, sys, threading, time

PK = pathlib.Path(__file__).resolve().parents[2]
WS = PK.parents[1]
MODELS = {"dsflash": ("ds", "deepseek-ai/DeepSeek-V4.1-Flash"), "gptoss": ("gp", "openai/gpt-oss-120b"), "glmflash": ("gl", "zai-org/GLM-5.3-Flash")}      # glmflash: lead 2026-12-13 (INT-T-136)
EST_DEFAULT = {"dsflash": 13.0, "gptoss": 27.0, "glmflash": 15.0}      # requests per task-pass (Stage C measured about 9 to 15 and 24 to 29 on dev; held-out unknown until the pilot)
POL_FACTOR = 1.15


def load_plan(path):
    p = json.load(open(path))
    p.setdefault("tag_prefix", "sc")
    p.setdefault("phase_label", "c1")
    p.setdefault("passes", 1)
    p.setdefault("chunk", 3)
    p.setdefault("harness_args", [])
    p.setdefault("arm_args", {})
    for k in ("name", "split", "task_file", "runs_root", "arms", "models"):
        if k not in p:
            sys.exit(f"plan lacks {k}")
    if p["split"] == "test_challenge" and not p.get("task_file_sha256"):
        sys.exit("a held-out plan needs task_file_sha256")
    return p


def tasks_of(plan):
    return json.load(open(plan["task_file"]))["tasks"]


def est(plan, mt, arm):
    e = plan.get("est_requests_per_task", {})
    e = e.get(mt, e)
    if arm in e:
        return float(e[arm])
    base = float(e.get("a1", EST_DEFAULT[mt]))
    return base * (POL_FACTOR if arm.startswith("pol") else 1.0)


def units(plan, mt):
    """Ordered units for one model: pass-major, chunk-major, all arms of a chunk together, arm order rotated (Latin square) by chunk and pass."""
    m = MODELS[mt][0]
    ts, n, arms, out = tasks_of(plan), plan["chunk"], plan["arms"], []
    chunks = [ts[i:i + n] for i in range(0, len(ts), n)]
    for p in range(1, plan["passes"] + 1):
        for c, ids in enumerate(chunks, 1):
            k = (c + p - 2) % len(arms)
            for arm in arms[k:] + arms[:k]:
                out.append({"model": mt, "arm": arm, "p": p, "chunk": c, "ids": ids, "tag": f"{plan['tag_prefix']}{m}-{plan['phase_label']}-{arm}-p{p}-c{c}"})
    return out


def variants(tag):
    return [tag] + [f"{tag}-r{k}" for k in range(2, 31)]


def runs_root(plan):
    return pathlib.Path(plan["runs_root"])


def done_ids(plan, tag):
    try:
        st = json.load(open(runs_root(plan) / tag / "stats.json"))["tasks"]
        return {t for t, r in st.items() if r.get("exception") != "Stop"}
    except Exception:
        return set()


def done_all(plan, tag):
    out = set()
    for v in variants(tag):
        out |= done_ids(plan, v)
    return out


def provider_stops(plan, tag, tid, mt=None):
    """INT-T-152 (PROTOCOL-DRAFT 5.3): attempts of task tid, over the unit's folders, that ended in its own provider failure (an HTTP 429 on it, or
    two failed model calls in a row). A stop because another process's 429 flag existed is a process stop (5.2) and is not counted. Outcome-blind:
    reads only the harness's STOP lines in progress.log. INT-T-155: plan models[mt].count_stop_reasons narrows the counted reasons (DeepSeek:
    only "two failed model calls", since the harness stops at the first 429 without the in-task retries 5.3 assumes)."""
    kinds = tuple((plan["models"].get(mt) or {}).get("count_stop_reasons") or ("HTTP 429", "two failed model calls")) if mt else ("HTTP 429", "two failed model calls")
    n = 0
    for v in variants(tag):
        f = runs_root(plan) / v / "progress.log"
        if f.exists():
            for l in open(f):
                if " STOP at " in l and f"({tid}): " in l:
                    why = l.split(f"({tid}): ", 1)[1]
                    if why.startswith(kinds):
                        n += 1
    return n


def last_stop_reason(plan, v):
    """The reason in the last harness STOP line of run folder v ('' if none). Outcome-blind (progress.log STOP lines only)."""
    f = runs_root(plan) / v / "progress.log"
    why = ""
    if f.exists():
        for l in open(f):
            if " STOP at " in l and "): " in l:
                why = l.split("): ", 1)[1].strip()
    return why


def missing_cells(plan, mt, tag, ids):
    """Tasks that have used the protocol's attempts (plan models[mt].max_provider_attempts: 1 run + 2 reruns = 3): missing cells, not run again."""
    k = plan["models"][mt].get("max_provider_attempts")
    return {t for t in ids if k and provider_stops(plan, tag, t, mt) >= int(k)}


def next_tag(plan, tag):
    for v in variants(tag):
        if not (runs_root(plan) / v).exists():
            return v
    return None


def attempts(plan, mt):
    """Request attempts of this model in the plan's run folders (every calls.jsonl line, failed attempts included)."""
    n = 0
    for u in units(plan, mt):
        for v in variants(u["tag"]):
            f = runs_root(plan) / v / "trace/calls.jsonl"
            if f.exists():
                n += sum(1 for _ in open(f))
    return n


def phase_cfg(plan, mt):
    return json.load(open(os.path.expanduser(plan["models"][mt]["phase_file"])))


def phase_dir(plan, mt):
    d = pathlib.Path(phase_cfg(plan, mt)["phase_dir"])
    return d if d.is_absolute() else WS / d


def ceiling(plan, mt, cfg=None):
    c = plan["models"][mt].get("ceiling")
    try:
        pc = (cfg or phase_cfg(plan, mt))["request_ceiling"]
    except Exception:
        pc = None
    return min(x for x in (c, pc) if x is not None) if (c is not None or pc is not None) else 10 ** 9


def runner_cmd(plan, mt):
    r = os.environ.get("RQ_RUNNER")
    if r:      # offline tests: a fake runner receives the harness arguments
        return [sys.executable, "-I", r]
    return [sys.executable, "-I", str(PK / "tools/rq/run_launch.py"), "--phase-file", os.path.expanduser(plan["models"][mt]["phase_file"]), "--price", plan["models"][mt].get("price", "0.2,0.02,0.6"), "--"]


def harness_args(plan, mt, u, tag, ids):
    a = ["--tag", tag, "--arm", u["arm"], "--split", plan["split"], "--task-file", plan["task_file"], "--runs-root", str(runs_root(plan)),
         "--min-interval", str(plan["models"][mt].get("min_interval", 8))]
    if plan["models"][mt].get("base_url"):
        a += ["--base", plan["models"][mt]["base_url"]]
    if plan.get("task_file_sha256"):
        a += ["--task-file-sha256", plan["task_file_sha256"]]
    return a + list(plan["harness_args"]) + list(plan["arm_args"].get(u["arm"], [])) + ["--ids", *ids]


def run(plan, models, only_arm=None, note_to=None):
    halts, threads, lock = {}, [], threading.Lock()
    def note(mt, x):
        line = f"{datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')} [{mt}] {x}"
        with lock:
            print(line, flush=True)
            try:
                pd = phase_dir(plan, mt)
                pd.mkdir(parents=True, exist_ok=True)
                open(pd / "driver.log", "a").write(line + "\n")
            except Exception:
                pass
    def model_thread(mt):
        try:
            cfg = phase_cfg(plan, mt)
        except Exception as e:
            halts[mt] = f"phase file unreadable ({type(e).__name__})"
            return
        n = min(int(plan["models"][mt].get("processes", cfg.get("max_processes", 1))), int(cfg.get("max_processes", 1)))
        ceil_ = ceiling(plan, mt, cfg)
        q = [u for u in units(plan, mt) if not only_arm or u["arm"] == only_arm]
        qlock = threading.Lock()
        def worker():
            while True:
                with qlock:
                    if halts.get(mt) or not q:
                        return
                    u = q.pop(0)
                ids = [t for t in u["ids"] if t not in done_all(plan, u["tag"])]
                miss = missing_cells(plan, mt, u["tag"], ids)
                if miss:
                    note(mt, f"missing cell (PROTOCOL-DRAFT 5.3, INT-T-152): {u['tag']} {' '.join(sorted(miss))}")
                    ids = [t for t in ids if t not in miss]
                if not ids:
                    continue
                tag = next_tag(plan, u["tag"])
                if tag is None:
                    halts[mt] = f"{u['tag']}: no unused rerun tag left"
                    return
                if any(phase_dir(plan, mt).glob("STOP-*")):
                    halts[mt] = "stop flag"
                    return
                need = len(ids) * est(plan, mt, u["arm"])
                if attempts(plan, mt) + need > ceil_:      # driver-level ceiling: measured attempts plus the unit's estimate must fit
                    halts[mt] = f"ceiling: {attempts(plan, mt)} attempts + about {need:.0f} for {tag} would pass {ceil_}"
                    return
                note(mt, f"start {tag} arm {u['arm']} tasks {len(ids)}")
                rc = subprocess.run(runner_cmd(plan, mt) + harness_args(plan, mt, u, tag, ids), capture_output=True, text=True).returncode
                note(mt, f"end {tag} rc {rc}")
                if rc == 3 and plan["models"][mt].get("requeue_on_timeout") and not any(phase_dir(plan, mt).glob("STOP-*")) and last_stop_reason(plan, tag).startswith(tuple(plan["models"][mt].get("requeue_reasons") or ("two failed model calls",))):
                    # lead change 2026-12-17 (operational, disclosed): a task's own timeout stop (5.2/5.3 rerun) puts the unit back at the end of the queue instead of halting the model;
                    # the other units keep running; missing cells (5.3) are still decided at the next pop; 429s, flags and errors still halt
                    # 2026-12-18: back into the queue after about one round of units (position = processes), not at its end, so that
                    # early scenarios are completed first and the frozen prefix rule is not cut short by a requeued early unit
                    with qlock:
                        q.insert(min(len(q), n), u)
                    note(mt, f"requeued {u['tag']} after a timeout stop in {tag} (lead change 2026-12-17; position {min(len(q) - 1, n)})")
                    continue
                if rc != 0:
                    halts[mt] = f"{tag} exited {rc}"      # a stop (429, ceiling) or an error: the lead diagnoses; nothing restarts silently
                    return
        ws = [threading.Thread(target=worker) for _ in range(n)]
        [w.start() for w in ws]
        [w.join() for w in ws]
        note(mt, "driver finished: " + (f"halted: {halts[mt]}" if halts.get(mt) else "queue empty"))
    for mt in models:
        t = threading.Thread(target=model_thread, args=(mt,))
        threads.append(t)
        t.start()
    [t.join() for t in threads]
    return halts


def status(plan, models):
    for mt in models:
        us = units(plan, mt)
        try:
            ceil_ = ceiling(plan, mt)
        except Exception:
            ceil_ = None
        att, per, times, remaining = attempts(plan, mt), {}, [], 0.0
        for u in us:
            have = done_all(plan, u["tag"])
            a = per.setdefault(u["arm"], {"tp": 0, "req": 0})
            for v in variants(u["tag"]):
                f = runs_root(plan) / v / "trace/calls.jsonl"
                if f.exists():
                    rows = [json.loads(l) for l in open(f)]
                    a["req"] += len(rows)
                    times += [r["ts"] for r in rows if "ts" in r]
            a["tp"] += len(have)
        for u in us:
            miss = len(u["ids"]) - len(done_all(plan, u["tag"]))
            a = per[u["arm"]]
            rate = (a["req"] / a["tp"]) if a["tp"] else est(plan, mt, u["arm"])
            remaining += max(0, miss) * rate
        full = sum(1 for p in range(1, plan["passes"] + 1) for t in tasks_of(plan) if all(any(t in done_all(plan, x["tag"]) for x in us if x["arm"] == arm and x["p"] == p) for arm in plan["arms"]))
        print(f"{mt}: attempts {att}; projected remaining {remaining:.0f}; projected total {att + remaining:.0f}; ceiling {ceil_}; "
              f"{'PROJECTION RULE VIOLATED: stop and report' if ceil_ and att + remaining > ceil_ else 'projection ok'}; matched task-passes (all arms done) {full} of {len(tasks_of(plan)) * plan['passes']}")
        for arm in plan["arms"]:
            a = per[arm]
            print(f"  arm {arm}: task-passes done {a['tp']}, requests {a['req']}, measured per task-pass {a['req'] / a['tp'] if a['tp'] else float('nan'):.2f} (estimate {est(plan, mt, arm):.1f})")
        if len(times) > 20:
            t = sorted(datetime.datetime.fromisoformat(x.replace("Z", "")) for x in times)
            last = [x for x in t if (t[-1] - x).total_seconds() < 3600]
            rate = len(last) / max(1.0, (last[-1] - last[0]).total_seconds() / 60)
            print(f"  request rate last hour {rate:.1f}/min; remaining {remaining:.0f} requests: about {remaining / rate / 60 if rate else float('inf'):.1f} h")


def show_plan(plan):
    for mt in plan["models"]:
        us = units(plan, mt)
        tot = sum(len(u["ids"]) * est(plan, mt, u["arm"]) for u in us)
        print(f"{mt}: {len(us)} units, {len(tasks_of(plan))} tasks x {len(plan['arms'])} arms x {plan['passes']} pass(es); estimated requests {tot:.0f}; ceiling {ceiling(plan, mt)}")
        for u in us[:len(plan['arms']) * 2]:
            print(f"   {u['tag']:34s} arm {u['arm']:10s} tasks {len(u['ids'])}")
        print("   ...")


# ---------------------------------------------------------------- offline selftest (no AppWorld, no request)
FAKE = r'''
import json, os, pathlib, sys, time
a = sys.argv[1:]
g = lambda k: a[a.index(k) + 1]
tag, arm, root = g("--tag"), g("--arm"), pathlib.Path(g("--runs-root"))
ids = a[a.index("--ids") + 1:]
log = pathlib.Path(os.environ["FAKE_LOG"])
open(log, "a").write(json.dumps({"tag": tag, "arm": arm, "ids": ids, "t0": time.time()}) + "\n")
time.sleep(float(os.environ.get("FAKE_SLEEP", "0.2")))
d = root / tag
(d / "trace").mkdir(parents=True)
fail_at = os.environ.get("FAKE_FAIL_TAG")
done = ids[:1] if fail_at and tag.startswith(fail_at) and "-r" not in tag else ids
st = {t: {"exception": None} for t in done}
for t in ids[len(done):]:
    st[t] = {"exception": "Stop"}
(d / "stats.json").write_text(json.dumps({"tasks": st}))
with open(d / "trace/calls.jsonl", "w") as f:
    for t in done:
        for i in range(3):
            f.write(json.dumps({"task": t, "ts": "2026-12-13T10:00:00Z", "status": "ok"}) + "\n")
open(log, "a").write(json.dumps({"tag": tag, "end": time.time()}) + "\n")
if len(done) < len(ids) and os.environ.get("FAKE_FAIL_WHY"):
    (d / "progress.log").write_text(f"2026-12-17T00:00:00Z STOP at task 2 ({ids[len(done)]}): " + os.environ["FAKE_FAIL_WHY"] + "\n")
sys.exit(3 if len(done) < len(ids) else 0)
'''


def selftest(tmp):
    tmp = pathlib.Path(tmp)
    tmp.mkdir(parents=True, exist_ok=True)
    (tmp / "fake_runner.py").write_text(FAKE)
    ids = [f"s{i}_{j}" for i in range(4) for j in (1, 2, 3)]
    tf = tmp / "tasks.json"
    tf.write_text(json.dumps({"tasks": ids}))
    models = {}
    for mt in MODELS:
        pdir = tmp / f"phase-{mt}"
        pf = tmp / f"phase-{mt}.json"
        pf.write_text(json.dumps({"request_ceiling": 100000, "max_processes": 2, "phase_dir": str(pdir), "model": MODELS[mt][1]}))
        models[mt] = {"phase_file": str(pf), "price": "0.2,0.02,0.6", "min_interval": 1}
    plan = {"name": "selftest", "split": "train", "task_file": str(tf), "runs_root": str(tmp / "runs"), "arms": ["a1", "pol", "pol_noexp"], "passes": 2, "chunk": 3, "models": models,
            "harness_args": ["--loo-history"], "arm_args": {"pol": ["--history-file", "H.json"]}}
    pp = tmp / "plan.json"
    pp.write_text(json.dumps(plan))
    plan = load_plan(pp)
    os.environ.update(RQ_RUNNER=str(tmp / "fake_runner.py"), FAKE_LOG=str(tmp / "fake.log"))
    # interleaving: every chunk holds all arms before the next chunk; Latin rotation; pass-major
    us = units(plan, "dsflash")
    assert len(us) == 2 * 4 * 3, len(us)
    for i in range(0, len(us), 3):
        assert {u["arm"] for u in us[i:i + 3]} == {"a1", "pol", "pol_noexp"} and len({(u["p"], u["chunk"]) for u in us[i:i + 3]}) == 1
    assert [u["arm"] for u in us[:3]] == ["a1", "pol", "pol_noexp"] and [u["arm"] for u in us[3:6]] == ["pol", "pol_noexp", "a1"]
    assert all(u["p"] == 1 for u in us[:12]) and us[0]["tag"] == "scds-c1-a1-p1-c1" and units(plan, "gptoss")[0]["tag"] == "scgp-c1-a1-p1-c1"
    # command carries the split, the held-out hash when present, per-arm args and the ids
    cmd = harness_args(plan, "dsflash", us[1], us[1]["tag"], us[1]["ids"])
    assert cmd[cmd.index("--arm") + 1] == "pol" and "--history-file" in cmd and cmd[-3:] == us[1]["ids"] and "--loo-history" in cmd and "--task-file-sha256" not in cmd
    try:
        json.dump({**plan, "split": "test_challenge", "task_file_sha256": ""}, open(tmp / "bad.json", "w"))
        load_plan(tmp / "bad.json")
        raise AssertionError("held-out plan without hash accepted")
    except SystemExit:
        pass
    # run both models in parallel
    t0 = time.time()
    halts = run(plan, ["dsflash", "gptoss"])
    assert not halts, halts
    log = [json.loads(l) for l in open(tmp / "fake.log")]
    starts = [r for r in log if "t0" in r]
    assert len(starts) == 2 * 24, len(starts)
    runs = sorted(os.listdir(tmp / "runs"))
    assert len(runs) == 48 and "scds-c1-pol-p2-c4" in runs and "scgp-c1-a1-p1-c1" in runs
    # both models overlapped in time (parallel), and no model exceeded its process limit
    ev = sorted([(r["t0"], 1, r["tag"]) for r in starts] + [(r["end"], -1, r["tag"]) for r in log if "end" in r])
    live = {"ds": 0, "gp": 0}
    peak = {"ds": 0, "gp": 0}
    both = 0
    for t, d, tag in ev:
        m = tag[2:4]
        live[m] += d
        peak[m] = max(peak[m], live[m])
        both = max(both, 1 if live["ds"] and live["gp"] else 0)
    assert both == 1 and peak["ds"] <= 2 and peak["gp"] <= 2, (both, peak)
    # resumable: nothing runs again
    n0 = len(open(tmp / "fake.log").readlines())
    assert not run(plan, ["dsflash", "gptoss"])
    assert len(open(tmp / "fake.log").readlines()) == n0
    # partial unit: the runner finishes 1 task of a chunk and stops (rc 3); the driver halts that model only; a restart uses -r2 and only the missing ids
    plan2 = dict(plan, runs_root=str(tmp / "runs2"), passes=1)
    os.environ["FAKE_FAIL_TAG"] = "scds-c1-pol-p1-c2"
    h = run(plan2, ["dsflash", "gptoss"])
    assert "dsflash" in h and "exited 3" in h["dsflash"] and "gptoss" not in h, h
    assert len([d for d in os.listdir(tmp / "runs2") if d.startswith("scgp")]) == 12
    assert len(done_ids(plan2, "scds-c1-pol-p1-c2")) == 1
    os.environ.pop("FAKE_FAIL_TAG")
    h = run(plan2, ["dsflash"])
    assert not h and (tmp / "runs2/scds-c1-pol-p1-c2-r2").exists()
    r2 = set(json.load(open(tmp / "runs2/scds-c1-pol-p1-c2-r2/stats.json"))["tasks"])
    first = done_ids(plan2, "scds-c1-pol-p1-c2")
    assert len(r2) == 2 and not (r2 & first) and len(done_all(plan2, "scds-c1-pol-p1-c2")) == 3
    # INT-T-152: a task with max_provider_attempts own provider stops is a missing cell and is not run again; flag-caused stops do not count
    plan5 = dict(plan, runs_root=str(tmp / "runs5"), passes=1)
    plan5["models"] = {"dsflash": dict(models["dsflash"], max_provider_attempts=3)}
    tg = "scds-c1-pol-p1-c2"
    for k, why in enumerate(["HTTP 429 on m: stop flag written", "two failed model calls in a row (APITimeoutError, HTTP None)", "stop flag STOP-m exists (a 429 on this model)", "HTTP 429 on m"]):
        v = variants(tg)[k]
        (tmp / "runs5" / v).mkdir(parents=True)
        (tmp / "runs5" / v / "progress.log").write_text(f"2026-12-16T00:00:00Z STOP at task 1 (s1_1): {why}\n")
        (tmp / "runs5" / v / "stats.json").write_text(json.dumps({"tasks": {"s1_1": {"exception": "Stop"}}}))
    assert provider_stops(plan5, tg, "s1_1") == 3 and provider_stops(plan5, tg, "s1_2") == 0
    n0 = len(open(tmp / "fake.log").readlines())
    assert not run(plan5, ["dsflash"])
    ran = [json.loads(l) for l in open(tmp / "fake.log").readlines()[n0:]]
    ran5 = [r for r in ran if r.get("tag", "").startswith(tg) and "ids" in r]
    assert len(ran5) == 1 and ran5[0]["ids"] == ["s1_2", "s1_3"], ran5
    plan6 = dict(plan5); plan6["models"] = {"dsflash": dict(models["dsflash"], max_provider_attempts=5)}
    assert missing_cells(plan6, "dsflash", tg, ["s1_1"]) == set() and missing_cells(plan, "dsflash", tg, ["s1_1"]) == set()
    plan7 = dict(plan5); plan7["models"] = {"dsflash": dict(models["dsflash"], max_provider_attempts=3, count_stop_reasons=["two failed model calls"])}
    assert provider_stops(plan7, tg, "s1_1", "dsflash") == 1 and missing_cells(plan7, "dsflash", tg, ["s1_1"]) == set()
    plan8 = dict(plan5); plan8["models"] = {"dsflash": dict(models["dsflash"], max_provider_attempts=1, count_stop_reasons=["two failed model calls"])}
    assert missing_cells(plan8, "dsflash", tg, ["s1_1"]) == {"s1_1"}
    # lead change 2026-12-17: with requeue_on_timeout a timeout stop requeues the unit (no halt; the rest of the queue runs; the rerun uses -r2);
    # a 429 stop still halts; without the field a timeout still halts
    os.environ["FAKE_FAIL_TAG"] = "scds-c1-pol-p1-c2"
    for k, (rq, why, halt) in enumerate([(True, "two failed model calls in a row (APITimeoutError, HTTP None)", False),
                                         (True, "HTTP 429 on m: stop flag written", True),
                                         (False, "two failed model calls in a row (APITimeoutError, HTTP None)", True)]):
        os.environ["FAKE_FAIL_WHY"] = why
        p9 = dict(plan, runs_root=str(tmp / f"runs9{k}"), passes=1)
        p9["models"] = {"dsflash": dict(models["dsflash"], requeue_on_timeout=rq, max_provider_attempts=3, count_stop_reasons=["two failed model calls"])}
        h = run(p9, ["dsflash"])
        assert bool(h) == halt, (k, h)
        if not halt:
            assert (tmp / f"runs9{k}/scds-c1-pol-p1-c2-r2").exists() and len(done_all(p9, "scds-c1-pol-p1-c2")) == 3
            assert len([d for d in os.listdir(tmp / f"runs9{k}") if "-r" not in d]) == 12
    # INT-T-160: requeue_reasons narrows requeueing to true timeouts; a server-error stop then halts (the watchdog restarts after a pause)
    os.environ["FAKE_FAIL_WHY"] = "two failed model calls in a row (InternalServerError, HTTP 503)"
    p10 = dict(plan, runs_root=str(tmp / "runs10"), passes=1)
    p10["models"] = {"dsflash": dict(models["dsflash"], requeue_on_timeout=True, requeue_reasons=["two failed model calls in a row (APITimeoutError"],
                                      max_provider_attempts=3, count_stop_reasons=["two failed model calls in a row (APITimeoutError"])}
    h = run(p10, ["dsflash"])
    assert h.get("dsflash", "").endswith("exited 3"), h
    assert provider_stops(p10, "scds-c1-pol-p1-c2", "s1_2", "dsflash") == 0
    os.environ["FAKE_FAIL_WHY"] = "two failed model calls in a row (APITimeoutError, HTTP None)"
    p11 = dict(p10, runs_root=str(tmp / "runs11"))
    assert not run(p11, ["dsflash"]) and provider_stops(p11, "scds-c1-pol-p1-c2", "s1_2", "dsflash") == 1
    os.environ.pop("FAKE_FAIL_TAG"); os.environ.pop("FAKE_FAIL_WHY")
    # ceiling per model: attempts plus the next unit's estimate must fit
    plan3 = dict(plan, runs_root=str(tmp / "runs3"), passes=1)
    plan3["models"] = {"dsflash": dict(models["dsflash"], ceiling=40), "gptoss": models["gptoss"]}
    h = run(plan3, ["dsflash", "gptoss"])
    assert "ceiling" in h.get("dsflash", "") and "gptoss" not in h, h
    assert attempts(plan3, "dsflash") <= 40
    # stop flag halts a model before launching anything
    plan4 = dict(plan, runs_root=str(tmp / "runs4"), passes=1)
    pd = phase_dir(plan4, "gptoss")
    pd.mkdir(parents=True, exist_ok=True)
    (pd / "STOP-x").write_text("{}")
    h = run(plan4, ["gptoss"])
    assert h.get("gptoss") == "stop flag" and not (tmp / "runs4").exists()
    status(plan2, ["dsflash"])
    show_plan(plan)
    os.environ.pop("RQ_RUNNER")
    print("driver selftest ok")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    c = sys.argv[1]
    if c == "selftest":
        import tempfile
        d = tempfile.mkdtemp(prefix="drive-selftest-", dir=str(PK / "inputs/rq/ws5/scratch"))
        try:
            selftest(d)
        finally:
            import shutil
            shutil.rmtree(d, ignore_errors=True)
        sys.exit(0)
    plan = load_plan(sys.argv[2])
    models = sys.argv[sys.argv.index("--models") + 1:] if "--models" in sys.argv else list(plan["models"])
    models = [m for m in models if not m.startswith("--")]
    if c == "plan":
        show_plan(plan)
    elif c == "run":
        only = sys.argv[sys.argv.index("--only-arm") + 1] if "--only-arm" in sys.argv else None
        models = [m for m in models if m in plan["models"]]
        h = run(plan, models, only)
        sys.exit(3 if h else 0)
    elif c == "status":
        status(plan, models)
