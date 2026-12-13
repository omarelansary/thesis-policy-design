#!/usr/bin/env python3
"""Lead (2026-12-13; AUTH-079): operational report of the development pilot (train tasks). Offline; reads the pilot run folders only.
Pre-declared uses (LIVE-REQUEST section 2): (1) the DeepSeek guard-safe rule: list every policy stop of arm `pol` and whether the H twin (`pol_nocon`,
same task) succeeded; any such case is reported to the human before phase B, and nothing is retuned; (2) requests per task-pass by arm (attempts and
ok rows), for rescaling the held-out budget; (3) policy trace checks: predictor request with no tools, declared counts, controller decisions; (4) that
eval_analyze.py runs on the folders. Success rates and bill ratios are printed for the record only: the pilot is not an evaluation (train tasks,
30 tasks, one pass) and its outcomes do not change the frozen policy.
  python3 -I tools/rq/pilot_report.py [--out F]"""
import collections, glob, json, os, statistics, sys

PK = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RUNS = os.path.join(PK, "inputs/pilot/local/runs-rq-train")
sys.path.insert(0, os.path.join(PK, "tools/rq"))
import eval_analyze as E  # noqa: E402


def folders(prefix, arm):
    return sorted(d for d in glob.glob(os.path.join(RUNS, f"{prefix}-{arm}-p1-*")) if os.path.isdir(d))


def load(prefix, arm):
    out = {}
    for d in folders(prefix, arm):
        try: st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception: st = {}
        try: ev = json.load(open(d + "/evaluation.json"))["individual"]
        except Exception: ev = {}
        rows = collections.defaultdict(list)
        if os.path.exists(d + "/trace/calls.jsonl"):
            for l in open(d + "/trace/calls.jsonl"):
                r = json.loads(l); rows[r["task"]].append(r)
        pol = collections.defaultdict(list)
        if os.path.exists(d + "/trace/policy.jsonl"):
            for l in open(d + "/trace/policy.jsonl"):
                r = json.loads(l)
                if r.get("task"): pol[r["task"]].append(r)
        for t, rec in st.items():
            if rec.get("exception") == "Stop" or t in out: continue
            out[t] = {"rec": rec, "success": bool(ev.get(t, {}).get("success")), "rows": rows.get(t, []), "policy": pol.get(t, []), "folder": os.path.basename(d)}
    return out


def main(argv):
    rep = {"note": "operational pilot report (train tasks; not an evaluation)", "models": {}}
    for prefix, arms in (("scds-c1", ["a1", "pol_nocon", "pol"]), ("scgp-c1", ["a1", "pol"]), ("scgp-c1f", ["pol"])):
        m = {}
        data = {a: load(prefix, a) for a in arms}
        for a, D in data.items():
            att = [len(v["rows"]) for v in D.values()]; ok = [sum(1 for r in v["rows"] if r.get("status") == "ok") for v in D.values()]
            term = collections.Counter(v["rec"].get("terminated") for v in D.values())
            pred0 = sum(1 for v in D.values() if v["rows"] and v["rows"][0].get("n_tools") == 0)
            ntools = [max((r.get("n_tools") or 0) for r in v["rows"]) for v in D.values() if v["rows"]]
            ctl = collections.Counter(p.get("action") or p.get("kind") for v in D.values() for p in v["policy"] if p.get("kind") in ("control", "policy_stop"))
            m[a] = {"task_passes": len(D), "attempts_per_task_pass": round(statistics.mean(att), 2) if att else None, "ok_per_task_pass": round(statistics.mean(ok), 2) if ok else None,
                    "attempts_total": sum(att), "terminated": dict(term), "successes": sum(v["success"] for v in D.values()), "first_request_has_no_tools": pred0,
                    "max_declared_tools_median": statistics.median(ntools) if ntools else None, "controller_events": dict(ctl),
                    "place_order_calls": sum(int(v["rec"].get("place_order_calls") or 0) for v in D.values())}
        if prefix == "scds-c1":      # the pre-declared rule
            P, H = data["pol"], data["pol_nocon"]
            stops = [t for t, v in P.items() if str(v["rec"].get("terminated", "")).startswith("policy")]
            m["guard_safe_rule"] = {"policy_stops": len(stops), "stops_where_H_twin_succeeded": sorted(t for t in stops if H.get(t, {}).get("success")),
                                    "stops_where_H_twin_failed_or_missing": sorted(t for t in stops if not H.get(t, {}).get("success")),
                                    "report_to_human_before_phase_B": any(H.get(t, {}).get("success") for t in stops)}
        try:
            arms_e = arms if prefix != "scgp-c1f" else []
            if len(arms_e) >= 2:
                r = E.analyze(RUNS, prefix, arms_e, [(arms_e[-1], "a1")], passes=(1,), boot=500)
                c = r["contrasts"][f"{arms_e[-1]}/a1"]
                m["eval_analyze_runs"] = True
                m["for_the_record_only"] = {"bill_ratio_ref": c["headline_bill_ratio_ref"], "accuracy": {k: c["accuracy"][k] for k in ("diff", "n_task_passes") if k in c.get("accuracy", {})}}
        except Exception as e:  # noqa: BLE001
            m["eval_analyze_runs"] = f"FAILED: {type(e).__name__}: {e}"
        rep["models"][prefix] = m
    txt = json.dumps(rep, indent=1, default=str)
    if "--out" in argv: open(argv[argv.index("--out") + 1], "w").write(txt + "\n")
    print(txt)


if __name__ == "__main__":
    main(sys.argv[1:])
