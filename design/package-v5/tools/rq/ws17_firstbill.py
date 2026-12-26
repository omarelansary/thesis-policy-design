"""Phase 3.5, number 14: where does the first task of a kind spend its bill? New tokens split into: first request, text appended since the request before, text sent before but not served from the cache. Held-out part 1, tasks with all three versions."""
import json,glob,collections,os
import ws10_analyze as Z, ws15_analyze as W
T=json.load(open(W.W/"stored.json")); N,_=Z.load(W.RUNS,W.W/"rescore.json"); P=json.load(open(W.W/"plans/heldout-part1.json"))["tasks"]
def split(d,t,cache={}):
    if d not in cache:
        g=collections.defaultdict(list)
        for r in map(json.loads,open(d+"/trace/calls.jsonl")):
            if r["status"]=="ok": g[r["task"]].append((r["prompt"],r["cached"] or 0,r["completion"]))
        cache[d]=g
    q=cache[d][t]; o=collections.Counter(turns=len(q),out=sum(x[2] for x in q))
    for i,(p,c,_) in enumerate(q):
        if i==0: o["first"]+=p-c; o["first prompt"]+=p
        else: a=max(0,p-q[i-1][0]); a=min(a,p-c); o["appended"]+=a; o["lost"]+=p-c-a
        o["cached"]+=c
    o["bill"]=o["first"]+o["appended"]+o["lost"]+.08*o["cached"]+4*o["out"]; return o
if __name__=="__main__":
    for m in("ds","gl","gp"):
        F={t:{**T.get(f"{m}/{t}",{}),"v3":N[m,t]["m3_rabk"]} for t in P if "m3_rabk" in N.get((m,t),{})}; F={t:a for t,a in F.items() if {"a1","v0"}<=set(a)}
        for g,S in(("first",[t for t in F if t.endswith("_1")]),("later",[t for t in F if not t.endswith("_1")])):
            R={}
            for v,b in(("a1",W.OLD),("v3",W.RUNS)):
                X=[split(str(b/F[t][v]["tag"]),t) for t in S]; R[v]={k:sum(x[k] for x in X)/len(S) for k in("bill","first prompt","first","appended","lost","cached","out","turns")}; print(m,g,len(S),v,{k:round(z) for k,z in R[v].items()})
            d={k:round(w*(R["v3"][k]-R["a1"][k])/R["a1"]["bill"]*100,1) for k,w in(("first",1),("appended",1),("lost",1),("cached",.08),("out",4))}; print("      change of the bill in % of the default bill:",d,"sum",round(sum(d.values()),1))
