"""Phase 3.5, number 14: the bill on runs of the SAME days (practice runs of version 3, all arms together), first and later tasks, measured and with an even cache (ws17_faircache.py). No difference of server between the arms."""
import json,sys
import ws15_analyze as W, ws10_analyze as Z, ws17_faircache as F
R14=W.RUNS.parent/"runs-ws14"; N,_=Z.load(R14,W.Z.PK/"inputs/rq/ws14/rescore.json"); out={}
for m,v0 in(("ds","pol_nocon"),("gl",None),("gp",None)):
    A={a for (mm,t),x in N.items() if mm==m for a in x}; v0=next(a for a in("pol_nocon","pol") if a in A); X={}
    for (mm,t),x in N.items():
        if mm==m and {"a1",v0,"m3_rabk"}<=set(x) and all(x[a]["ok"] is not None for a in("a1",v0,"m3_rabk")): X[t]={n:F.bills(F.raw(str(R14/x[a]["tag"]),t)) for n,a in(("a1","a1"),("v0",v0),("v3","m3_rabk"))}
    print("==",m,"tasks",len(X),"arms",sorted(A))
    for den in("a1","v0"):
        for g,S in(("all",X),("first",{t:x for t,x in X.items() if t.endswith("_1")}),("later",{t:x for t,x in X.items() if not t.endswith("_1")})):
            r=[F.ci(S,"v3",den,j) for j in(0,1)]; out[f"{m} v3/{den} {g}"]=r; print(f"  v3 against {den} {g:5} n {len(S):3}","measured {:+.0%} [{:+.0%}, {:+.0%}]".format(*r[0]),"| even cache {:+.0%} [{:+.0%}, {:+.0%}]".format(*r[1]))
json.dump(out,open(W.Z.PK/"inputs/rq/ws17/sameday.json","w"),indent=1)
