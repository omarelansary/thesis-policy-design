#!/usr/bin/env python3
"""Stage C driver (AUTH-075 prepared, AUTH-076 executes): plan, run and status for one model. Sends nothing by itself: every request goes through tools/run_scripts/phasec_run.sh and the gate in v5_phasec.py,
which refuse without the human's phase file and key file.
  python3 -I design/package-v5/tools/stagec_drive.py plan   MODELTAG            ordered runs and the base-grid request estimate (offline)
  python3 -I design/package-v5/tools/stagec_drive.py run    MODELTAG [--c0|--c1|--all]   execute the plan (resumable; one automatic rerun of missing tasks per run; halts on any stop)
  python3 -I design/package-v5/tools/stagec_drive.py status MODELTAG            counts, measured requests per task-pass, projection rule, unplanned attempts, rate and ETA
MODELTAG: dsflash or gptoss. Order of value (22, section 7): C0; pass 1 of A1, TA, A1-S, X0 on the 3 chunks; K0; pass 2 of the same; A1-SP and H pass 1; A1-SP and H pass 2. Within a group, chunks in order and the arm order rotated (Latin square)."""
import json, os, pathlib, subprocess, sys, threading, time, datetime
WS = pathlib.Path("/home/omar/Documents/thesis-policy-design"); PK = WS / "design/package-v5"; RUNS = pathlib.Path(os.environ.get("STAGEC_RUNS") or PK / "inputs/pilot/local/runs-scads"); TASKS = PK / "inputs/main/MAIN-TASKS.json"
PAD = "design/package-v5/inputs/stagec/pad-sizes-a1sp-deepseek.json"
MODELS = {"dsflash": ("ds", "deepseek-ai/DeepSeek-V4.1-Flash"), "gptoss": ("gp", "openai/gpt-oss-120b")}
EST = {"a1": 13.5, "ta": 13.5, "a1s": 11.0, "a1sp": 11.0, "x0": 9.5, "k0": 8.5, "h": 11.4}      # requests per task-pass, estimates of the boundaries file (measured replaces them)
RESERVE = {"dsflash": 1800, "gptoss": 2300}


def specs(mt):
    m = MODELS[mt][0]; T = json.load(open(TASKS)); chunks, so = T["chunks"], T["scenario_order"]
    c0 = [t for t in T["tasks"] if t.split("_")[0] in so[:2]]; out = []
    for a in ("a1", "ta", "a1s", "x0", "a1sp", "h", "k0"):
        out.append(dict(phase="c0", arm=a, p=1, chunk=0, ids=c0, group=0))
    tier1 = ["a1", "ta", "a1s", "x0"]
    def add(arms, p, group):
        for c in range(3):
            k = (c + p - 1) % len(arms)
            for a in arms[k:] + arms[:k]:
                out.append(dict(phase="c1", arm=a, p=p, chunk=c + 1, ids=chunks[c], group=group))
    add(tier1, 1, 1); add(["k0"], 1, 2); add(tier1, 2, 3); add(["a1sp", "h"], 1, 4); add(["a1sp", "h"], 2, 5)
    for s in out: s["tag"] = f"sc{m}-{s['phase']}-{s['arm']}-p{s['p']}-c{s['chunk']}"
    return out


def cmd(mt, s, tag, ids):
    a = "ks" if s["arm"] == "x0" else s["arm"]
    c = ["bash", os.environ.get("STAGEC_RUNNER") or str(PK / "tools/run_scripts/phasec_run.sh"), mt, "--tag", tag, "--arm", a, "--task-file", str(TASKS), "--min-interval", os.environ.get("STAGEC_MIN_INTERVAL", "8"), "--ids", *ids]
    if s["arm"] == "x0": c += ["--size", "20"]
    if s["arm"] == "a1sp": c += ["--pad-file", str(WS / PAD)]
    return c


def variants(tag): return [tag] + [f"{tag}-r{k}" for k in range(2, 31)]


def done_all(tag):
    out = set()
    for v in variants(tag): out |= done_ids(v)
    return out


def next_tag(tag):
    """The harness refuses an existing run folder, so every (re)start of a run uses the first unused tag: tag, tag-r2, tag-r3, ..."""
    for v in variants(tag):
        if not (RUNS / v).exists(): return v
    return None


def done_ids(tag):
    try:
        st = json.load(open(RUNS / tag / "stats.json"))["tasks"]
        return {t for t, r in st.items() if r.get("exception") != "Stop"}
    except Exception:
        return set()


def phase_cfg(mt):
    f = os.environ.get("E_PHASE_AUTH_FILE") or os.path.expanduser(f"~/.e-probe/phaseC-{mt}.json")
    return json.load(open(f))


def pdir(mt):
    d = pathlib.Path(phase_cfg(mt)["phase_dir"]); return d if d.is_absolute() else WS / d


def run(mt, which):
    cfg = phase_cfg(mt); n = int(cfg.get("max_processes", 3)); stop = pdir(mt) / ("STOP-" + "".join(ch if ch.isalnum() else "-" for ch in MODELS[mt][1]).replace("--", "-"))
    q = [s for s in specs(mt) if which == "all" or (which == "c0") == (s["phase"] == "c0")]; lock = threading.Lock(); halt = {"why": None}; pdir(mt).mkdir(parents=True, exist_ok=True); log = open(pdir(mt) / "driver.log", "a")
    def note(x):
        with lock: log.write(f"{datetime.datetime.utcnow().isoformat()}Z {x}\n"); log.flush(); print(x, flush=True)
    def worker():
        while True:
            with lock:
                if halt["why"] or not q: return
                s = q.pop(0)
            for attempt in range(2):
                ids = [t for t in s["ids"] if t not in done_all(s["tag"])]
                tag = next_tag(s["tag"])
                if not ids: break
                if tag is None: halt["why"] = f"{s['tag']}: no unused rerun tag left"; return
                if halt["why"] or any(pdir(mt).glob("STOP-*")): halt["why"] = halt["why"] or "stop flag"; return
                note(f"start {tag} arm {s['arm']} tasks {len(ids)}")
                rc = subprocess.run(cmd(mt, s, tag, ids), capture_output=True, text=True).returncode
                note(f"end {tag} rc {rc}")
                if rc != 0:
                    halt["why"] = f"{tag} exited {rc}"; return           # a stop (rc 3: Stop, e.g. 429, ceiling) or an error: the lead diagnoses; nothing restarts silently
    th = [threading.Thread(target=worker) for _ in range(n)]
    [t.start() for t in th]; [t.join() for t in th]
    note(f"driver finished: {'halted: ' + halt['why'] if halt['why'] else 'queue empty'}")


def status(mt):
    sp = specs(mt); cfg = None
    try: cfg = phase_cfg(mt)
    except Exception: pass
    ceil = cfg["request_ceiling"] if cfg else {"dsflash": 10700, "gptoss": 11200}[mt]; tot = {}; per = {}; att = 0; unplanned = 0; times = []
    for s in sp:
        for tag in variants(s["tag"]):
            f = RUNS / tag / "trace/calls.jsonl"
            if not f.exists(): continue
            L = [json.loads(l) for l in open(f)]; att += len(L)
            try: stopped = {t for t, r in json.load(open(RUNS / tag / "stats.json"))["tasks"].items() if r.get("exception") == "Stop"}
            except Exception: stopped = set()
            unplanned += sum(1 for x in L if x.get("status") != "ok" or x.get("task") in stopped)      # failures and attempts of tasks cut by a stop (they are redone); a rerun's completed tasks are planned work
            d = done_ids(tag); a = per.setdefault(s["arm"], {"tp": 0, "req": 0, "c1": 0}); a["req"] += len(L); a["tp"] += len(d)
            times += [x["ts"] for x in L]
    rows = []; remaining = 0.0
    for s in sp:
        have = len(done_all(s["tag"])); miss = len(s["ids"]) - have
        r = per.get(s["arm"], {}); rate = (r["req"] / r["tp"]) if r.get("tp") else EST[s["arm"]]; remaining += max(0, miss) * rate
    planned = sum(len(s["ids"]) * EST[s["arm"]] for s in sp)
    print(f"{mt}: attempts so far {att}; planned base (estimates) {planned:.0f}; projected remaining {remaining:.0f}; projected total {att + remaining:.0f}; ceiling {ceil}; reserve {RESERVE[mt]}; unplanned attempts {unplanned} (stop rule: above {RESERVE[mt] // 2})")
    print("PROJECTION RULE", "VIOLATED: stop and report" if att + remaining > ceil else "ok", "| UNPLANNED RULE", "VIOLATED: stop and report" if unplanned > RESERVE[mt] // 2 else "ok")
    for a, r in sorted(per.items()): print(f"  arm {a}: task-passes done {r['tp']}, requests {r['req']}, measured requests per task-pass {r['req'] / r['tp'] if r['tp'] else float('nan'):.2f} (estimate {EST[a]})")
    if len(times) > 20:
        t = sorted(datetime.datetime.fromisoformat(x.replace("Z", "")) for x in times); last = [x for x in t if (t[-1] - x).total_seconds() < 3600]
        rate = len(last) / max(1.0, (last[-1] - last[0]).total_seconds() / 60); eta_h = remaining / rate / 60 if rate else float("inf")
        exp = cfg["expires"] if cfg else "2026-12-11"
        print(f"  request rate last hour {rate:.1f}/min; remaining {remaining:.0f} requests: about {eta_h:.1f} h; phase expiry {exp} (end of day); margin required 6 h")


if __name__ == "__main__":
    c, mt = sys.argv[1], sys.argv[2]
    if mt not in MODELS: sys.exit("MODELTAG: dsflash or gptoss")
    if c == "plan":
        sp = specs(mt); tot = 0
        for s in sp:
            e = len(s["ids"]) * EST[s["arm"]]; tot += e; print(f"group {s['group']} {s['tag']:28s} arm {s['arm']:5s} tasks {len(s['ids']):2d} est requests {e:6.0f}")
        c0 = sum(len(s["ids"]) * EST[s["arm"]] for s in sp if s["phase"] == "c0"); print(f"C0 {c0:.0f}; C1 {tot - c0:.0f}; base total {tot:.0f}; reserve {RESERVE[mt]}; ceiling {tot + RESERVE[mt]:.0f}")
    elif c == "check":            # validates the human's two files without sending anything
        bad = []; kf = os.path.expanduser("~/.e-probe/scads.key")
        try: cfg = phase_cfg(mt)
        except Exception as e: sys.exit(f"REFUSED: the phase file cannot be read ({type(e).__name__}); nothing was sent")
        if not os.path.isfile(kf): bad.append("key file missing")
        elif oct(os.stat(kf).st_mode & 0o777) not in ("0o600", "0o400"): bad.append("key file mode must be 600 or 400")
        want = {"auth": "AUTH-076", "stage": "C", "phase": True, "model": MODELS[mt][1], "base_url": "https://llm.scads.ai/v1"}
        bad += [f"{k} must be {v!r}" for k, v in want.items() if cfg.get(k) != v]
        bad += [k for k in ("request_ceiling", "min_interval_floor_s", "max_processes", "max_requests_per_min", "max_parallel", "out_tokens_per_min", "aggregate_min_interval_s") if not isinstance(cfg.get(k), (int, float)) or cfg[k] <= 0]
        bad += [f"arm {a} missing" for a in ("a1", "ta", "a1s", "a1sp", "ks", "k0", "h") if a not in cfg.get("arms", [])]
        if str(cfg.get("expires", "")) < datetime.date.today().isoformat(): bad.append("expired")
        if cfg.get("max_processes", 9) > 3: bad.append("max_processes above 3")
        if bad: sys.exit("REFUSED: " + "; ".join(bad) + "; nothing was sent")
        print(f"CHECK OK (no request sent): {MODELS[mt][1]}, ceiling {cfg['request_ceiling']}, {cfg['max_requests_per_min']}/min, parallel {cfg['max_parallel']}, {cfg['out_tokens_per_min']} output tokens/min, floor {cfg['min_interval_floor_s']} s, processes {cfg['max_processes']}, expires {cfg['expires']}")
    elif c == "run": run(mt, "all" if "--all" in sys.argv else "c0" if "--c0" in sys.argv else "c1")
    elif c == "status": status(mt)
