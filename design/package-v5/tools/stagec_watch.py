"""Stage C watcher (human's order of 2026-12-11, INT-T-130): probe a stopped model every 30 minutes, save every probe to a file, and when a probe returns HTTP 200
clear that model's stop flag and restart its driver; write an EVENT line for the lead. Does nothing to a model whose driver is running (its own traffic shows liveness).
Guards: never restarts a finished model (driver.log "queue empty"), nor within 20 attempts of the phase file's ceiling, nor after 3 starts that die within 2 minutes without a stop flag
(needs the human), nor after the expiry time. Probes and restarts are counted against the ceilings through the ledgers. Does not read the key itself (the probe script does).
  python3 -I tools/stagec_watch.py dsflash gptoss [--interval 1800] [--until 2026-12-11T23:55:00Z]
Events: design/package-v5/inputs/stagec/watch/watch.log (lines starting EVENT), every probe: watch/probes.jsonl
"""
import argparse, calendar, glob, json, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
ap = argparse.ArgumentParser()
ap.add_argument("models", nargs="+"); ap.add_argument("--interval", type=float, default=1800.0); ap.add_argument("--until", default="2026-12-11T23:55:00Z")
ap.add_argument("--out", default=os.path.join(ROOT, "package-v5", "inputs", "stagec", "watch"))
ap.add_argument("--phase-dir", action="append", default=[], help="model=dir (tests)"); ap.add_argument("--ceiling", action="append", default=[], help="model=N (tests)")
ap.add_argument("--probe-cmd", default=f"python3 -I {HERE}/stagec_probe.py {{m}}"); ap.add_argument("--driver-cmd", default=f"python3 -I {HERE}/stagec_drive.py run {{m}} --c1")
ap.add_argument("--pgrep", default="stagec_drive.py run {m} "); ap.add_argument("--once", action="store_true")
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
utc = lambda: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
PH = {"dsflash": "phase-dsflash", "gptoss": "phase-gptoss"}


def log(s, ev=False):
    line = f"{utc()} {'EVENT ' if ev else ''}{s}"
    with open(os.path.join(a.out, "watch.log"), "a") as f: f.write(line + "\n")
    print(line, flush=True)


def phase_dir(m):
    for x in a.phase_dir:
        k, v = x.split("=", 1)
        if k == m: return v
    return os.path.join(ROOT, "package-v5", "inputs", "stagec", PH[m])


def ceiling(m):
    for x in a.ceiling:
        k, v = x.split("=", 1)
        if k == m: return int(v)
    return int(json.load(open(os.path.expanduser(f"~/.e-probe/phaseC-{m}.json")))["request_ceiling"])


def attempts(m):
    n = 0
    for f in glob.glob(os.path.join(phase_dir(m), "ledger-*.jsonl")):
        for l in open(f):
            if '"kind": "pending"' in l: n += 1
    return n


def running(m):
    r = subprocess.run(["pgrep", "-f", a.pgrep.format(m=m)], capture_output=True, text=True)
    return any(x.strip() and int(x) != os.getpid() for x in r.stdout.split())      # the watcher's own command line may contain the pattern


def finished(m):
    p = os.path.join(phase_dir(m), "driver.log")
    lines = open(p).read().splitlines() if os.path.exists(p) else []
    return bool(lines) and "queue empty" in lines[-1]


def probe(m):
    r = subprocess.run(a.probe_cmd.format(m=m).split(), capture_output=True, text=True, timeout=300)
    try: d = json.loads(r.stdout)
    except Exception: d = {"http": None, "error": (r.stdout + r.stderr)[-200:]}
    rec = {"ts": utc(), "model": m, "http": d.get("http"), "latency_s": d.get("latency_s"), "limits": d.get("limits")}
    with open(os.path.join(a.out, "probes.jsonl"), "a") as f: f.write(json.dumps(rec) + "\n")
    return rec


def to_epoch(s): return calendar.timegm(time.strptime(s, "%Y-%m-%dT%H:%M:%SZ"))


state = {m: {"starts": [], "quick": 0, "stopped": False} for m in a.models}
log(f"watcher started for {a.models}; every {a.interval:.0f} s; until {a.until}", ev=True)
while True:
    if time.time() > to_epoch(a.until):
        log("window over (expiry time reached): watcher exits", ev=True); break
    pending = 0
    for m in a.models:
        s = state[m]
        if s["stopped"]: continue
        if running(m):
            pending += 1
            continue
        if finished(m):
            log(f"{m}: driver finished with an empty queue; no further action", ev=True); s["stopped"] = True; continue
        if s["starts"] and time.time() - s["starts"][-1] < 120 and not any(os.path.basename(x).startswith("STOP-") for x in glob.glob(os.path.join(phase_dir(m), "STOP-*"))):
            s["quick"] += 1; s["starts"].pop()
            log(f"{m}: a restarted driver ended within 2 minutes without a stop flag (quick failure {s['quick']} of 3)", ev=True)
        if s["quick"] >= 3:
            log(f"{m}: three quick failures without a stop flag: the watcher stops handling {m}; the human or the lead must look", ev=True); s["stopped"] = True; continue
        c, n = ceiling(m), attempts(m)
        if n >= c - 20:
            log(f"{m}: {n} attempts against the ceiling {c}: not restarting (raising the ceiling is the human's)", ev=True); s["stopped"] = True; continue
        pending += 1
        rec = probe(m)
        log(f"{m}: probe HTTP {rec['http']} (attempts {n}/{c})")
        if rec["http"] == 200:
            for x in glob.glob(os.path.join(phase_dir(m), "STOP-*")): os.remove(x)
            env = dict(os.environ, STAGEC_MIN_INTERVAL="16")
            subprocess.Popen(a.driver_cmd.format(m=m).split(), env=env, stdout=open(os.path.join(a.out, f"driver-{m}.out"), "a"), stderr=subprocess.STDOUT, start_new_session=True)
            s["starts"].append(time.time())
            log(f"{m}: probe passed at {rec['ts']}; stop flag cleared and the driver restarted (attempts {n}/{c})", ev=True)
    if a.once or pending == 0:
        if pending == 0: log("nothing left to watch: watcher exits", ev=True)
        break
    time.sleep(a.interval)
