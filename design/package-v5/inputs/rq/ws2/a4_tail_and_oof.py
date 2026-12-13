"""WS2 step 4: (i) coverage of the needed tools in the cap-prone (runaway) scenarios by each variant; (ii) out-of-fold operating-point selection by scenario.
Offline.  Output: ws2/tail_oof.json.  Uses cost.json's cost model through the same per-task quantities (recomputed here for the selection)."""
import sys; sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws2")
from ws2_lib import *
OUT = {}
HALL = hist(TRAIN)
ROWS = json.load(open(WS2 + "/predictor-rows.json"))
mkey = lambda r: r["model"].split("/")[-1].lower() + "/" + r["arm"]
AGENT_PRED = {"dsflash": "deepseek-v4.1-flash/h", "gptoss": "gpt-oss-120b/h"}
for mt in ("dsflash", "gptoss"):
    prow = [r for r in ROWS if mkey(r) == AGENT_PRED[mt]]
    cap_tasks = sorted(CAPPRONE[mt]); tab = {}
    for t in cap_tasks:
        answers = [r["text"] for r in prow if r["task"] == t]; vs = variant_sets(t, answers, HALL); N = need(t); row = {"needed": len(N)}
        for v in ("model", "model_plus_p0.5", "hist_p0.4", "retrieve_k16", "core_m2"):
            row[v] = round(statistics.mean(len(N & P) / len(N) for P in vs[v]), 2)
        row["needed_tools"] = sorted(N); tab[t] = row
    by = collections.defaultdict(list)
    for t, row in tab.items(): by[scen(t)].append(row)
    OUT[mt] = {"cap_prone_tasks_recall": {s: {v: round(statistics.mean(r[v] for r in rows), 2) for v in ("model", "model_plus_p0.5", "hist_p0.4", "retrieve_k16", "core_m2")} | {"needed_tools": rows[0]["needed_tools"]} for s, rows in sorted(by.items())}}
json.dump(OUT, open(WS2 + "/tail_oof.json", "w"), indent=1)
print(json.dumps(OUT, indent=1)[:6000])
