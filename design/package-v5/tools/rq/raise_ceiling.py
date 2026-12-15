#!/usr/bin/env python3
"""Operational helper for AUTH-081 amendment 2 (INT-T-145): DeepSeek's standing ceiling rule.

When `run_drive.py status` reports a projection above the current plan ceiling, the new plan ceiling is
min(CAP, 1.25 x projection, rounded up to 10); the phase file's request_ceiling is the plan ceiling plus the
ablation's share (1,390). Writes a new phase file (~/.e-probe/rq-heldout-dsflash-amendN.json, copy kept in live/)
and a new plan copy (live/heldout-dsflash-resumeN.json), and points the watchdog map at it. Frozen files are not touched.
If the projection exceeds CAP, nothing is written: stop and report (exit 2).

  python3 -I design/package-v5/tools/rq/raise_ceiling.py PLAN.json [--apply]    (dry run without --apply)
"""
import json, math, os, re, subprocess, sys

CAP, ABL = 40000, 1390
WS = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
LIVE = "design/package-v5/inputs/rq/live/"


def main(plan_path, apply):
    os.chdir(WS)
    out = subprocess.run([sys.executable, "-I", "design/package-v5/tools/rq/run_drive.py", "status", plan_path],
                         capture_output=True, text=True).stdout
    m = re.search(r"dsflash: attempts (\d+); projected remaining (\d+); projected total (\d+); ceiling (\d+)", out)
    if not m:
        sys.exit("status output not understood; nothing written")
    att, rem, proj, ceil_ = map(int, m.groups())
    print(f"attempts {att}, projected total {proj}, current ceiling {ceil_}")
    if proj <= ceil_:
        print("projection within the ceiling: nothing to do"); return 0
    if proj > CAP:
        print(f"projection {proj} above the cap {CAP}: STOP AND REPORT (INT-T-145); nothing written"); return 2
    new = min(CAP, int(math.ceil(1.25 * proj / 10.0) * 10))
    plan = json.load(open(plan_path))
    old_pf = os.path.expanduser(plan["models"]["dsflash"]["phase_file"])
    k = 1 + max([int(x) for x in re.findall(r"amend(\d+)", " ".join(os.listdir(os.path.expanduser("~/.e-probe"))))] or [0])
    r = 1 + max(int(x) for x in re.findall(r"heldout-dsflash-resume(\d+)\.json", " ".join(os.listdir(LIVE))))
    pf_new = f"~/.e-probe/rq-heldout-dsflash-amend{k}.json"
    plan_new = f"{LIVE}heldout-dsflash-resume{r}.json"
    print(f"new plan ceiling {new} (1.25 x {proj}, cap {CAP}); phase file request_ceiling {new + ABL}; files {pf_new}, {plan_new}")
    if not apply:
        print("dry run: nothing written"); return 0
    ph = json.load(open(old_pf))
    ph["request_ceiling"] = new + ABL
    ph["NOTE"] += f" | AMENDMENT (standing rule INT-T-145, AUTH-081 am. 2): request_ceiling {new + ABL} (plan ceiling {new} = min(40,000, 1.25 x projection {proj}))."
    json.dump(ph, open(os.path.expanduser(pf_new), "w"), indent=1)
    json.dump(ph, open(f"{LIVE}phase-file-rq-heldout-dsflash-amend{k}.json", "w"), indent=1)
    plan["models"]["dsflash"]["phase_file"] = pf_new
    plan["models"]["dsflash"]["ceiling"] = new
    plan["resume_note"] = (plan.get("resume_note", "") + f" | Ceiling {new} with phase file rq-heldout-dsflash-amend{k}.json "
                           f"(standing rule INT-T-145: 1.25 x projection {proj}, cap 40,000).")
    json.dump(plan, open(plan_new, "w"), indent=1)
    mp = json.load(open(f"{LIVE}auto-resume-plans.json"))
    mp["drive-heldout-dsflash.log"] = plan_new
    json.dump(mp, open(f"{LIVE}auto-resume-plans.json", "w"), indent=1)
    print("written; the watchdog uses the new plan at the next routine restart")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1], "--apply" in sys.argv[2:]))
