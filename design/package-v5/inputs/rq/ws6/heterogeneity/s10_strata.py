"""Three-term decomposition strata: both arms completed; a1 capped (rescue); a1 completed but pol capped/stopped (overrun). Also checks that the
predictor call is inside the policy arm's bill. Writes strata.json. Exploratory."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
out = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon"):
    P = pr(cn); R = {}
    for nm, f in (("both_completed", lambda t, a, b: a["klass"] == "completed" and b["klass"] == "completed"),
                  ("B_capped(any A)", lambda t, a, b: b["klass"] == "capped"),
                  ("B_capped_A_completed", lambda t, a, b: b["klass"] == "capped" and a["klass"] == "completed"),
                  ("B_completed_A_not_completed(overrun)", lambda t, a, b: b["klass"] == "completed" and a["klass"] != "completed"),
                  ("B_completed(any A)", lambda t, a, b: b["klass"] == "completed")):
        S = scen_stats(P, f)
        if not S: continue
        r = boot_ci(S, ratio_stat); a = boot_ci(S, acc_stat); R[nm] = {"n": sum(v[3] for v in S.values()), "scen": len(S), "ratio": r[:3], "acc": a[:3]}
        print(cn, nm, R[nm]["n"], "R %.3f [%.3f,%.3f] acc %+.3f [%+.3f,%+.3f]" % (*r[:3], *a[:3]))
    out[cn] = R
json.dump(out, open(os.path.join(HERE, "strata.json"), "w"), indent=1)
# predictor call inside the bill? compare pol bill with and without pred_bill against the per-request calls
calls = {}
for l in open(os.path.join(os.path.dirname(HERE), "data", "calls.jsonl")):
    r = json.loads(l); calls.setdefault((r.get("model"), r.get("arm"), r.get("task")), []).append(r)
k = next(iter(calls)); print("calls keys", sorted(calls[k][0].keys()))
bad = 0; n = 0
for (m, arm, t), rs in calls.items():
    if arm != "pol": continue
    row = D.get((m, arm, t))
    if not row: continue
    ok = [x for x in rs if x.get("status") == "ok"]
    s = sum((x["prompt"] - x["cached"]) + 0.08 * x["cached"] + 4 * x["completion"] for x in ok)
    pred = sum((x["prompt"] - x["cached"]) + 0.08 * x["cached"] + 4 * x["completion"] for x in ok if x.get("n_tools") == 0)
    n += 1
    if abs(s - row["bill"]) > 1: bad += 1
print("pol tasks checked", n, "bill != sum of all ok requests (incl. predictor):", bad)
