"""Phase 3.5: held-out part 1 billed again without the server's cache luck. The December runs and today's runs met a server whose cache behaved differently (ws17_lost.py).
  measured   as billed
  even cache from the third request on, text that was in the request before counts as cached (0.08) for every version; the first two requests stay as measured, because the versions with a prediction change their text there by design
  nothing carried over   in addition the first request of a task is all new for every version: no help from earlier runs or other tasks (WD-232)
Intervals: 2,000 resamples of whole kinds, seed 1."""
import json,random,collections
import ws10_analyze as Z, ws15_analyze as W
T=json.load(open(W.W/"stored.json")); N,_=Z.load(W.RUNS,W.W/"rescore.json"); P=json.load(open(W.W/"plans/heldout-part1.json"))["tasks"]; G={}
def raw(d,t):
    if d not in G:
        g=collections.defaultdict(list)
        for r in map(json.loads,open(d+"/trace/calls.jsonl")):
            if r["status"]=="ok": g[r["task"]].append((r["prompt"],r["cached"] or 0,r["completion"],r.get("n_tools") or 0))
        G[d]=g
    return G[d][t]
def bills(q):
    a=b=z=0
    for i,(p,c,o,n) in enumerate(q):
        a+=p-c+.08*c+4*o; e=max(c,min(p,q[i-1][0])) if i>=2 else c; b+=p-e+.08*e+4*o; e=0 if i==0 or n==0 or q[i-1][3]==0 else e; z+=p-e+.08*e+4*o
    return a,b,z
def ratio(X,num,den,j,keys): return sum(X[t][num][j] for t in keys)/sum(X[t][den][j] for t in keys)-1
def ci(X,num,den,j):
    K=collections.defaultdict(list); [K[t.split("_")[0]].append(t) for t in X]; ks=sorted(K); R=random.Random(1); z=sorted(ratio(X,num,den,j,[t for k in R.choices(ks,k=len(ks)) for t in K[k]]) for _ in range(2000)); return ratio(X,num,den,j,list(X)),z[50],z[1949]
if __name__=="__main__":
    out={}
    for m in("ds","gl","gp"):
        X={}
        for t in P:
            a={**T.get(f"{m}/{t}",{})}
            if "m3_rabk" in N.get((m,t),{}) and N[m,t]["m3_rabk"]["ok"] is not None: a["v3"]=N[m,t]["m3_rabk"]
            if {"a1","v0","v3"}<=set(a): X[t]={v:bills(raw(str((W.RUNS if v=="v3" else W.OLD)/a[v]["tag"]),t)) for v in("a1","v0","v3")}
        print("==",m,"tasks",len(X))
        for den in("a1","v0"):
            for g,S in(("all",X),("first",{t:x for t,x in X.items() if t.endswith("_1")}),("later",{t:x for t,x in X.items() if not t.endswith("_1")})):
                r=[ci(S,"v3",den,j) for j in(0,1,2)]; out[f"{m} v3/{den} {g}"]=r; print(f"  v3 against {den} {g:5}","measured {:+.0%} [{:+.0%}, {:+.0%}]".format(*r[0]),"| even cache {:+.0%} [{:+.0%}, {:+.0%}]".format(*r[1]),"| and nothing carried over {:+.0%} [{:+.0%}, {:+.0%}]".format(*r[2]))
    json.dump(out,open(W.Z.PK/"inputs/rq/ws17/faircache.json","w"),indent=1)
