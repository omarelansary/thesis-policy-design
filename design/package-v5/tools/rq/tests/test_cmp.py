#!/usr/bin/env python3
"""Offline tests of the comparison loader (tools/v5_policy_cmp.py). Mock runs, no request.  python3 -I tools/rq/tests/test_cmp.py"""
import concurrent.futures as cf, json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "test_v2.py").read_text().split("def main():")[0].replace('"--force-stub", "--loo-history", *extra]', '*(() if arm == "a1" else ("--force-stub", "--loo-history")), *extra]'); assert '() if arm == "a1"' in src; exec(compile(src, str(HERE / "test_v2.py"), "exec")); VC = H.TOOLS / "v5_policy_cmp.py"
def main():
    train = [l.strip() for l in open(H.AW + "/data/datasets/train.txt") if l.strip()][:1]; tf = H.write_taskfile("t4.json", train); R = H.TMP / "runs"; mem = H.TMP / "mem.json"; mem.write_text(json.dumps({train[0]: {"tools": ["venmo__show_transactions", "gmail__show_inbox_threads"], "source": "x_1"}})); X = ("--mem-file", str(mem))
    J = {"a1 frozen": (V1, "a1", ()), "a1": (VC, "a1", ()), "v0 frozen": (V1, "pol_nocon", ()), "v0": (VC, "pol_nocon", ()), "v2 frozen": (V2, "m2_rabc", X), "v2": (VC, "m2_rabc", X), "v3 k": (VC, "m3_rabk", X), "v3 vk": (VC, "m3_rvbk", X)}
    with cf.ThreadPoolExecutor(3) as ex: res = {k: f.result() for k, f in {k: ex.submit(run, h, "y-" + k.replace(" ", "-"), arm, tf, R, x) for k, (h, arm, x) in J.items()}.items()}
    for k in J: check(f"{k}: exit code", res[k][0].returncode == 0, (res[k][0].stdout + res[k][0].stderr)[-700:])
    Q = lambda k: [r["body_sha"] for r in jl(res[k][1] / "trace/requests.jsonl")]; st = lambda k: list(json.load(open(res[k][1] / "stats.json"))["tasks"].values())[0].get("modules")
    for k in ("a1", "v0", "v2"): check(f"{k}: request bodies identical to the frozen program", Q(k) == Q(k + " frozen") and len(Q(k)) > 4, f"{len(Q(k))} {len(Q(k + ' frozen'))}")
    for k in ("v3 k", "v3 vk"): p = jl(res[k][1] / "trace/policy.jsonl"); check(f"{k}: memory used, repairs act", any(r["kind"] == "exposure" and r.get("why") == "memory hit" for r in p) and st(k).get("K_refused", 0) >= 1 and st(k).get("A_names_used", 0) >= 1, str(st(k)))
try: main()
finally: shutil.rmtree(H.TMP, ignore_errors=True)
print(f"{H.N[0]} checks", "ALL OK" if not H.FAILS else f"{len(H.FAILS)} FAILED")
