"""WS6: cost per solved task (sum of bill / successes), pol over comparator, with the 33 offline-graded task-passes; matched task-passes;
scenario-clustered percentile bootstrap B=2000 seed 20261213. python3 -I tools/rq/ws6_cps.py"""
import json, random, collections
resc = {(o["folder"], t): v["success"] for o in json.load(open("inputs/rq/ws6/data/rescore.json")) for t, v in o["graded"].items()}
R = collections.defaultdict(dict)
for l in open("inputs/rq/ws6/data/taskpasses.jsonl"):
    r = json.loads(l); r["success"] = resc.get((r["folder"], r["task"]), r["success"]); R[(r["model"], r["arm"])][r["task"]] = r
out = {}
for m, a, b in [("deepseek", "pol", "a1"), ("deepseek", "pol", "pol_nocon"), ("deepseek", "pol_nocon", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1")]:
    A, B = R[(m, a)], R[(m, b)]; ks = sorted(set(A) & set(B)); sc = collections.defaultdict(list)
    for k in ks: sc[k.split("_")[0]].append(k)
    cl = sorted(sc)
    def f(keys):
        sa = sum(A[k]["success"] for k in keys); sb = sum(B[k]["success"] for k in keys)
        return (sum(A[k]["bill"] for k in keys) / sa) / (sum(B[k]["bill"] for k in keys) / sb)
    rnd = random.Random(20261213); bs = sorted(f([k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]) for _ in range(2000))
    out[f"{m} {a}/{b}"] = {"cps_ratio": round(f(ks), 3), "boot95": [round(bs[50], 3), round(bs[1949], 3)], "succ_A": sum(A[k]["success"] for k in ks), "succ_B": sum(B[k]["success"] for k in ks), "n": len(ks)}
    print(f"{m} {a}/{b}", out[f"{m} {a}/{b}"])
json.dump(out, open("inputs/rq/ws6/data/cost-per-success-corrected.json", "w"), indent=1)
