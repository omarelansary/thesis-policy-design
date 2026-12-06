import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
rows=load(); C=cells(rows)
# groups with two passes of a1 and others
groups=sorted({(k[0],k[1]) for k in C})
out=[]
print("study model | s_A1(2-pass) d_A1(flip share) w_A1=d/2 | X: s_X  d_X(flip) | cross-arm d (pass1,pass2) | RD pooled hw DEFF | Vp_hat (cov of pass diffs) var(Dbar)")
for (st,mo) in groups:
    A1=[C.get((st,mo,'a1',p)) for p in (1,2)]
    if not all(A1): continue
    tasks=sorted(A1[0].keys()&A1[1].keys())
    sA=mean([ (A1[0][t]+A1[1][t])/2 for t in tasks])
    dA=mean([A1[0][t]!=A1[1][t] for t in tasks])
    for X in ('ps','ca','h'):
        Xp=[C.get((st,mo,X,p)) for p in (1,2)]
        if not all(Xp): continue
        ts=sorted(set(tasks)&Xp[0].keys()&Xp[1].keys())
        sX=mean([(Xp[0][t]+Xp[1][t])/2 for t in ts]); dX=mean([Xp[0][t]!=Xp[1][t] for t in ts])
        dc=[mean([Xp[p][t]!=A1[p][t] for t in ts]) for p in (0,1)]
        D1=[Xp[0][t]-A1[0][t] for t in ts]; D2=[Xp[1][t]-A1[1][t] for t in ts]
        Dbar=[(a+b)/2 for a,b in zip(D1,D2)]
        m,hw,deff,G=cluster_mean_ci(Dbar,ts)
        Vp=cov(D1,D2)   # estimates var_i(pX_i-pA_i)
        print(f"{st:11s} {mo:9s} {X:3s} n={len(ts)} sA={sA:.3f} dA={dA:.3f} sX={sX:.3f} dX={dX:.3f} dcross={dc[0]:.3f},{dc[1]:.3f} RD={m:+.3f} hw={hw:.3f} DEFF={deff:.2f} Vp={Vp:+.4f} var(Dbar)={var(Dbar):.4f}")
