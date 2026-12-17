"""Pilot P, step 0 (the smoke): what to read after it (INT-T-157, checkpoint-4 task 12). Offline reading of run directories; no model request; no network.
Prints NUMBERS the human reads before the full run, and checks only MECHANICAL invariants (no performance threshold is chosen here; nothing passes or fails on speed or price).
Numbers per arm and overall, from the valid records of the smoke's run directories:
  tasks, requests, failed requests (HTTP codes), cached share of all prompt tokens, cached share of request 1 (the cold start; a warm request 1 means the cache is shared
  across tasks or arms), cached share of requests 2 and later, latency (mean, median, 90th percentile, maximum), tokens per task, billed dollars per task (the provider's
  `cost`) and the ratio of billed to computed cost, reasoning tokens, tools used beyond the seeds, and the seed block's effect on request-1 caching (seeded arm against A1).
Mechanical invariants: one tools_sha across every request of every arm; every successful request has a usage object and the pinned provider; no task has two valid records
(unused records are listed); every task of the plan has a valid record, an unplaceable-seeds record or is listed as given up; the attempts of the driver (exit codes) show the
forced stop and the resume. The resume check itself is a PROCEDURE (SMOKE-PROCEDURE.md): stop the driver with Ctrl-C after the first chunk, and once kill a harness process
(`kill -9`), start the driver again, and compare: this report shows the attempts, the run directories without evaluation and the tasks that were run again.
"""
import json
import os
import statistics
import sys

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import mp_driver as DR  # noqa: E402
import mp_resume as RS  # noqa: E402


def _rows(path):
    out = []
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                if line.strip():
                    out.append(json.loads(line))
    return out


def _pct(xs, p):
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p * (len(xs) - 1))))] if xs else None


def arm_numbers(valid_dirs, tasks):
    """valid_dirs {task: dir}; the requests of each valid task are read from the calls.jsonl of the directory that holds its valid record."""
    cache = {}
    per_task, lat, codes, first, later, tools_sha, providers, no_usage = [], [], {}, [0, 0], [0, 0], set(), set(), 0
    tot = {"prompt": 0, "cached": 0, "completion": 0, "reasoning": 0, "billed": 0.0, "computed": 0.0}
    beyond = []
    for t in tasks:
        d = valid_dirs.get(t)
        if d is None:
            continue
        if d not in cache:
            cache[d] = _rows(os.path.join(d, "trace", "calls.jsonl"))
        rows = [r for r in cache[d] if r.get("task") == t]
        ok = [r for r in rows if r.get("status") == "ok"]
        for r in rows:
            if r.get("status") != "ok":
                codes[str(r.get("http"))] = codes.get(str(r.get("http")), 0) + 1
        for i, r in enumerate(ok):
            p, c = r.get("prompt") or 0, r.get("cached") or 0
            tot["prompt"] += p
            tot["cached"] += c
            tot["completion"] += r.get("completion") or 0
            tot["reasoning"] += r.get("reasoning_tokens") or 0
            tot["billed"] += float(r.get("cost") or 0)
            tot["computed"] += float(r.get("computed_cost") or 0)
            (first if i == 0 else later)[0] += c
            (first if i == 0 else later)[1] += p
            if r.get("latency_s") is not None:
                lat.append(float(r["latency_s"]))
            tools_sha.add(r.get("tools_sha"))
            providers.add(r.get("provider"))
            no_usage += not isinstance(r.get("usage"), dict)
        per_task.append({"task": t, "requests": len(ok), "billed": sum(float(r.get("cost") or 0) for r in ok)})
        st = RS.task_states(d)[0].get(t, {}).get("rec", {})
        beyond.append(len(st.get("used_beyond_seeds") or []))
    n = len(per_task)
    share = lambda a, b: (a / b) if b else None  # noqa: E731
    return {"tasks": n, "requests": sum(x["requests"] for x in per_task), "failed_requests_by_http": codes,
            "cached_share": share(tot["cached"], tot["prompt"]), "request1_cached_share": share(first[0], first[1]), "later_requests_cached_share": share(later[0], later[1]),
            "latency_s": {"mean": statistics.mean(lat) if lat else None, "median": statistics.median(lat) if lat else None, "p90": _pct(lat, 0.9), "max": max(lat) if lat else None},
            "per_task": {"requests": share(sum(x["requests"] for x in per_task), n), "prompt_tokens": share(tot["prompt"], n), "completion_tokens": share(tot["completion"], n),
                         "reasoning_tokens": share(tot["reasoning"], n), "billed_dollars": share(tot["billed"], n), "tools_used_beyond_seeds": share(sum(beyond), n)},
            "billed_over_computed": share(tot["billed"], tot["computed"]), "tools_sha": sorted(x for x in tools_sha if x), "providers": sorted(x for x in providers if x),
            "requests_without_usage": no_usage}


def report(plan, state_dir, mock=False):
    paths = DR.Paths(state_dir, mock)
    out = {"state_dir": state_dir, "arms": {}, "invariants": {}, "attempts": {}}
    all_sha, all_prov, no_usage, dup, missing = set(), set(), 0, {}, {}
    for s in plan["steps"]:
        if s["kind"] == "control":
            groups = {s["id"]: (s["prefix"] + "-", list(plan["control"]["tasks"]))}
        elif s["kind"] == "a1":
            groups = {"a1": (DR.a1_prefix(plan) + "-", DR.all_task_ids(plan))}
        else:
            man = DR.load(plan["populations"][s["pop"]]["manifest"])
            tl = [x["task"] for u in man["users"] for x in u["sessions"] if x["k"] >= 1]
            groups = {a: (f"{s['pop']}-{a}-", tl) for a in s["arms"]}
        for a, (pre, tl) in groups.items():
            st = RS.settle(paths.run_dirs(pre), tl, plan["max_attempts"])
            num = arm_numbers(st["valid"], tl)
            num.update(not_run_unplaceable_seeds=sorted(st["unplaceable"]), given_up=st["given_up"], valid_records_not_used=len(st["unused"]))
            out["arms"][a] = num
            all_sha |= set(num["tools_sha"])
            all_prov |= set(num["providers"])
            no_usage += num["requests_without_usage"]
            if st["unused"]:
                dup[a] = sorted(st["unused"])
            m = [t for t in tl if t not in st["valid"] and t not in st["unplaceable"] and t not in st["given_up"]]
            if m:
                missing[a] = m
            dirs = paths.run_dirs(pre)
            out["attempts"][a] = {"run_directories": len(dirs), "without_evaluation": sorted(os.path.basename(d) for d in dirs if os.path.exists(os.path.join(d, "stats.json")) and not os.path.exists(os.path.join(d, "evaluation.json")))}
    a1 = out["arms"].get("a1")
    for a, num in out["arms"].items():
        if a != "a1" and a1 and a1["request1_cached_share"] is not None and num["request1_cached_share"] is not None:
            num["request1_cached_share_minus_a1"] = num["request1_cached_share"] - a1["request1_cached_share"]
    drv = DR.read_state(paths)
    out["driver_attempts"] = [{"tag": x["tag"], "rc": x["rc"], "tasks": x["tasks"]} for x in drv.get("attempts", [])]
    out["invariants"] = {"one_tools_sha_across_all_requests": len(all_sha) == 1, "tools_sha": sorted(all_sha), "providers_seen": sorted(x for x in all_prov if x),
                         "provider_is_the_pinned_one": all_prov <= {plan["provider"]}, "every_ok_request_has_usage": no_usage == 0, "no_task_with_two_valid_records": not dup,
                         "tasks_with_unused_valid_records": dup, "every_task_settled": not missing, "tasks_without_a_valid_or_settled_record": missing,
                         "quarantined_run_directories": drv.get("quarantined", [])}
    return out


def fmt(rep):
    f = lambda x, d=3: "n/a" if x is None else f"{x:.{d}f}"  # noqa: E731
    L = ["SMOKE READING (numbers for the human; no threshold is applied)"]
    L.append("arm | tasks | requests | cached share | request-1 cached | later-requests cached | latency mean/median/p90/max s | requests per task | billed $ per task | billed/computed | failed")
    for a, n in rep["arms"].items():
        lt = n["latency_s"]
        L.append(f"{a} | {n['tasks']} | {n['requests']} | {f(n['cached_share'])} | {f(n['request1_cached_share'])} | {f(n['later_requests_cached_share'])} | "
                 f"{f(lt['mean'], 1)}/{f(lt['median'], 1)}/{f(lt['p90'], 1)}/{f(lt['max'], 1)} | {f(n['per_task']['requests'], 1)} | {f(n['per_task']['billed_dollars'], 4)} | {f(n['billed_over_computed'], 3)} | {n['failed_requests_by_http'] or 0}")
    L.append("invariants: " + json.dumps(rep["invariants"], sort_keys=True))
    L.append("driver attempts (tag, exit code, tasks): " + "; ".join(f"{x['tag']} rc {x['rc']} n {x['tasks']}" for x in rep["driver_attempts"]))
    L.append("run directories without an evaluation (killed or stopped): " + json.dumps({a: v["without_evaluation"] for a, v in rep["attempts"].items() if v["without_evaluation"]}))
    return "\n".join(L)


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--plan", required=True)
    ap.add_argument("--state-dir", required=True)
    ap.add_argument("--mock", action="store_true")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()
    rep = report(DR.load(a.plan), a.state_dir, a.mock)
    if a.out:
        DR.dump(a.out, rep)
    print(fmt(rep))
