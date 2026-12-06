# Scenario bootstrap of persistent variance Vp, run variance Vw, and implied tasks n (m, k) for each DeepSeek-route cell and pooled
import sys,random,math,collections
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
exec(open('/tmp/claude-1000/s/323883559803/scratchpad/power/q1c_components2.py').read().split('print("cell |')[0])
random.seed(20261206)
ZZ=(1.959964+0.841621)**2
def n_of(Vp,Vw,k,m,deff=1.0): return ZZ*(deff*Vp+Vw/k)/m**2+1.96**2/2
def boot(lab,B=2000):
    stA,mo,X=[(a,b,c) for l,a,b,c in pairs if l==lab][0]
    ts,D,_=getcell(lab,stA,mo,X)
    by=collections.defaultdict(list)
    for i,t in enumerate(ts): by[scen(t)].append(i)
    keys=list(by); out=[]
    for _ in range(B):
        idx=[i for g in random.choices(keys,k=len(keys)) for i in by[g]]
        D1=[D[0][i] for i in idx]; D2=[D[1][i] for i in idx]
        Vp=max(0.0,cov(D1,D2)); Vrun=(var(D1)+var(D2))/2
        out.append((Vp,max(Vrun-Vp,0.0)))
    return out
def q(xs,p): xs=sorted(xs); return xs[int(p*(len(xs)-1))]
for lab in ('DS H(A0) vs stored A1','DS ps','DS ca','MM h','GLMor h','D4 ps'):
    bs=boot(lab)
    Vp=[b[0] for b in bs]; Vw=[b[1] for b in bs]
    print(f"\n{lab}: Vp 10/50/90% = {q(Vp,.1):.3f}/{q(Vp,.5):.3f}/{q(Vp,.9):.3f}; Vw = {q(Vw,.1):.3f}/{q(Vw,.5):.3f}/{q(Vw,.9):.3f}")
    for m in (0.05,0.075,0.10):
        row=[]
        for k in (1,2,3,5,10**6):
            ns=[n_of(a,b,k,m) for a,b in bs]
            row.append(f"k={'inf' if k>1000 else k}: {q(ns,.1):.0f}/{q(ns,.5):.0f}/{q(ns,.9):.0f}")
        print(f"  m={m}: tasks (10/50/90%, power .8, DEFF=1) "+" | ".join(row))
