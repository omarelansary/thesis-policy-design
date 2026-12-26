"""1 hint effect on runs that had not searched before, against the same model's rate of a first search in any 3-step window  2 remembered list joined with v0's predicted list for the same task  3 the chain: first task did not search -> wrong -> next list lacks the tool"""
import json,collections
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; N=json.load(open(B+"ws15/live/need.json")); MEM={m:json.load(open(B+f"ws15/plans/mem-{n}-part1.json")) for m,n in(("ds","dsflash"),("gl","glmflash"),("gp","gptoss"))}; ST=json.load(open(B+"ws15/stored.json"))
R=[r for r in map(json.loads,open(B+"ws16/live/steps.jsonl")) if r["dec"] is not None]; X={(r["m"],r["t"],r["arm"]):r for r in R if r["src"]=="held1"}
se=lambda s:any(c[1]=="tools__search" for c in s["calls"])
for m in("ds","gl","gp"):
    h=y=w=v=0
    for r in R:
        if r["m"]!=m or r["arm"] not in("v2","v3"): continue
        S=r["steps"]; first=next((i for i,s in enumerate(S) if se(s)),None); told=False
        for i,s in enumerate(S):
            if first is not None and i>=first: break
            if "tools__search finds more" in s.get("user",""):
                if not told: h+=1; y+=any(se(z) for z in S[i+1:i+4]); told=True
            elif i and not told: w+=1; v+=any(se(z) for z in S[i+1:i+4])
    print(m,"first hint to a run that had not searched:",h,"-> searched within 3 steps",y,"| without a hint, same position:",f"{v}/{w} = {v/max(w,1):.1%}")
for m in("ds","gl","gp"):
    C=collections.defaultdict(collections.Counter)
    for t,e in MEM[m].items():
        a,b=X.get((m,t,"v3")),X.get((m,t,"v0"))
        if not a or not b or t not in N: continue
        s=ST.get(f"{m}/{e['source']}",{}).get("v0"); src=X.get((m,e["source"],"v0")); k="right session" if s and s["ok"] else "wrong session"; c=C[k]; n=set(N[t]); da,db=set(a["dec"]),set(b["dec"]); c["tasks"]+=1; c["memory list lacks"]+=bool(n-da); c["prediction lacks"]+=bool(n-db); c["joined lacks"]+=bool(n-da-db); c["tools missing: memory"]+=len(n-da); c["tools missing: joined"]+=len(n-da-db); c["extra tools joined"]+=len(db-da)
        if src: c["source searched"]+=any(se(z) for z in src["steps"])
    for k in C: print(m,k,dict(C[k]))
