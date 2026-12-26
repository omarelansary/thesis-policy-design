#!/usr/bin/env python3
"""Offline tests of version 4's loader (tools/v5_policy_v4.py). Mock runs in the real AppWorld environment with a scripted model; no request, no key.  python3 -I tools/rq/tests/test_v4.py"""
import concurrent.futures as cf, json, pathlib, shutil, sys
HERE = pathlib.Path(__file__).resolve().parent
src = (HERE / "test_v2.py").read_text().split("def main():")[0]; exec(compile(src, str(HERE / "test_v2.py"), "exec")); V4, VC = H.TOOLS / "v5_policy_v4.py", H.TOOLS / "v5_policy_cmp.py"
def main():
    train = [l.strip() for l in open(H.AW + "/data/datasets/train.txt") if l.strip()][:2]; tf = H.write_taskfile("t5.json", train); R = H.TMP / "runs"; mem = H.TMP / "mem.json"; mem.write_text(json.dumps({train[0]: {"tools": ["amazon__show_orders", "gmail__show_inbox_threads"], "source": "x_1"}})); X = ("--mem-file", str(mem))
    J = {"v4": (V4, "m4_rabk")} if "--only4" in sys.argv else {"v3 before": (VC, "m3_rabk"), "v3 here": (V4, "m3_rabk"), "v4": (V4, "m4_rabk")}
    with cf.ThreadPoolExecutor(3) as ex: res = {k: f.result() for k, f in {k: ex.submit(run, h, "z-" + k.replace(" ", "-"), arm, tf, R, X) for k, (h, arm) in J.items()}.items()}
    for k in J: check(f"{k}: exit code", res[k][0].returncode == 0, (res[k][0].stdout + res[k][0].stderr)[-1500:])
    if res["v4"][0].returncode: return
    Q = lambda k: [r["body_sha"] for r in jl(res[k][1] / "trace/requests.jsonl")]; st = json.load(open(res["v4"][1] / "stats.json"))["tasks"]; ex = {t: r["exception"] for t, r in st.items()}
    "--only4" in sys.argv or check("version 3 through the new loader: request bodies identical", Q("v3 before") == Q("v3 here") and len(Q("v3 here")) > 8, f"{len(Q('v3 before'))} {len(Q('v3 here'))}"); check("v4: both tasks finished without an exception", len(st) == 2 and not any(ex.values()), str(ex))
    ms = {}
    for f in res["v4"][1].rglob("lm_calls.jsonl"):
        for l in open(f):
            d = json.loads(l)["input"]
            if d.get("tools"): ms[str(f)] = d
    for f, d in ms.items():
        r = [q["content"] for q in d["messages"] if q.get("role") == "tool"][-11:]; KEEP and print("CALLS", [c["function"] for q in d["messages"][-24:] for c in q.get("tool_calls") or []][2:3]); one = train[0] in f; n = 1 if one else 2; desc = next(t["function"]["description"] for t in d["tools"] if t["function"]["name"] == "tools__search"); all_ = "\n".join(map(str, r))
        KEEP and print("\n".join("> "+str(x)[-420:] for x in r), "\n", desc[:900])
        check(f"{n}: other tools listed by name", "Every tool listed below exists" in desc and "Other apps, search them" in desc and (not one or "amazon__place_order(address_id, payment_card_id)" in desc), desc[:300])
        check(f"{n}: words give short lines, the name gives the definition", "10 best matches" in all_ and "amazon__place_order(address_id, payment_card_id): Place an order" in all_ and '"name": "amazon__place_order"' in all_)
        check(f"{n}: first order stopped with the cart shown, second one runs", all_.count("Not run yet.") == 1 and "amazon__show_cart shows now: " in all_ and "Execution failed" in all_, all_[:200]); check(f"{n}: no login code visible", "eyJhbGci" not in all_)
        check(f"{n}: wrong id names the listing tool", "Tools of amazon that list it: " in all_, all_[-900:]); check(f"{n}: unlisted tool called by name runs; its repeat is refused and says how others are run", "is not a direct tool" not in all_ and "you made exactly this call" in all_ and all_.count("If you meant another tool") == 3, str(all_.count("If you meant another tool")))
        check(f"{n}: gather names the key it does not know", "ignored: page_limit" in all_)
    p = jl(res["v4"][1] / "trace/policy.jsonl"); j = [r for r in p if r.get("module") == "J"]; check("remembered list joined with a prediction, once, for the task with a memory only", len(j) == 1 and j[0]["remembered"] == 2 and j[0]["joined"] >= 2 and j[0]["task"] == train[0], str(j))
    C = jl(res["v4"][1] / "trace/calls.jsonl"); check("one prediction per task, tool list constant within a task", all([r["n_tools"] for r in C if r["task"] == t].count(0) == 1 and len({r["tools_sha"] for r in C if r["task"] == t and r["n_tools"]}) == 1 for t in train)); print({t[:3]: r["modules"] for t, r in st.items()})
KEEP = "--show" in sys.argv
try: main()
finally: shutil.rmtree(H.TMP, ignore_errors=True)
print(f"{H.N[0]} checks", "ALL OK" if not H.FAILS else f"{len(H.FAILS)} FAILED")
