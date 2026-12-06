import sys,csv,collections,math,random
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
exec(open('/tmp/claude-1000/s/323883559803/scratchpad/power/q1b_components.py').read().split("rb=run")[0])
def getcell(lab,stA,mo,X):
    A,Xp,ts=comps(S,stA,mo,X,'a0' if stA=='a0' else None)
    return ts,[ [Xp[p][t]-A[p][t] for t in ts] for p in (0,1)],[Xp[0][t]-A[0][t] for t in ts]
def est(ts,D):
    D1,D2=D
    Vp=cov(D1,D2); allD=D1+D2; Vrun=(var(D1)+var(D2))/2
    return Vp,Vrun
def sib_cov(ts,D):
    # cross-pass sibling covariance: mean over ordered pairs i!=j same scenario of (D1_i-mu)(D2_j-mu)
    D1,D2=D; mu1,mu2=mean(D1),mean(D2)
    by=collections.defaultdict(list)
    for i,t in enumerate(ts): by[scen(t)].append(i)
    s=0;c=0
    for idx in by.values():
        for i in idx:
            for j in idx:
                if i!=j: s+=(D1[i]-mu1)*(D2[j]-mu2); c+=1
    return s/c
print("cell | Vp | Vrun | Vw=Vrun-Vp | cross-pass sibling cov | rho_p=sibcov/Vp")
tot_sib=0;tot_vp=0
res={}
for lab,stA,mo,X in pairs:
    ts,D,_=getcell(lab,stA,mo,X); Vp,Vrun=est(ts,D); sc=sib_cov(ts,D)
    res[lab]=(Vp,Vrun,sc)
    tot_sib+=sc; tot_vp+=Vp
    print(f"{lab:22s} Vp={Vp:+.4f} Vrun={Vrun:.4f} Vw={Vrun-Vp:.4f} sibcov={sc:+.4f} rho_p={sc/Vp if Vp>0.01 else float('nan'):+.2f}")
print("pooled rho_p = sum sibcov / sum Vp =",tot_sib/tot_vp, "  -> DEFF_p = 1+2*rho_p =",1+2*tot_sib/tot_vp)
import statistics
vps=[v[0] for v in res.values()]; vr=[v[1] for v in res.values()]
print("median Vp",statistics.median(vps)," mean",mean(vps)," median Vrun",statistics.median(vr)," mean Vrun",mean(vr))
