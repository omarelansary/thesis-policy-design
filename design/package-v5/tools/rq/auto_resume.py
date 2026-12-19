#!/usr/bin/env python3
"""Lead (2026-12-14; AUTH-081, PHASE-B-REQUEST section 6): watchdog that automates ONE routine action the lead already takes by hand:
restarting a phase B driver that halted because a task hit the harness rule "two failed model calls in a row" (route timeouts).
It restarts only when ALL hold: the driver for that plan is not running; its log's last line is "driver finished: halted: <unit> exited 3";
the unit's progress.log has that rule as its STOP reason; no STOP-* (429) flag is in the model's phase dir; at most 3 restarts of that driver
in the last hour. Anything else (429 flag, ceiling, queue empty, other reasons) is left to the lead. Every action is appended to
inputs/rq/live/auto-resume.log and to the driver log ("=== auto-resume ...").
  setsid nohup python3 -I design/package-v5/tools/rq/auto_resume.py PLANS.json &      (PLANS.json: {"<log name>": "<plan path>", ...})"""
import calendar, json, os, pathlib, re, subprocess, sys, time

WS = pathlib.Path(__file__).resolve().parents[4]
LIVE = WS / "design/package-v5/inputs/rq/live"
RUNS = WS / "design/package-v5/inputs/pilot/local/runs-rq-heldout"
RULE = "two failed model calls in a row"


def utc():
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def running(plan):
    out = subprocess.run(["pgrep", "-fa", "^python3 -I design/package-v5/tools/rq/run_drive.py run"], capture_output=True, text=True).stdout
    return any(plan in l for l in out.splitlines())


def note(msg):
    with open(LIVE / "auto-resume.log", "a") as f:
        f.write(f"{utc()} {msg}\n")


def main(plans_file):
    hist = {}
    while True:
        plans = json.load(open(plans_file))          # re-read each cycle so the lead can point a driver at a new plan copy
        for logname, plan in plans.items():
            log = LIVE / logname
            if not log.exists() or running(plan):
                continue
            hp = LIVE / f"HOLD-{logname}.json"
            if hp.exists():      # left stopped for the human: only the lead removes the hold, on the human's decision ...
                af = plans_file.replace(".json", "-autohold.json")
                auto = json.load(open(af)).get(logname) if os.path.exists(af) else None
                if not auto:
                    continue
                # ... except where the human set a standing rule (INT-T-154, DeepSeek): after wait_s, retry automatically under the same rules
                try:
                    hts = calendar.timegm(time.strptime(json.load(open(hp))["ts"], "%Y-%m-%dT%H:%M:%SZ"))
                except Exception:
                    hts = hp.stat().st_mtime
                if time.time() - hts < float(auto["wait_s"]):
                    continue
                model = json.load(open(WS / plan))["models"]
                pd = [json.load(open(os.path.expanduser(v["phase_file"])))["phase_dir"] for v in model.values()][0]
                stamp = utc().replace(":", "").replace("-", "")
                for f in (WS / pd).glob("STOP-*"):
                    f.rename(f.with_name(f"cleared-{stamp}-{f.name}.json"))
                hp.rename(LIVE / f"cleared-{stamp}-{hp.name}")
                sf = plans_file.replace(".json", "-short429.json")
                if os.path.exists(sf):
                    d = json.load(open(sf))
                    if logname in d:
                        d[logname]["since"] = utc(); json.dump(d, open(sf, "w"), indent=1)      # the 429 count starts at the retry
                hist[logname] = []
                with open(log, "a") as f:
                    f.write(f"=== auto-retry after a hold ({auto.get('source')}, waited {int(time.time() - hts)} s) {utc()}\n")
                subprocess.Popen(["python3", "-I", "design/package-v5/tools/rq/run_drive.py", "run", plan, "--models", list(model)[0]], cwd=WS,
                                 stdout=open(log, "a"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
                hist[logname] = [time.time()]
                note(f"{logname}: hold cleared after {int(time.time() - hts)} s and {plan} restarted ({auto.get('source')})")
                continue
            lines = log.read_text().splitlines()
            last = lines[-1] if lines else ""
            m = re.search(r"driver finished: halted: (\S+) exited 3", last)
            if not m:
                continue
            unit = m.group(1)
            prog = RUNS / unit / "progress.log"
            stop = [l for l in prog.read_text().splitlines() if " STOP at " in l] if prog.exists() else []
            model = json.load(open(WS / plan))["models"]
            pd = [json.load(open(os.path.expanduser(v["phase_file"])))["phase_dir"] for v in model.values()][0]
            flags = list((WS / pd).glob("STOP-*"))
            recent = [t for t in hist.get(logname, []) if time.time() - t < 3600]
            if len(recent) >= 3:
                # 2026-12-16 fix: persistent, like the 429 rule (before, the restart cap lapsed once the restarts aged out of the hour)
                json.dump({"ts": utc(), "flags": [f.name for f in flags], "restarts_last_hour": len(recent), "rule": "restart cap (3 per hour)"}, open(LIVE / f"HOLD-{logname}.json", "w"))
                note(f"{logname}: 3 auto-resumes in the last hour; left halted for the lead (hold written)")
                continue
            s429 = json.load(open(plans_file.replace(".json", "-short429.json"))).get(logname) if os.path.exists(plans_file.replace(".json", "-short429.json")) else None
            if flags and s429:
                # INT-T-141 (DeepSeek only): a 429 with retry-after <= max_retry_after is routine: wait 120 s after it, archive the flag, restart;
                # if max_per_hour 429s have come within the last hour (counting only those since s429["since"]), leave it for the human
                fl = json.load(open(flags[0])); ts = calendar.timegm(time.strptime(fl["ts"], "%Y-%m-%dT%H:%M:%SZ"))
                if float(fl.get("retry_after") or 999) > s429["max_retry_after"]:
                    continue
                lim = [json.loads(l) for l in open(WS / pd / "limits-series.jsonl")]
                n = sum(1 for r in lim if r.get("st") == 429 and r["ts"] >= s429["since"] and calendar.timegm(time.strptime(r["ts"], "%Y-%m-%dT%H:%M:%SZ")) > time.time() - 3600)
                if n >= s429["max_per_hour"]:
                    # 2026-12-16 fix: the stop is persistent (the human's rule: three within an hour stop the model FOR THE HUMAN); before, the
                    # sliding hour let the watchdog resume once the oldest 429 aged out (it did so twice on 2026-12-15 23:34Z and 23:38Z)
                    json.dump({"ts": utc(), "flag": fl, "n_429_last_hour": n, "rule": s429.get("source")}, open(LIVE / f"HOLD-{logname}.json", "w"))
                    note(f"{logname}: {n} 429s within the last hour; left stopped for the human (hold written; {s429.get('source')})")
                    continue
                if time.time() - ts < max(120, float(fl.get("retry_after") or 0)):     # wait at least 120 s, or the retry-after if longer
                    continue
                flags[0].rename(flags[0].with_name("cleared-" + fl["ts"].replace(":", "").replace("-", "") + "-" + flags[0].name + ".json"))
                note(f"{logname}: short-retry 429 at {fl['ts']} (retry-after {fl.get('retry_after')}): flag archived ({n} in the last hour)")
                stop = [f"short-retry 429 at {fl['ts']}"]; why = "short-retry 429"      # fall through to the restart below
            elif flags:
                continue
            else:
                why = RULE
            if why == RULE and (not stop or RULE not in stop[-1]):
                continue
            mt = list(model)[0]
            with open(log, "a") as f:
                f.write(f"=== auto-resume after '{why}' ({unit}) {utc()}\n")
            subprocess.Popen(["python3", "-I", "design/package-v5/tools/rq/run_drive.py", "run", plan, "--models", mt], cwd=WS,
                             stdout=open(log, "a"), stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, start_new_session=True)
            hist[logname] = recent + [time.time()]; hist.pop(logname + "!", None)
            note(f"{logname}: restarted {plan} after {unit} ({stop[-1][:120]})")
        time.sleep(60)


if __name__ == "__main__":
    main(sys.argv[1])
