#!/usr/bin/env python3
"""Lead (2026-12-13; AUTH-080/081): applies GLM-5.3-Flash's pre-approved held-out inclusion rule (GLM-REQUEST section 3, operationalised in
PHASE-B-REQUEST section 2) to the finished pilot. Operational inputs only; success and bill are NOT read.
(1) error rows <= 2% of GLM pilot rows; (2) usage with cached counts reported; (3) <= 1 task-pass with a harness exception;
(4) projected held-out main-plan hours <= the slower of DeepSeek and gpt-oss, each = planned attempts / (measured attempts per process-minute x
planned main processes); attempts per process-minute = unit attempts / unit wall minutes, summed over the pilot's units (driver log start/end lines).
Load (5-minute average below 3.5 with all drivers running) is checked at launch.  python3 -I tools/rq/glm_rule.py [--out F]"""
import collections, datetime, glob, json, os, re, sys

PK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = os.path.join(PK, "inputs/pilot/local/runs-rq-train"); LIVE = os.path.join(PK, "inputs/rq/live")
sys.path.insert(0, os.path.join(PK, "tools/rq"))
import freeze  # noqa: E402
PROC = {"dsflash": 5, "gptoss": 5, "glmflash": 7}
LOGS = {"dsflash": ["drive-pilot-dsflash.log"], "gptoss": ["drive-pilot-gptoss.log", "drive-pilot-gptoss-forcectl.log"], "glmflash": ["drive-pilot-glmflash.log", "drive-pilot-glmflash-forcectl.log"]}
PFX = {"dsflash": "scds-", "gptoss": "scgp-", "glmflash": "scgl-"}


def ts(s):
    return datetime.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")


def rows_of(tag):
    f = os.path.join(RUNS, tag, "trace/calls.jsonl")
    return [json.loads(l) for l in open(f)] if os.path.exists(f) else []


def rate(model):
    start, mins, att = {}, 0.0, 0
    for lg in LOGS[model]:
        p = os.path.join(LIVE, lg)
        if not os.path.exists(p): continue
        for l in open(p):
            m = re.match(r"(\S+) \[\w+\] (start|end) (\S+)", l)
            if not m: continue
            if m.group(2) == "start": start[m.group(3)] = ts(m.group(1))
            elif m.group(3) in start:
                mins += (ts(m.group(1)) - start.pop(m.group(3))).total_seconds() / 60; att += len(rows_of(m.group(3)))
    return att / mins if mins else None, att, round(mins, 1)


def main(argv):
    rows = [r for d in glob.glob(os.path.join(RUNS, "scgl-*")) for r in rows_of(os.path.basename(d))]
    err = sum(1 for r in rows if r.get("status") != "ok")
    cached = sum(1 for r in rows if r.get("status") == "ok" and r.get("cached") is not None)
    exc = 0
    for d in glob.glob(os.path.join(RUNS, "scgl-*")):
        try: st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception: continue
        exc += sum(1 for v in st.values() if v.get("exception") not in (None, "Stop"))
    plan = {m: 417 * freeze.PER_TASK[m]["main"] for m in ("dsflash", "gptoss")}      # measured pilot rates x 1.365 (PHASE-B-REQUEST section 3)
    # GLM (fixed 21:40Z, before the pilot ended): section 3's rule with GLM's final measured rates, not the conservative placeholder used for the
    # ceilings: per arm min(attempts per task-pass x 1.365, 55) for a1 (loops at the cap), attempts per task-pass x 1.365 for pol
    per = {}
    for arm in ("a1", "pol"):
        tp = collections.Counter(r["task"] + "|" + d for d in glob.glob(os.path.join(RUNS, f"scgl-c1-{arm}-p1-*")) for r in rows_of(os.path.basename(d)))
        per[arm] = sum(tp.values()) / len(tp) if tp else None
    plan["glmflash"] = 417 * (min(per["a1"] * 1.365, 55.0) + per["pol"] * 1.365)
    hours = {}
    for m in PROC:
        r, a, mins = rate(m); hours[m] = {"attempts_per_process_min": round(r, 2) if r else None, "pilot_attempts": a, "pilot_process_minutes": mins,
                                          "planned_main_attempts": round(plan[m]), "projected_main_hours": round(plan[m] / (r * PROC[m]) / 60, 1) if r else None}
    ok_rows = len(rows) - err
    crit = {"1_error_rows_le_2pct": {"rows": len(rows), "error_rows": err, "pass": len(rows) > 0 and err <= 0.02 * len(rows)},
            "2_cached_reported": {"ok_rows": ok_rows, "with_cached": cached, "pass": ok_rows > 0 and cached == ok_rows},
            "3_harness_exceptions_le_1": {"task_passes_with_exception": exc, "pass": exc <= 1},
            "4_hours_not_above_slower": {"hours": hours, "pass": hours["glmflash"]["projected_main_hours"] is not None and hours["glmflash"]["projected_main_hours"] <= max(hours["dsflash"]["projected_main_hours"], hours["gptoss"]["projected_main_hours"])}}
    out = {"rule": "GLM-REQUEST section 3 / PHASE-B-REQUEST section 2", "glm_attempts_per_task_pass": per, "criteria": crit, "include_glm": all(c["pass"] for c in crit.values()), "note": "load criterion checked at launch"}
    txt = json.dumps(out, indent=1)
    if "--out" in argv: open(argv[argv.index("--out") + 1], "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
