"""M: names directory. R3: once the agent says a function is missing, show the names of the unlisted tools of the apps it has logged in to. R4: show, at the start, the names of unlisted tools of every app that has a non-login tool in the list. Coverage of tools never shown; size in characters/4."""
import json,collections,re
B="/home/omar/Documents/thesis-policy-design/design/package-v5/"
D=[k for k in json.load(open(B+"inputs/rq/ws16/live/defs.json")) if "__" in k and not k.startswith("tools__")]; N=json.load(open(B+"inputs/rq/ws15/live/need.json"))
exec(re.search(r"GAP=.*",open("/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq/ws16/says_missing.py").read())[0])
A=collections.Counter(d.split("__")[0] for d in D); print("tools per app",dict(A)); print("all names, characters/4:",sum(len(d)+1 for d in D)//4)
C=collections.defaultdict(collections.Counter); sz=collections.defaultdict(list); miss=collections.Counter()
for l in open(B+"inputs/rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["src"]!="held1" or r["arm"] not in("v0","v3") or r["dec"] is None or r["t"] not in N: continue
    c=C[r["m"],r["arm"]]; dec=set(r["dec"]); shown=set(); logged=set(); hint=set(); n3=0
    a4={d.split("__")[0] for d in dec if not d.endswith("__login") and not d.startswith(("supervisor","tools__"))}; sz[r["m"],r["arm"],"R4"].append(sum(len(d)+1 for d in D if d not in dec and d.split("__")[0] in a4)/4)
    for s in r["steps"]:
        w=s["why"]+" "+s["text"]
        if [z for z in GAP.findall(w) if "No function calls available" not in z]:
            new=logged-hint; hint|=logged; n3+=sum(len(d)+1 for d in D if d not in dec and d.split("__")[0] in new)/4
        for _,n,_a in s["calls"]:
            if n.endswith("__login"): logged.add(n.split("__")[0])
            elif "__" in n and not n.startswith(("supervisor","tools__")): logged.add(n.split("__")[0])
        for q in s["res"]: shown.update(q.get("shown") or [])
    sz[r["m"],r["arm"],"R3"].append(n3); lost=set(N[r["t"]])-dec-shown
    if lost:
        c["runs with a tool never shown"]+=1; L={x.split("__")[0] for x in lost}
        c["R3 all names shown"]+=L<=hint; c["R3 some"]+=bool(L&hint); c["R4 all names shown"]+=L<=a4; c["R3 or R4"]+=L<=(a4|hint)
        if (r["m"],r["arm"])==("gp","v3"): miss.update(lost)
for k in sorted(C): print(k,dict(C[k]),{z:round(sum(sz[*k,z])/len(sz[*k,z])) for z in("R3","R4")},"tokens per run (about)")
print(miss.most_common(16))
