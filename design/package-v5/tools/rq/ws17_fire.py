"""Phase 3.5 (AUTH-099): the general rule on the stored runs. Rule: a changing tool that all three models named (live-unnamed.json) is stopped once if the reading tool that shows its items has not been used in this run. How often does it fire, in solved and failed runs, and on which tools? Offline."""
import json,sys,re,collections
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_effects as F
def pairs():
    V=collections.defaultdict(dict)
    for m,_,_,_,L in json.load(open(C.P+"rq/ws17/live-unnamed.json")):
        for c,r in L:
            if r!="NONE": V[c][m]=r
    return {c:set(v.values()) for c,v in V.items() if len(v)==3}
def fires(r,P):
    seen=set(); out=[]
    for i,s in enumerate(r["steps"]):
        for c,n,a in s["calls"]:
            n,a=F.un(n,a)
            if n=="tools__gather": seen|={x for x in re.findall(r"[a-z_]+__[a-z_]+",a)}
            if n in P and not P[n]&seen and n not in [o[1] for o in out]: out.append((i,n))
            seen.add(n)
    return out
if __name__=="__main__":
    P=pairs(); print(len(P),"tools with a pair from all three"); N=collections.Counter(); K=collections.defaultdict(collections.Counter); T=collections.Counter(); ex=[]
    for l in open(C.P+"rq/ws16/live/steps.jsonl"):
        r=json.loads(l)
        if r["arm"]!="v3" or not r["steps"] or r["dec"] is None: continue
        o=fires(r,P); w="solved" if r["ok"] else "failed"; T[r["m"],w]+=1; N[r["m"],w]+=bool(o)
        for i,n in o: K[n][w]+=1; ex.append([r["src"],r["m"],r["t"],i,n,bool(r["ok"])])
    for k in sorted(T): print("  ",*k,"runs",T[k],"runs with a stop",N[k])
    for n,c in sorted(K.items(),key=lambda q:-sum(q[1].values())): print("  ",n,dict(c))
    json.dump(ex,open(C.P+"rq/ws17/fire.json","w"))
