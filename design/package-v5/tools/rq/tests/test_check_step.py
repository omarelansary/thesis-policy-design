#!/usr/bin/env python3
"""Offline tests of the check step (arms pol_full, pol_mwchk; WS8 amendment 4). Mock runs in the real AppWorld environment with the scripted model; no request, no key.  python3 -I tools/rq/tests/test_check_step.py"""
import concurrent.futures as cf, importlib.util, json, pathlib, shutil
HERE = pathlib.Path(__file__).resolve().parent
sp = importlib.util.spec_from_file_location("thp", HERE / "test_harness_policy.py"); H = importlib.util.module_from_spec(sp); sp.loader.exec_module(H)
check, jl = H.check, H.jl


def main():
    train = [l.strip() for l in open(H.AW + "/data/datasets/train.txt") if l.strip()][:2]; tf = H.write_taskfile("t2.json", train); R = H.TMP / "runs"
    mem = H.TMP / "mem.json"; mem.write_text(json.dumps({train[0]: {"tools": ["venmo__show_transactions", "gmail__show_inbox_threads", "no_such__tool"], "source": "x_1"}}))      # task 1: memory hit; task 2: the switch did not fire
    M = ("--mem-file", str(mem)); low = json.dumps({"batch": 1, "empty_chars": 10 ** 6})
    jobs = {"full": lambda: H.mock("k-full", "pol_full", R, tf=tf, profile="expose", extra=M), "low": lambda: H.mock("k-low", "pol_mwchk", R, tf=tf, profile="expose", extra=(*M, "--check-params", low)),
            "off": lambda: H.mock("k-off", "pol_full", R, tf=tf, profile="expose", extra=(*M, "--check-params", '{"recheck_until": 0}')), "mtool": lambda: H.mock("k-mtool", "pol_mtool", R, tf=tf, profile="expose", extra=M),
            "nocon": lambda: H.mock("k-nocon", "pol_nocon", R, tf=tf, profile="expose"), "bad": lambda: H.mock("k-bad", "pol_mtool", R, tf=tf, profile="expose", extra=(*M, "--check-params", "{}{"))}
    with cf.ThreadPoolExecutor(3) as ex: res = {k: f.result() for k, f in {k: ex.submit(f) for k, f in jobs.items()}.items()}
    for k in jobs: check(f"{k}: exit code", (res[k][0].returncode == 0) == (k != "bad"), (res[k][0].stdout + res[k][0].stderr)[-500:])
    C = lambda k, t: [r for r in jl(res[k][1] / "trace/calls.jsonl") if r["task"] == t]; P = lambda k, t, kind: [r for r in jl(res[k][1] / "trace/policy.jsonl") if r["kind"] == kind and r["task"] == t]; Q = lambda k, t: [r for r in jl(res[k][1] / "trace/requests.jsonl") if r["task"] == t]
    a, b = train; n = [r["n_tools"] for r in C("full", a)]
    check("hit: starts with the 2 valid remembered tools, no prediction first", n[0] == 19 and P("full", a, "exposure")[0]["why"] == "memory hit", str(n))
    check("hit: the first early search asks the predictor once", n.count(0) == 1 and n[1] == 0 and set(n) == {0, 19}, str(n))
    k = [r for r in P("full", a, "check")]; check("hit: the added tools are recorded", len(k) == 1 and k[0]["alarm"] == "early search" and len(k[0]["added"]) == 3, str(k))
    check("hit: the added tools reach the model with the search result", "were predicted for it" in json.dumps(json.load(open(res["full"][1] / "stats.json"))) or any("were predicted for it" in open(f, errors="replace").read() for f in (res["full"][1]).rglob("environment_io.md")))
    check("hit: tools array never changes", len({r["tools_sha"] for r in C("full", a) if r["n_tools"]}) == 1)
    check("miss: identical request bodies to the base policy", [r["body_sha"] for r in Q("full", b)] == [r["body_sha"] for r in Q("nocon", b)] and len(Q("full", b)) > 4)
    check("miss: predictor at the start only", [r["n_tools"] for r in C("full", b)].count(0) == 1 and C("full", b)[0]["n_tools"] == 0 and not P("full", b, "check"))
    check("recheck_until 0: identical request bodies to pol_mtool", [r["body_sha"] for r in Q("off", a)] == [r["body_sha"] for r in Q("mtool", a)] and len(Q("off", a)) > 4)
    w = [r for r in P("low", a, "check") if r["alarm"] == "wasted"]; q = Q("low", a)
    check("wasted batch: message sent, at most 3 times, output cap lowered after it", 1 <= len(w) <= 3 and any((r["last_head"] or "").startswith("Most of the calls") for r in q) and q[0]["max_tokens"] == 16384 and q[-1]["max_tokens"] == 4096, str([(r["max_tokens"], r["last_role"]) for r in q]))
    st = json.load(open(res["full"][1] / "stats.json"))["tasks"]; check("stats: recheck recorded", st[a]["policy"]["info"].get("rechecked") is True and not st[b]["policy"]["info"].get("rechecked"))


try: main()
finally: shutil.rmtree(H.TMP, ignore_errors=True)
print(f"{H.N[0]} checks", "ALL OK" if not H.FAILS else f"{len(H.FAILS)} FAILED")
