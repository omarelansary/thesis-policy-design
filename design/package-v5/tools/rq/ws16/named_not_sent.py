"""B: the agent names, in reasoning or text of a step, a real tool that is not in its list and that it has not yet run. What does it send in that step?"""
import json,collections,re
R=[json.loads(l) for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl")]
ALL=set()
for r in R:
    ALL.update(r["dec"] or [])
    for s in r["steps"]:
        for q in s["res"]: ALL.update(q.get("shown") or [])
print("known tools",len(ALL))
C=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list)
INT=re.compile(r"(?:\b(?:I'll|I will|let me|now|need to|I should|I can|then|call|use|using)\b[^.\n]{0,120})",re.I)
for r in R:
    if r["dec"] is None: continue
    dec=set(r["dec"]); shown=set(); ran=set(); k=(r["m"],r["arm"])
    for i,s in enumerate(r["steps"]):
        w=s["why"]+" \n "+s["text"]; named={n for n in re.findall(r"\b([a-z_]+__[a-z_]+)\b",w) if n in ALL and n not in dec and n not in ran}
        sent=set(); 
        for _,n,a in s["calls"]:
            if n in("tools__call","tools__gather"):
                q=re.search(r'"name":\s*"([^"]+)"',a); sent.add(q[1] if q else "?")
            else: sent.add(n)
        if named&shown:
            c=C[k]; c["steps"]+=1
            if named&sent: c["sent it"]+=1
            elif "tools__search" in sent: c["searched"]+=1
            elif not s["calls"]: c["no call"]+=1
            else: c["sent other"]+=1; ex[k].append((r["t"],i+1,sorted(named&shown)[:3],sorted(sent)[:3]))
        ran|=sent
        for q in s["res"]: shown.update(q.get("shown") or [])
for k in sorted(C): print(k,dict(C[k]), "tasks with 'sent other'",len({e[0] for e in ex[k]}))
for k in (("gl","v3"),("gl","a1"),("ds","v3"),("gp","v3")): print(k,ex[k][:4])
