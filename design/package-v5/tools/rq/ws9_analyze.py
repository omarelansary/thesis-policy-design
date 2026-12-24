#!/usr/bin/env python3
"""WS9 small use test: grade what the online grader could not, then print the tables (offline).
  python3 -I tools/rq/ws9_analyze.py grade MODEL     only after MODEL's runs are done
  python3 -I tools/rq/ws9_analyze.py table
Why grading is needed: v5_policy_v2.py runs a longer source than the file on disk, and the benchmark's grader prints source lines when a check FAILS, so it crashed on failed tasks (and on the tasks after them in the same folder). Without this step only successes would be counted."""
import collections, concurrent.futures as cf, glob, json, os, pathlib, subprocess, sys
PK = pathlib.Path(__file__).resolve().parents[2]; W = PK / "inputs/rq/ws9"; RUNS = PK / "inputs/pilot/local/runs-ws9"; OUT = W / "rescore.json"; M = {"dsflash": "ds", "gptoss": "gp", "glmflash": "gl"}; NAME = {"ds": "DeepSeek", "gp": "gpt-oss", "gl": "GLM"}
ARMS = ["pol_nocon", "m2_a", "m2_b", "m2_abc"]; J = lambda p: json.load(open(p)) if os.path.exists(p) else {}


def run(d, a, b):
    p = subprocess.run([os.path.expanduser("~/r3-work/venv/bin/python"), str(PK / "tools/rq/ws6_rescore.py"), d, ",".join(a), "--check", ",".join(b)], capture_output=True, text=True, timeout=600); L = [l for l in p.stdout.splitlines() if l.startswith("{")]
    return json.loads(L[-1]) if L else sys.exit(p.stderr[-800:])


def grade(mt):
    assert (W / f"live/run-{mt}.log").read_text().rstrip().endswith("done"), "the model's runs are not finished"
    res = J(OUT); jobs = []; same = n = 0
    for d in sorted(glob.glob(str(RUNS / f"sc{M[mt]}-*"))):
        ev = J(d + "/evaluation.json").get("individual", {}); T = [t for t, r in J(d + "/stats.json").get("tasks", {}).items() if r.get("exception") != "Stop"]; jobs.append((d, [t for t in T if t not in ev], {t: bool(ev[t]["success"]) for t in T if t in ev}))
    with cf.ThreadPoolExecutor(2) as ex:
        for (d, a, b), r in zip(jobs, ex.map(lambda j: run(j[0], j[1], list(j[2])), jobs)):
            if a: res[os.path.basename(d)] = r["graded"]
            for t, s in b.items(): n += 1; same += r["check"][t].get("success") == s
    print(mt, "graded offline:", sum(len(j[1]) for j in jobs), "| stored grades reproduced:", same, "of", n)
    old = [d for d in sorted(glob.glob(str(PK / f"inputs/pilot/local/runs-ws8/sc{M[mt]}-m8*"))) if any(not v.get("success") for v in J(d + "/evaluation.json").get("individual", {}).values())][:4]; k = ok = 0
    for d in old:
        F = [t for t, v in J(d + "/evaluation.json")["individual"].items() if not v.get("success")]; r = run(d, [], F)["check"]; k += len(F); ok += sum(r[t].get("success") is False for t in F)
    print("   known failures of earlier runs graded as failures again:", ok, "of", k); json.dump(res, open(OUT, "w"), indent=1)


def load():
    kind = {(M[mt], x["task"]): k for mt, r in J(W / "plans/tasks.json").items() for k, v in r.items() for x in v}; res = J(OUT); T = collections.defaultdict(dict)
    for d in sorted(glob.glob(str(RUNS / "sc*"))):
        b = os.path.basename(d); m, arm = b[2:4], b.split("-")[2]; ev = {**J(d + "/evaluation.json").get("individual", {}), **res.get(b, {})}; bill, n, tk = collections.Counter(), collections.Counter(), collections.defaultdict(collections.Counter)
        if not os.path.exists(d + "/trace/calls.jsonl"): continue
        for r in map(json.loads, open(d + "/trace/calls.jsonl")):
            if r["status"] == "ok": t = r["task"]; bill[t] += r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]; n[t] += 1; tk[t].update(out=r["completion"], new=r["prompt"] - (r["cached"] or 0), cached=r["cached"] or 0)
        for t, s in J(d + "/stats.json").get("tasks", {}).items():
            if s.get("exception") != "Stop" and t in ev: T[m, t][arm] = {"ok": bool(ev[t].get("success")), "bill": bill[t], "turns": n[t], "mod": s.get("modules") or {}, "tag": b, **tk[t]}
    return T, kind


def table():
    T, kind = load(); out = {}
    for m in NAME:
        X = {t: a for (mm, t), a in T.items() if mm == m}; F = {t: a for t, a in X.items() if len(a) == 4}
        if not X: continue
        print(f"\n== {NAME[m]}: tasks with all four versions {len(F)} of 12")
        for t, a in sorted(X.items(), key=lambda q: (kind[m, q[0]], q[0])): print(f"  {kind[m, t]:8s}{t:10s}", " | ".join(f"{'ok ' if a[x]['ok'] else 'NO '}{a[x]['bill']/1e3:4.0f}k {a[x]['turns']:2d}t" + (f" G{a[x]['mod'].get('B_used', 0)}" if "b" in x[3:] else "   ") + (f" C{a[x]['mod']['C_messages']}" if a[x]["mod"].get("C_messages") else "") if x in a else "-" for x in ARMS))
        for k in ("trouble", "typical", "random", "all"):
            G = [a for t, a in F.items() if k in ("all", kind[m, t])]
            if G: o = out[f"{m}/{k}"] = {x: {"solved": sum(a[x]["ok"] for a in G), "n": len(G), "bill_ratio": round(sum(a[x]["bill"] for a in G) / sum(a["pol_nocon"]["bill"] for a in G), 3), "turns": round(sum(a[x]["turns"] for a in G) / len(G), 1)} for x in ARMS}; print(f"  {k:8s} n{len(G):2d}", " | ".join(f"{x} solved {v['solved']} bill {v['bill_ratio']:.2f} turns {v['turns']}" for x, v in o.items()))
        use = {x: sum(a[x]["mod"].get("B_used", 0) > 0 for a in X.values() if x in a) for x in ("m2_b", "m2_abc")}; c = collections.Counter()
        for a in X.values():
            for x in a.values(): c.update({k: v for k, v in x["mod"].items() if k != "on"})
        out[f"{m}/use"] = {"tasks_using_gather": use, "counters": dict(c)}; print("  tasks using Gather", use, "| counters", dict(c))
    json.dump(out, open(W / "results.json", "w"), indent=1)


if __name__ == "__main__": grade(sys.argv[2]) if sys.argv[1] == "grade" else table()
