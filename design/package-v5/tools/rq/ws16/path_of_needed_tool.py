"""C: the path of a needed tool that is not in the start list (held-out part 1; needed = used in every successful run)"""
import json,collections
N=json.load(open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws15/live/need.json")); import re
G=collections.defaultdict(collections.Counter); E=collections.defaultdict(list)
for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["src"]!="held1" or r["t"] not in N or r["dec"] is None: continue
    shown=set(); ran=set(); ns=0; end=False
    for s in r["steps"]:
        for _,n,a in s["calls"]:
            if n in("tools__call","tools__gather"):
                q=re.search(r'"name":\s*"([^"]+)"',a); ran.add(q[1] if q else "?")
            else: ran.add(n)
            ns+=n=="tools__search"; end|=n=="supervisor__complete_task"
        for q in s["res"]: shown.update(q.get("shown") or [])
    for x in set(N[r["t"]])-set(r["dec"]):
        st="used" if x in ran and x in shown else "used without search" if x in ran else "shown, not used" if x in shown else "searched, not shown" if ns else "never searched"
        k=(r["m"],r["arm"]); G[k][st]+=1; G[k]["  solved after: "+st]+=r["ok"]
        if st!="used": E[k,st].append((r["t"],x,"finished" if end else "not finished",len(r["steps"])))
for k in sorted(G): print(k); [print("     ",a,b) for a,b in sorted(G[k].items()) if not a.startswith("  ")]; print("       ",{a.strip():b for a,b in G[k].items() if a.startswith("  ")})
for k in E:
    if k[0][1]=="v3" : print(k,E[k][:9])
