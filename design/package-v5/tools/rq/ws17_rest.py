"""Phase 3.5: every failed run of version 3 put into families (a run can be in several), then the ones no family explains. Also: made-up ids, was the listing tool in view and what did the agent write. Offline."""
import json,collections,sys,re
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_within as W
X=json.load(open(C.P+"rq/ws17/live-census.json")); T=collections.Counter(); H=collections.Counter(); rest=[]; only=collections.Counter()
for x in X:
    r=C.S[x["src"],x["m"],x["t"]]; f=[]
    w=collections.Counter(n for _,n,a,_,b in C.calls(r) if "__" in n and not re.search(r"__(show|search|login)|supervisor|tools__",n)); one=max([len(s["calls"]) for s in r["steps"]] or [0])<=1
    if x["miss_not_shown"]: f.append("1 needed tool never shown")
    if x["miss_shown"]: f.append("2 needed tool in view, not used")
    if x["loop"]>=4: f.append("3 loop")
    if W.cart(r): f.append("4 ordered without looking at the cart")
    if W.down(r): f.append("5 downloaded a file")
    if x["steps"]>=48 and one and x["loop"]<4: f.append("6 step limit, one call per step")
    if x["steps"]>=48 and not one and x["loop"]<4: f.append("6b step limit, other")
    if x["nsolved"]==0: f.append("7 solved by no run at all")
    x["fam"]=f
    for z in f: T[z,x["m"]]+=1; H[z,x["half"]]+=1
    if not f: rest.append(x); only[x["m"],x["half"]]+=1
for z in sorted({a for a,_ in T}): print(z,{m:T[z,m] for m in("ds","gl","gp")},{h[:5]:H[z,h] for h in("discovery","check")})
print("no family",dict(only)); json.dump(X,open(C.P+"rq/ws17/live-census.json","w"),indent=1)
print("REST"); [print(x["m"],x["t"],x["half"][:1],"|",x["task"][:110].replace("\n"," "),"|",x["fails"][0].split("=> ")[-1][:100]) for x in rest]
# made-up ids
print("MADE-UP IDS"); seen=collections.Counter(); ex=[]
for (s,m,t),r in C.S.items():
    if m!="gp": continue
    ran=set(); known=set(r["dec"]); done=False
    for i,st in enumerate(r["steps"]):
        res={q["id"]:q["t"] for q in st["res"]}
        for c,n,a in st["calls"]:
            if n=="tools__call":
                z=re.search(r'"name":\s*"([^"]+)"',a); n=z[1] if z else "?"
            if not res.get(c,"").startswith("Execution failed"): ran.add(n); continue
            if re.search("does not (exist|belong)",res.get(c,"")) and not done:
                done=True; w=[y for y in re.findall(r'"(\w+)_id"',a)]; sup=[d for y in w for d in known|ran if re.search(rf"__(show|search)_(\w+_)?{y}(s|es)?$",d)]; k="listing tool run before" if set(sup)&ran else "listing tool in view, not run" if sup else "listing tool not in view"; seen[k,r["ok"]]+=1; ex.append((t,n,k,(st["why"] or st["text"])[-300:].replace("\n"," ")))
        for q in st["res"]: known.update(q.get("shown") or [])
print("first refused id per run:",dict(seen)); [print("  ",e) for e in ex[:14]]
