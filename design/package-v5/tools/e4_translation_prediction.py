"""Offline mechanical prediction for the layout contrast (lead, 2026-12-07; AUTH-075; sends nothing, reads stored traces only).
Question: if A1's discovered definitions had been appended to the tools array (native layout) instead of delivered as search-result text, how much more would the same stored trajectories have cost through lost cache alone?
Rule fixed BEFORE any new data (derived from Stage A, DeepSeek-V4.1-Flash: a change in the tools array keeps the cached prefix before the changed point, in 64-token blocks; gpt-oss-120b: a change anywhere in the tools array keeps about nothing):
  after a search that returns a definition not shown before, the NEXT request's cached tokens are min(observed cached, retained), retained = floor(rho * L0 / granule) * granule, L0 = prompt tokens of the task's first request (system message + tool block + task text), rho in {0.8, 0.9, 1.0} for DeepSeek (the prefix before the end of the tool block is L0 minus the task text and template tokens), granule 64; hypothetical gpt-oss rule: retained = 80.
The trajectory, the prompt sizes and the outputs are held fixed (a mechanical prediction only: behaviour with native schemas can differ, which is what the experiment measures).
Weights (reference units per million tokens, the same as the Stage A analysis): fresh 1.25, cached 0.1 (or 1.25 for equal prices), output 5.0.
Usage: python3 -I tools/e4_translation_prediction.py OUT.json"""
import json, glob, os, sys, re, statistics, collections
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-scads/"
W = {"cached": dict(fresh=1.25, read=0.1, out=5.0), "equal": dict(fresh=1.25, read=1.25, out=5.0)}


def runs():
    sel = {}  # (pass, task) -> (tag, rows): the latest run tag that holds the task wins (reruns of interrupted tasks)
    for p, pre in ((1, "d1-ds-a1-"), (2, "d2-ds-a1-")):
        for d in sorted(glob.glob(R + pre + "c*")):
            tag = os.path.basename(d); rows = [json.loads(l) for l in open(d + "/trace/calls.jsonl")]; q = {}
            if os.path.exists(d + "/queries.jsonl"):
                for l in open(d + "/queries.jsonl"): j = json.loads(l); q[j["task"]] = j["searches"]
            by = collections.defaultdict(list)
            for r in rows:
                if r.get("status") == "ok": by[r["task"]].append(r)
            for t, rs in by.items():
                if (p, t) not in sel or tag > sel[(p, t)][0]: sel[(p, t)] = (tag, rs, q.get(t, []))
    return sel


def cost(prompt, cached, comp, w): return ((prompt - cached) * w["fresh"] + cached * w["read"] + comp * w["out"]) / 1e6


def predict(sel, rule, w):
    unknown = [0]
    tot0 = tot1 = 0.0; n_events = 0; lost = 0; per_task = []
    for (p, t), (tag, rs, searches) in sorted(sel.items()):
        rs = sorted(rs, key=lambda r: int(r["id"].rsplit("-", 1)[1])); L0 = rs[0]["prompt"]; shown = set(); k = 0; ev_after = set()
        for i, r in enumerate(rs):
            for name in r.get("tool_calls") or []:
                if name == "tools__search":
                    if k < len(searches): new = [n for n in searches[k]["returned"] if n not in shown]; shown.update(searches[k]["returned"])
                    else: new = ["?"]; unknown[0] += 1   # no query record (rerun folders): count the search as bringing a new definition (upper bound)
                    k += 1
                    if new and i + 1 < len(rs): ev_after.add(i + 1)
        b0 = b1 = 0.0
        for i, r in enumerate(rs):
            c0 = r["cached"] or 0; c1 = c0
            if i in ev_after: c1 = min(c0, rule(L0)); n_events += 1; lost += c0 - c1
            b0 += cost(r["prompt"], c0, r["completion"], w); b1 += cost(r["prompt"], c1, r["completion"], w)
        tot0 += b0; tot1 += b1; per_task.append(b1 / b0 if b0 else None)
    return {"bill_A1": round(tot0, 4), "bill_native_layout_predicted": round(tot1, 4), "ratio_total": round(tot1 / tot0, 3), "events_with_new_definitions": n_events, "searches_without_record_counted_as_new": unknown[0], "cached_tokens_lost": lost, "per_task_ratio_median": round(statistics.median(x for x in per_task if x), 3), "per_task_ratio_min_max": [round(min(x for x in per_task if x), 3), round(max(x for x in per_task if x), 3)]}


def main():
    sel = runs(); out = {"n_task_passes": len(sel), "n_requests": sum(len(v[1]) for v in sel.values()), "a1_observed_cached_share": round(sum((r["cached"] or 0) for v in sel.values() for r in v[1]) / sum(r["prompt"] for v in sel.values() for r in v[1]), 3), "rules": {}}
    for rho in (0.8, 0.9, 1.0):
        for wn, w in W.items(): out["rules"][f"deepseek rho={rho} weights={wn}"] = predict(sel, lambda L0, rho=rho: int(rho * L0 // 64) * 64, w)
    for wn, w in W.items(): out["rules"][f"hypothetical gpt-oss rule (retained 80) weights={wn}"] = predict(sel, lambda L0: 80, w)
    json.dump(out, open(sys.argv[1], "w"), indent=1); print(json.dumps(out, indent=1))


if __name__ == "__main__": main()
