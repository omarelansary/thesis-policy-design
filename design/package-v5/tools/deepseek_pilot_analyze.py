"""DeepSeek-V4.1-Flash pilot on ScaDS: the pass rules R1 to R4 and the counts (DEEPSEEK-PILOT-PROTOCOL.md). Counts only; never reads console.log or lm_calls.jsonl.
Run: python3 -I design/package-v5/tools/deepseek_pilot_analyze.py  -> design/package-v5/inputs/main/deepseek-pilot-results.json"""
import collections
import glob
import json
import os
import statistics as S

RUNS = "design/package-v5/inputs/pilot/local/runs-scads"
OUT = "design/package-v5/inputs/main/deepseek-pilot-results.json"
TASKS = json.load(open("design/package-v5/inputs/pilot/PILOT-TASKS.json"))["tasks"]
R_SWEEP = (0.025, 0.05, 0.1, 0.2, 0.5, 1.0)
res = {"arms": {}, "rules": {}}
allrows = []
for arm in ("a1", "ps", "ca", "k0"):
    rows, per, succ, events = [], {}, {}, []
    for d in sorted(glob.glob(f"{RUNS}/dsp-{arm}")) + sorted(glob.glob(f"{RUNS}/dsp-{arm}-r2")):
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        drop = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        rows += [r for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in drop]
        events += [e for e in map(json.loads, open(f"{d}/events.jsonl")) if e.get("task") not in drop]
        ev = json.load(open(f"{d}/evaluation.json"))["individual"]
        for t, rec in st.items():
            if t not in drop:
                per[t] = rec
                succ[t] = bool(ev.get(t, {}).get("success"))
    ok = [r for r in rows if r.get("status") == "ok"]
    allrows += [dict(r, arm=arm) for r in rows]
    pr, ca, co = sum(r["prompt"] for r in ok), sum(r["cached"] for r in ok), sum(r["completion"] for r in ok)
    fresh = pr - ca
    a = dict(tasks=len(per), passed=sum(succ.values()), requests=len(rows), ok_requests=len(ok), errors=len(rows) - len(ok), http_429=sum(1 for r in rows if r.get("http") == 429),
             prompt_tokens=pr, cached_tokens=ca, completion_tokens=co, cached_share=round(ca / pr, 3) if pr else None,
             requests_per_task=round(len(rows) / max(len(per), 1), 2), steps_median=S.median([p["steps"] for p in per.values()]) if per else None,
             terminated=dict(collections.Counter(p.get("terminated") for p in per.values())),
             capped_tasks=sorted(t for t, p in per.items() if p.get("terminated") in ("task_cap", "step_cap")),
             missing_tasks=sorted(set(TASKS) - set(per)),
             first_request_prompt_mean=round(S.mean([r["prompt"] for r in ok if r["id"].endswith("-1")] or [0])),
             max_prompt=max([r["prompt"] for r in ok] or [0]), max_completion=max([r["completion"] for r in ok] or [0]),
             fresh_token_equivalents={str(r): round(fresh + r * ca + 4 * co) for r in R_SWEEP},
             cached_field=dict(collections.Counter(r.get("cached_field") for r in ok)), models=sorted({r.get("model") for r in ok if r.get("model")}))
    if arm == "a1":
        calls = sum(p.get("all_calls", 0) for p in per.values()); fr = sum(p.get("friction_calls", 0) for p in per.values())
        a["a1"] = dict(tool_calls=calls, friction_calls=fr, friction_share=round(fr / calls, 3) if calls else None, searches=sum(p.get("searches", 0) for p in per.values()),
                       needed=sum(p["recall"]["needed"] for p in per.values()), needed_shown=sum(p["recall"]["shown"] for p in per.values()), needed_called=sum(p["recall"]["called"] for p in per.values()))
    if arm == "ps":
        a["ps"] = dict(declared_mean=round(S.mean([p["declared"] for p in per.values()]), 1), tasks_with_at_least_two_declared=sum(1 for p in per.values() if p["declared"] >= 2),
                       needed=sum(p["needed"] for p in per.values()), needed_declared=sum(p.get("declared_needed", 0) for p in per.values()))
    if arm == "ca":
        code = collections.Counter(e["task"] for e in events if e.get("type") == "code" and e.get("chars", 0) > 0)
        a["ca"] = dict(tasks_with_a_code_block=sum(1 for t in per if code.get(t, 0) > 0), code_steps_mean=round(S.mean([code.get(t, 0) for t in per]), 1) if per else None,
                       needed=sum(p["needed"] for p in per.values()), needed_named_in_code=sum(p.get("needed_called", 0) for p in per.values()))
    res["arms"][arm] = a
# rules
arms = res["arms"]
finished = sum(a["tasks"] for a in arms.values()); total = 60
no_err_tasks = sum(1 for a in arms.values() for _ in range(a["tasks"]))
res["rules"]["R1"] = dict(task_runs_finished=finished, of=total, share=round(finished / total, 3), error_requests=sum(a["errors"] for a in arms.values()), verdict=finished / total >= 0.9 and sum(a["errors"] for a in arms.values()) == 0)
absent = sum(a["cached_field"].get("absent", 0) for a in arms.values())
wrong_model = [m for a in arms.values() for m in a["models"] if "deepseek-v4.1-flash" not in m.lower()]
res["rules"]["R2"] = dict(ok_requests=sum(a["ok_requests"] for a in arms.values()), rows_with_cached_field_absent=absent, models_seen=sorted({m for a in arms.values() for m in a["models"]}), verdict=absent == 0 and not wrong_model)
r3a = arms["a1"]["a1"]["friction_share"]; r3b = arms["ps"]["ps"]["tasks_with_at_least_two_declared"] / max(arms["ps"]["tasks"], 1); r3c = arms["ca"]["ca"]["tasks_with_a_code_block"] / max(arms["ca"]["tasks"], 1)
res["rules"]["R3"] = dict(a1_friction_share=r3a, ps_tasks_with_two_or_more_declared_share=round(r3b, 3), ca_tasks_with_a_code_block_share=round(r3c, 3), verdict=(r3a is not None and r3a < 0.2) and r3b >= 0.9 and r3c >= 0.9)
caps = {k: round(len(a["capped_tasks"]) / max(a["tasks"], 1), 3) for k, a in arms.items()}
res["rules"]["R4"] = dict(capped_share_by_arm=caps, verdict=all(v <= 0.2 for v in caps.values()))
res["pilot_passed"] = all(v["verdict"] for v in res["rules"].values())
k0 = arms["k0"]["fresh_token_equivalents"]
res["ratio_to_k0_in_fresh_token_equivalents"] = {k: {r: round(arms[k]["fresh_token_equivalents"][r] / k0[r], 3) for r in k0} for k in ("a1", "ps", "ca")}
json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps({"rules": res["rules"], "pilot_passed": res["pilot_passed"]}, indent=1))
for k, a in arms.items():
    print(k, {x: a[x] for x in ("tasks", "passed", "requests", "errors", "http_429", "prompt_tokens", "cached_share", "requests_per_task", "terminated", "missing_tasks", "first_request_prompt_mean", "max_prompt")})
print("ratio to K0 (fresh-token equivalents, r in 0.025..1.0):", res["ratio_to_k0_in_fresh_token_equivalents"])
