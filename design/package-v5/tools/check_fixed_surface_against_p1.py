"""Validate FixedSurface against recorded behaviour: replay the model's own search queries from P1's no-memory runs through FixedSurface built
over AppWorld's definitions and compare what it shows with what P1's harness actually discovered, session by session. No model request.
Reads git-excluded local data; prints counts only. AppWorld-specific (a stored-data check, not part of the benchmark-agnostic layer).
Run: python3 -I design/package-v5/tools/check_fixed_surface_against_p1.py"""
import glob
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "fixed_surface"))
import fixed_surface as F  # noqa: E402

DATA = os.path.expanduser("~/r3-work/aw-root/data")
RUNS = "design/package-v5/inputs/p1/local/runs"
defs = []
for f in sorted(glob.glob(f"{DATA}/api_docs/function_calling/*.json")):
    defs += json.load(open(f))
core = [d["function"]["name"] for d in defs if d["function"]["name"].startswith("supervisor__") or d["function"]["name"].endswith("__login")]
ok = total = 0
for run in ("p1-main-glm-5.3-none-r1", "p1-main-glm-5.3-none-r2"):
    stats = json.load(open(f"{RUNS}/{run}/stats.json"))["tasks"]
    for t, st in stats.items():
        path = f"{RUNS}/{run}/experiments/outputs/{run}/tasks/{t}/logs/lm_calls.jsonl"
        if st.get("exception") or not os.path.exists(path):
            continue
        calls = [json.loads(l) for l in open(path)]
        start = {x["function"]["name"] for x in calls[0]["input"]["tools"]}
        final = {x["function"]["name"] for x in calls[-1]["input"]["tools"]}
        queries = []
        for m in calls[-1]["input"]["messages"]:
            if m.get("role") == "assistant":
                for c in m.get("tool_calls") or []:
                    if c["function"]["name"] == "tools__search":
                        queries.append(json.loads(c["function"]["arguments"]).get("query", ""))
        s = F.FixedSurface([{**d} for d in defs], core, lambda n, a: "", k=3)
        for q in queries:
            s.handle("search_tools", {"query": q})
        s.assert_unchanged()
        total += 1
        ok += (s.shown - start) == (final - start)
print(f"FixedSurface replays P1's recorded queries and shows exactly the set P1 discovered in {ok} of {total} sessions")
sys.exit(0 if ok == total and total > 0 else 1)
