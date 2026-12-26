"""WS18: what the parts of version 4 did in the runs (offline). ws18_look.py '<glob of run dirs under runs-ws18>' [show]"""
import collections, glob, json, re, sys
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/runs-ws18/"; J = lambda f: [json.loads(l) for l in open(f)]
for d in sorted(glob.glob(L + sys.argv[1])):
    try: st = json.load(open(d + "/stats.json"))["tasks"]
    except OSError: print(d.split("/")[-1], "no stats yet"); continue
    pol = J(d + "/trace/policy.jsonl"); calls = J(d + "/trace/calls.jsonl"); ev = J(d + "/events.jsonl")
    for t, r in st.items():
        p = [x for x in pol if x.get("task") == t]; c = [x for x in calls if x["task"] == t]; j = next((x for x in p if x.get("module") == "J"), {})
        print(d.split("/")[-1][:14], t, "steps", r.get("steps"), r.get("terminated"), "exc", r.get("exception"), "| predictor requests", sum(x["n_tools"] == 0 for x in c), "tools", sorted({x["n_tools"] for x in c} - {0}), "first prompt", next((x["prompt"] for x in c if x["n_tools"]), None), "| joined", j.get("remembered"), "+", j.get("predicted"), "=", j.get("joined"), "|", {k: v for k, v in (r.get("modules") or {}).items() if k[:2] in ("R_", "W_", "P_", "F_", "K_", "C_")})
        if "show" in sys.argv:
            for x in p:
                if x.get("module") in ("P", "W", "F"): print("      ", {k: v for k, v in x.items() if k not in ("ts", "task", "kind")})
    if "show" in sys.argv: print("   routes", dict(collections.Counter(x.get("route") for x in ev if x["type"] == "call")), "errors", sum(x.get("error") for x in ev if x["type"] == "result"))
