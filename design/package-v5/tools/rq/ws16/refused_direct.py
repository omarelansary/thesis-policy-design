"""L: cost of the refusal of direct calls: steps whose every call was a direct call of an unlisted tool (answered by an error only), as share of steps; and what followed"""
import json,collections,re
C=collections.defaultdict(collections.Counter)
for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    dec=set(r["dec"]); c=C[r["m"],r["arm"]]; S=r["steps"]; c["steps"]+=len(S); seen=set(); shown=set()
    for i,s in enumerate(S):
        n=[x[1] for x in s["calls"]]; d=[x for x in n if x not in dec and not x.startswith("tools__")]
        if d and len(d)==len(n): c["wasted steps"]+=1
        for x in d:
            c["direct attempts"]+=1; c["  tool had been shown by search"]+=x in shown; later=" ".join(a[2] for z in S[i+1:i+4] for a in z["calls"] if a[1]=="tools__call"); c["  repeated through tools__call within 3 steps"]+=x in later
        for q in s["res"]: shown.update(q.get("shown") or [])
for k in sorted(C): c=C[k]; print(k,dict(c),f"wasted share {c['wasted steps']/c['steps']:.1%}")
