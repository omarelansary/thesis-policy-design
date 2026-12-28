#!/usr/bin/env python3
"""WS21: request records of the counted runs only (attempts cut off by a server refusal, the VPN break or the pause count for nothing: protocol, 'Interruptions'). Copies the lines, changes nothing in the runs. Writes inputs/pilot/local/runs-ws21-counted/<run folder>/trace/calls.jsonl and inputs/rq/ws21/counted.json (which folder holds the counted run of each task)."""
import glob, json, os, re
R = "/home/omar/Documents/thesis-policy-design/design/package-v5/"; L = R + "inputs/pilot/local/"; K = {}; cut = []
for d in sorted(glob.glob(L + "runs-ws21/sc*")):
    b = os.path.basename(d); m, a = re.match(r"sc(\w\w)-f1-(\w+)-p1", b).groups(); S = json.load(open(d + "/stats.json"))["tasks"]; ok = {t for t, x in S.items() if x.get("exception") != "Stop"}; cut += [[b, t] for t in S if t not in ok]
    for t in ok: assert f"{m} {a} {t}" not in K; K[f"{m} {a} {t}"] = b
    if ok:
        os.makedirs(f"{L}runs-ws21-counted/{b}/trace", exist_ok=True)
        with open(f"{L}runs-ws21-counted/{b}/trace/calls.jsonl", "w") as f: f.writelines(x for x in open(d + "/trace/calls.jsonl") if json.loads(x)["task"] in ok)
assert len(K) == 2484; json.dump({"counted": K, "cut off, not counted": cut}, open(R + "inputs/rq/ws21/counted.json", "w"), indent=0); print(len(K), "counted,", len(cut), "cut off")
