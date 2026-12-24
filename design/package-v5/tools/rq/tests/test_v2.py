#!/usr/bin/env python3
"""Offline tests of policy version 2 (tools/v5_policy_v2.py). Mock runs in the real AppWorld environment with a scripted model; no request, no key.  python3 -I tools/rq/tests/test_v2.py"""
import concurrent.futures as cf, importlib.util, json, pathlib, shutil, subprocess
HERE = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("thp", HERE / "test_harness_policy.py"); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
check, jl = H.check, H.jl; V1, V2 = H.HARNESS, H.TOOLS / "v5_policy_v2.py"


def run(harness, tag, arm, tf, R, extra=()):
    cmd = [H.VENV_PY, str(harness), "--mock", "--tag", tag, "--arm", arm, "--model", "m/t", "--base", "http://localhost:1/v1", "--split", "train", "--task-file", str(tf), "--limit", "2", "--price", "0.2,0.02,0.6",
           "--dump-requests", "--runs-root", str(R), "--force-stub", "--loo-history", *extra]
    r = subprocess.run(cmd, capture_output=True, text=True, env={"PATH": H.os.environ["PATH"], "HOME": H.os.environ["HOME"], "V5P_STUB_PROFILE": "expose"}, cwd=str(H.PK.parents[1])); return r, R / tag


def main():
    train = [l.strip() for l in open(H.AW + "/data/datasets/train.txt") if l.strip()][:2]; tf = H.write_taskfile("t2.json", train); R = H.TMP / "runs"
    jobs = {"v1": (V1, "pol_nocon"), "v2": (V2, "pol_nocon"), "a": (V2, "m2_a"), "b": (V2, "m2_b"), "c": (V2, "m2_c"), "abc": (V2, "m2_abc"), "full": (V1, "pol_full"), "rabc": (V2, "m2_rabc")}
    mem = H.TMP / "mem.json"; mem.write_text(json.dumps({train[0]: {"tools": ["venmo__show_transactions", "gmail__show_inbox_threads"], "source": "x_1"}})); X = {"full": ("--mem-file", str(mem)), "rabc": ("--mem-file", str(mem))}
    with cf.ThreadPoolExecutor(3) as ex: res = {k: f.result() for k, f in {k: ex.submit(run, h, "v-" + k, arm, tf, R, X.get(k, ())) for k, (h, arm) in jobs.items()}.items()}
    for k in jobs: check(f"{k}: exit code", res[k][0].returncode == 0, (res[k][0].stdout + res[k][0].stderr)[-900:])
    Q = lambda k: [r["body_sha"] for r in jl(res[k][1] / "trace/requests.jsonl")]; C = lambda k: jl(res[k][1] / "trace/calls.jsonl"); st = lambda k: json.load(open(res[k][1] / "stats.json")); io = lambda k: "".join(open(f, errors="replace").read() for f in res[k][1].rglob("environment_io.md"))
    seen = lambda k: "".join(open(f, errors="replace").read() for f in res[k][1].rglob("lm_calls.jsonl"))
    real = lambda k: {t for t in __import__("re").findall(r"'access_token': '([^']{60,})'", io(k))}      # the tokens really used; the benchmark's example dialogues contain made-up ones
    check("no module on: request bodies identical to the frozen harness", Q("v1") == Q("v2") and len(Q("v1")) > 8, f"{len(Q('v1'))} {len(Q('v2'))}")
    for k, n in (("a", 20), ("b", 21), ("c", 20), ("abc", 21)):
        N = {r["n_tools"] for r in C(k) if r["n_tools"]}; check(f"{k}: tool count constant", N == {n}, str(N)); check(f"{k}: tool list never changes within a task", all(len({r["tools_sha"] for r in C(k) if r["n_tools"] and r["task"] == t}) == 1 for t in train))
    for k in jobs:
        ts = st(k)["tasks"]; check(f"{k}: both tasks finished", len(ts) == 2 and all(not r["exception"] for r in ts.values()), str({t: r["exception"] for t, r in ts.items()}))
        ev = json.load(open(res[k][1] / "evaluation.json")); check(f"{k}: failed tasks are graded, not lost", len(ev["individual"]) == 2 and not ev["per_task_errors"] and not any(v["success"] for v in ev["individual"].values()), str(ev["per_task_errors"]))
    for k in ("a", "abc"):
        m = list(st(k)["tasks"].values())[0]["modules"]; check(f"{k}: the agent never sees a token, the login works by name", len(real(k)) >= 1 and not any(t in seen(k) for t in real(k)) and "venmo_token" in seen(k) and m["A_names_used"] >= 1 and '"amount"' in seen(k).replace('\\', ''), str(m))
    check("b: without A the token is visible", any(t in seen("b") for t in real("b")))
    for k in ("b", "abc"):
        m = list(st(k)["tasks"].values())[0]["modules"]; check(f"{k}: gather ran all pages and returned less", m.get("B_used") == 1 and m.get("B_calls_run", 0) >= 2 and m["B_returned_chars"] < .5 * m["B_raw_chars"] and m.get("B_refused") == 1, str(m))
        check(f"{k}: gather refuses a changing and an unknown tool, counters line hidden", "only runs tools that read" in seen(k) and "unknown tool" in seen(k) and "##V2" not in seen(k).replace("_v2_gather", ""))
    for k in ("c", "abc"):
        m = list(st(k)["tasks"].values())[0]["modules"]; q = jl(res[k][1] / "trace/requests.jsonl"); check(f"{k}: stop message after every three empty steps (abc also has two refused calls), limit lowered", m.get("C_messages") == (1 if k == "c" else 2) and "brought nothing new" in seen(k) and {r["max_tokens"] for r in q} >= {16384, 4096}, str(m) + str({r["max_tokens"] for r in q}))
    p = [r for r in jl(res["rabc"][1] / "trace/policy.jsonl") if r["task"] == train[0]]; n = [r["n_tools"] for r in C("rabc") if r["task"] == train[0]]
    check("v1 plus modules: memory replaces the prediction, tools 17 + 2 + Gather", n[0] == 20 and any(r["kind"] == "exposure" and r.get("why") == "memory hit" for r in p), str(n))
    check("v1 plus modules: the early search still asks the predictor (Check)", n.count(0) == 1 and any(r["kind"] == "check" and r["alarm"] == "early search" for r in p) and set(n) == {0, 20}, str(n))
    check("v1 plus modules: without a memory the task starts as in v0", [r["n_tools"] for r in C("rabc") if r["task"] == train[1]][:2] == [0, 21])
    check("v1 plus modules: all modules act", all(list(st("rabc")["tasks"].values())[0]["modules"].get(k, 0) >= 1 for k in ("A_names_used", "B_used", "C_messages")))
    check("a and b: no stop message", "brought nothing new" not in seen("a") + seen("b"))
    r = subprocess.run([H.VENV_PY, str(V2), "--arm", "pol_full"], capture_output=True, text=True); check("other arms refused", r.returncode != 0 and "nothing was run" in r.stderr)
    r = subprocess.run([H.VENV_PY, str(V2), "--arm", "m2_a", "--split", "test_challenge"], capture_output=True, text=True); check("held-out refused", r.returncode != 0 and "not authorised" in r.stderr)


import sys
KEEP = "--keep" in sys.argv
try: main()
finally: KEEP or shutil.rmtree(H.TMP, ignore_errors=True)
print(f"{H.N[0]} checks", "ALL OK" if not H.FAILS else f"{len(H.FAILS)} FAILED")
