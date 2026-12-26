"""H: GLM stuck runs (4+ identical steps in a row): was a real tool outside the list named in the reasoning/text around the loop? Compare with GLM runs that did not get stuck."""
import json,collections,re
R=[json.loads(l) for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl")]
ALL=set()
for r in R:
    ALL.update(r["dec"] or [])
    for s in r["steps"]:
        for q in s["res"]: ALL.update(q.get("shown") or [])
C=collections.defaultdict(collections.Counter); ex=[]
for r in R:
    if r["m"]!="gl" or r["dec"] is None: continue
    S=r["steps"]; K=[tuple((n,a) for _,n,a in s["calls"]) for s in S]; best=(1,0); i=0
    while i<len(K):
        j=i
        while j+1<len(K) and K[j+1]==K[i] and K[i]: j+=1
        best=max(best,(j-i+1,i)); i=j+1
    n,i=best; st=n>=4; k=(r["arm"],"stuck" if st else "not stuck"); C[k]["n"]+=1; C[k]["solved"]+=r["ok"]; C[k]["used tools__call"]+=any(c[1]=="tools__call" for s in S for c in s["calls"])
    if st:
        w=" ".join(s["why"]+" "+s["text"] for s in S[max(0,i-1):i+n]); nd={x for x in re.findall(r"\b([a-z_]+__[a-z_]+)\b",w) if x in ALL and x not in r["dec"]}
        sent={c[1] for c in S[i]["calls"]}; C[k]["names a tool outside the list"]+=bool(nd); C[k]["loop is only logins/profile/clock"]+=all(re.search("login|supervisor|date_and_time",x) for x in sent)
        C[k]["other loop"]+=not nd
        if not nd and r["arm"]!="a1": ex.append((r["src"],r["arm"],r["t"],n,sorted(sent)[:3],w[:260]))
for k in sorted(C): print(k,dict(C[k]))
for e in ex: print(e)
import collections as c
t=c.Counter()
for r in R:
    if r["m"]=="gl" and r["arm"]=="a1" and r["dec"]:
        w=" ".join(s["text"] for s in r["steps"]); 
        if not any(x[1]=="tools__call" for s in r["steps"] for x in s["calls"]): t["never tools__call"]+=1; t["  of which solved"]+=r["ok"]
        else: t["tools__call used"]+=1; t["  solved with call"]+=r["ok"]
print(t)
