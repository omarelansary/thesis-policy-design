"""held-out part 1: wrong but reported as done; in how many was a needed tool missing from the start list, and never shown"""
import json,collections
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; N=json.load(open(B+"ws15/live/need.json")); C=collections.defaultdict(collections.Counter)
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["src"]!="held1" or r["dec"] is None or r["ok"]: continue
    a=[x[2] for s in r["steps"] for x in s["calls"] if x[1]=="supervisor__complete_task"]
    if not a or '"fail"' in a[-1]: continue
    k=C[r["m"],r["arm"]]; k["silent"]+=1
    if r["t"] not in N: k["cannot be judged"]+=1; continue
    m=set(N[r["t"]])-set(r["dec"]); sh=set().union(*[set(q.get("shown") or []) for s in r["steps"] for q in s["res"]]) if r["steps"] else set()
    k["missing at start"]+=bool(m); k["never shown"]+=bool(m-sh)
for k in sorted(C): print(k,dict(C[k]))
