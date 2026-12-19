#!/usr/bin/env python3
"""WS6 shared extraction of the Phase B held-out runs (offline; standard library; no model request).

Writes two tables that every WS6 analysis reads, so all analyses rest on identical rows:
  inputs/rq/ws6/data/taskpasses.jsonl  one row per (model, arm, task) task-pass, selected exactly as eval_analyze.load_arm selects it
                                       (natural folder order, first folder holding the task wins, records with exception "Stop" skipped)
  inputs/rq/ws6/data/calls.jsonl       one row per request of the selected task-passes (ok and error rows)
Self-check: for every arm, the bill recomputed here equals eval_analyze.bill on load_arm's record (printed; exits 1 on mismatch).

  python3 -I tools/rq/ws6_extract.py            (run from design/package-v5)
"""
import collections, glob, json, os, sys

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import eval_analyze as EA  # frozen module, used read-only

RUNS = "inputs/pilot/local/runs-rq-heldout"
OUT = "inputs/rq/ws6/data"
ARMS = {  # model -> list of (label, prefix, arm)
    "deepseek": [("a1", "scds-c1", "a1"), ("pol_nocon", "scds-c1", "pol_nocon"), ("pol", "scds-c1", "pol"), ("pol_noexp", "scds-c1x", "pol_noexp")],
    "gptoss": [("a1", "scgp-c1", "a1"), ("pol", "scgp-c1", "pol"), ("pol_forcectl", "scgp-c1f", "pol")],
    "glm": [("a1", "scgl-c1", "a1"), ("pol", "scgl-c1", "pol"), ("pol_forcectl", "scgl-c1f", "pol")],
}
_spec_cache = {}


def task_meta(folder, tid):
    if tid in _spec_cache: return _spec_cache[tid]
    m = {}
    try:
        s = json.load(open(f"{folder}/data/tasks/{tid}/specs.json")); m["instruction"] = s.get("instruction"); m["task_datetime"] = s.get("datetime")
    except Exception: pass
    try:
        g = json.load(open(f"{folder}/data/tasks/{tid}/ground_truth/metadata.json"))
        for k in ("difficulty", "num_apps", "num_apis", "num_api_calls", "num_solution_code_lines"): m["gt_" + k] = g.get(k)
    except Exception: pass
    _spec_cache[tid] = m; return m


def main():
    os.makedirs(OUT, exist_ok=True)
    tp_out = open(f"{OUT}/taskpasses.jsonl", "w"); call_out = open(f"{OUT}/calls.jsonl", "w")
    bad = 0; counts = collections.Counter()
    for model, arms in ARMS.items():
        for label, prefix, arm in arms:
            ref = EA.load_arm(RUNS, prefix, arm, passes=(1,))
            seen = set()
            for p, d in EA.discover(RUNS, prefix, arm, (1,)):
                try: st = json.load(open(d + "/stats.json"))["tasks"]
                except Exception: continue
                try: ev = json.load(open(d + "/evaluation.json"))["individual"]
                except Exception: ev = {}
                rows = collections.defaultdict(list)
                try:
                    for l in open(d + "/trace/calls.jsonl"):
                        r = json.loads(l); rows[r["task"]].append(r)
                except Exception: pass
                for tid, rec in st.items():
                    if rec.get("exception") == "Stop" or tid in seen: continue
                    seen.add(tid)
                    rs = sorted(rows.get(tid, []), key=lambda r: int(str(r["id"]).rsplit("-", 1)[1]))
                    ok = [r for r in rs if r.get("status") == "ok"]
                    x = ref[(1, tid)]
                    b = EA.bill(x)
                    fresh = sum((r.get("prompt") or 0) - (r.get("cached") or 0) for r in ok); cached = sum(r.get("cached") or 0 for r in ok)
                    out_t = sum(r.get("completion") or 0 for r in ok); reas = sum(r.get("reasoning_tokens") or 0 for r in ok)
                    b2 = fresh + EA.R_REF * cached + EA.OUT_W * out_t
                    if abs(b - b2) > 1e-6 * max(1, b): bad += 1
                    pred = [r for r in ok if r.get("n_tools") == 0]
                    e = ev.get(tid, {}); pol = rec.get("policy") or {}
                    names = rec.get("called_names") or []
                    row = {"model": model, "arm": label, "prefix": prefix, "folder": d, "task": tid, "scen": tid.split("_")[0], "variant": int(tid.split("_")[1]),
                           "success": bool(e.get("success")), "num_tests": e.get("num_tests"), "tests_passed": e.get("passes"), "tests_failed": e.get("failures"),
                           "terminated": rec.get("terminated"), "klass": EA.klass(x), "exception": rec.get("exception"), "refused_400": bool(rec.get("refused_400")),
                           "policy_stop": rec.get("policy_stop"), "place_order": x["place_order"], "place_order_calls": rec.get("place_order_calls"),
                           "place_order_errors": rec.get("place_order_errors"),
                           "steps": rec.get("steps"), "seconds": rec.get("seconds"), "n_ok": len(ok), "n_all": len(rs), "n_err": len(rs) - len(ok),
                           "bill": b, "fresh": fresh, "cached": cached, "prompt": fresh + cached, "completion": out_t, "reasoning": reas,
                           "pred_n": len(pred), "pred_bill": sum((r["prompt"] - r["cached"]) + EA.R_REF * r["cached"] + EA.OUT_W * r["completion"] for r in pred),
                           "latency_sum": round(sum(r.get("latency_s") or 0 for r in ok), 2), "first_ts": ok[0]["ts"] if ok else None, "last_ts": ok[-1]["ts"] if ok else None,
                           "tool_calls_total": rec.get("tool_calls_total"), "called_names": names, "apps_called": sorted({n.split("__")[0] for n in names if "__" in n}),
                           "declared": rec.get("declared"), "declared_names": rec.get("declared_names"), "seeds": rec.get("seeds"), "seeds_called": rec.get("seeds_called"),
                           "searches": rec.get("searches"), "no_matches": rec.get("no_matches"), "shown": rec.get("shown"), "undiscovered_names": rec.get("undiscovered_names"),
                           "recall": rec.get("recall"), "routes": rec.get("routes"), "friction_calls": rec.get("friction_calls"), "all_calls": rec.get("all_calls"),
                           "surface": rec.get("surface"), "policy_info": pol.get("info"), "policy_control": pol.get("control"), "policy_errors": pol.get("policy_errors_so_far")}
                    row.update(task_meta(d, tid))
                    tp_out.write(json.dumps(row) + "\n"); counts[(model, label)] += 1
                    for i, r in enumerate(rs):
                        call_out.write(json.dumps({"model": model, "arm": label, "task": tid, "i": i, "status": r.get("status"), "n_tools": r.get("n_tools"), "n_items": r.get("n_items"),
                                                   "prompt": r.get("prompt"), "cached": r.get("cached"), "completion": r.get("completion"), "reasoning": r.get("reasoning_tokens"),
                                                   "finish": r.get("finish_reason"), "n_tool_calls": len(r.get("tool_calls") or []), "tool_calls": r.get("tool_calls"),
                                                   "latency_s": r.get("latency_s"), "ts": r.get("ts"), "prefix_sha": r.get("prefix_sha"), "tools_sha": r.get("tools_sha")}) + "\n")
            if len(seen) != len(ref): print("COUNT MISMATCH", model, label, len(seen), len(ref)); bad += 1
    for k, v in sorted(counts.items()): print(k, v)
    print("bill mismatches:", bad); sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
