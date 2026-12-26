"""A: how are tools outside the list reached? direct attempts, tools__call; by model and arm"""
import json,collections,re
C=collections.defaultdict(collections.Counter); ex={}
for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    k=(r["m"],r["arm"]); c=C[k]; c["runs"]+=1; dec=set(r["dec"]); d=v=s=0
    for st in r["steps"]:
        res={q["id"]:q["t"] for q in st["res"]}
        for i,n,a in st["calls"]:
            if n=="tools__call": v+=1
            elif n=="tools__search": s+=1
            elif n not in dec and n!="tools__gather":
                d+=1; ex.setdefault(k,[]).append((r["t"],n,res.get(i,"")[:110]))
    c["direct undeclared"]+=d; c["runs with direct"]+=d>0; c["via call"]+=v; c["runs with call"]+=v>0; c["searches"]+=s; c["runs with search"]+=s>0
for k in sorted(C): print(k,dict(C[k]))
for k in sorted(ex): print(k,ex[k][:2])
