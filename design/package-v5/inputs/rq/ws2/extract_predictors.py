"""Collect every stored predictor answer (first model call of each `ps` and `h` run task in the stored run folders; dev tasks only) and parse it
with AppWorld's rule.  Output: ws2/predictor-rows.json (one row per stored call).  Offline; reads lm_calls.jsonl of run folders."""
import sys; sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws2")
from ws2_lib import *
SKIP = ("mock", "rev", "tm-", "review", "lim", "gate", "hc-")
out = []
for R, base in (("runs", RUNS_OR), ("runs-scads", RUNS_SCADS)):
    for d in sorted(os.listdir(base)):
        if d.startswith(SKIP): continue
        p = f"{base}/{d}/experiments/outputs/{d}/tasks"
        if not os.path.isdir(p): continue
        try: m = json.load(open(f"{base}/{d}/run-meta.json"))
        except Exception: continue
        if m.get("arm") not in ("ps", "h"): continue
        for t in sorted(os.listdir(p)):
            f = f"{p}/{t}/logs/lm_calls.jsonl"
            if not os.path.exists(f) or t not in DEV: continue
            l = open(f).readline()
            if not l: continue
            j = json.loads(l); ms = j["input"]["messages"]
            if "determine which available APIs" not in ms[0]["content"]: continue
            txt = j["output"]["choices"][0]["message"].get("content") or ""
            u = j["output"].get("usage") or {}; pt = u.get("prompt_tokens_details") or {}
            parsed = PE.parse_predictor_output(txt, CATLOG)
            raw = [x.strip().lower().replace(".", "__") for x in txt.strip().splitlines() if x.strip()]
            out.append({"run": d, "arm": m["arm"], "model": m["model"], "task": t, "text": txt, "asrun": parsed,
                        "prompt": u.get("prompt_tokens"), "cached": pt.get("cached_tokens"), "completion": u.get("completion_tokens"), "finish": j["output"]["choices"][0].get("finish_reason")})
json.dump(out, open(WS2 + "/predictor-rows.json", "w"))
print(len(out), "rows;", collections.Counter((r["model"].split("/")[-1], r["arm"]) for r in out))
