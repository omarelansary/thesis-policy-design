import sys,csv,collections,math,random
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
exec(open('/tmp/claude-1000/s/323883559803/scratchpad/power/q1b_components.py').read().split("rb=run")[0])
meta={}
for r in P:
    meta[(r['study'],r['model'],r['task'])]=(int(r['difficulty']) if r['difficulty'] else 0,int(r['num_tests']))
# ---- covariates for the pass-2 paired difference: A1 pass-1 outcome, partial credit of A1 pass 1, difficulty, num_tests; OLS r^2 (adjusted)
def ols_r2(y,Xcols):
    n=len(y); k=len(Xcols)+1
    # normal equations via simple Gaussian elimination
    X=[[1.0]+[c[i] for c in Xcols] for i in range(n)]
    A=[[sum(X[i][a]*X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    bvec=[sum(X[i][a]*y[i] for i in range(n)) for a in range(k)]
    for i in range(k):
        piv=max(range(i,k),key=lambda r:abs(A[r][i])); A[i],A[piv]=A[piv],A[i]; bvec[i],bvec[piv]=bvec[piv],bvec[i]
        if abs(A[i][i])<1e-12: return float('nan')
        for r in range(i+1,k):
            f=A[r][i]/A[i][i]
            for c in range(i,k): A[r][c]-=f*A[i][c]
            bvec[r]-=f*bvec[i]
    beta=[0]*k
    for i in reversed(range(k)):
        beta[i]=(bvec[i]-sum(A[i][j]*beta[j] for j in range(i+1,k)))/A[i][i]
    yh=[sum(beta[a]*X[i][a] for a in range(k)) for i in range(n)]
    my=mean(y); sst=sum((v-my)**2 for v in y); sse=sum((v-h)**2 for v,h in zip(y,yh))
    r2=1-sse/sst; adj=1-(1-r2)*(n-1)/(n-k)
    return r2,adj
print("== covariate adjustment of the pass-2 paired difference (X2-A2): R^2 (adjusted R^2) ; covariates: A1 pass-1 success, A1 pass-1 partial credit, difficulty, num_tests")
for lab,stA,mo,X in pairs:
    A,Xp,ts=comps(S,stA,mo,X,'a0' if stA=='a0' else None)
    A2,X2,_=comps(PC,stA,mo,X,'a0' if stA=='a0' else None)
    y=[Xp[1][t]-A[1][t] for t in ts]
    cA=[A[0][t] for t in ts]; cP=[A2[0][t] for t in ts]
    dif=[meta[(stA if stA!='a0' else 'deepseek',mo,t)][0] for t in ts]; nt=[meta[(stA if stA!='a0' else 'deepseek',mo,t)][1] for t in ts]
    # alternative richer covariate: other-pass diff (X1-A1) -> that is the 'repeat' info, shown for contrast
    d1=[Xp[0][t]-A[0][t] for t in ts]
    r_a=ols_r2(y,[cA]); r_b=ols_r2(y,[cA,cP,dif,nt]); r_c=ols_r2(y,[d1])
    print(f"{lab:22s} A1-pass1 only R2={r_a[0]:.3f} (adj {r_a[1]:+.3f}); +partial,difficulty,num_tests R2={r_b[0]:.3f} (adj {r_b[1]:+.3f}); other-pass diff R2={r_c[0]:.3f} (adj {r_c[1]:+.3f})")
# ---- pass@2 (any of two runs) and pass^2 (both): RD, discordance, per-task var
print("\n== alternative constructs from the two passes (n=57): pass@2 = passes in at least one of 2 runs ; pass^2 = both runs")
for lab,stA,mo,X in pairs:
    A,Xp,ts=comps(S,stA,mo,X,'a0' if stA=='a0' else None)
    for nm,f in (('single-run(mean of 2)',lambda a,b:(a+b)/2),('pass@2',lambda a,b:max(a,b)),('pass^2',lambda a,b:min(a,b))):
        sA=[f(A[0][t],A[1][t]) for t in ts]; sX=[f(Xp[0][t],Xp[1][t]) for t in ts]
        D=[x-a for a,x in zip(sA,sX)]
        m,hw,deff,G=cluster_mean_ci(D,ts)
        if nm=='single-run(mean of 2)': base=(mean(sA),hw)
        print(f"  {lab:22s} {nm:22s} sA={mean(sA):.3f} sX={mean(sX):.3f} RD={m:+.3f} hw={hw:.3f} var={var(D):.4f}")
