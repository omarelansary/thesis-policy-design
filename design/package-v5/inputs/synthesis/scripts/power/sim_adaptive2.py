import math,random,sys
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from sim_adaptive import draw_latent,moments
def run(par,N,k_unif=None,k2=None,fclean=0.0,reps=300,rng=None):
    errs=[];runs=[];
    for _ in range(reps):
        L=draw_latent(N,par,rng); truth=sum(x-a for a,x in L)/N
        if k_unif:
            tot=0
            for a,x in L:
                ya=sum(rng.random()<a for _ in range(k_unif)); yx=sum(rng.random()<x for _ in range(k_unif)); tot+=(yx-ya)/k_unif
            est=tot/N; r=N*k_unif
        else:
            r=N; others=[];cleans=[]
            for a,x in L:
                if rng.random()<a and rng.random()<x: cleans.append((a,x))
                else: others.append((a,x))
            nc=len(cleans)
            so=0
            for a,x in others:
                ya=sum(rng.random()<a for _ in range(k2)); yx=sum(rng.random()<x for _ in range(k2)); so+=(yx-ya)/k2; r+=k2
            ncs=max(1,int(round(fclean*nc))) if fclean>0 else 0
            sc=0
            if ncs:
                for a,x in rng.sample(cleans,min(ncs,nc)):
                    ya=sum(rng.random()<a for _ in range(k2)); yx=sum(rng.random()<x for _ in range(k2)); sc+=(yx-ya)/k2; r+=k2
                clean_mean=sc/min(ncs,nc)
            else: clean_mean=0.0
            est=(so+clean_mean*nc)/N
        errs.append(est-truth); runs.append(r)
    n=len(errs); b=sum(errs)/n; mse=sum(e*e for e in errs)/n
    return b,math.sqrt(mse),sum(runs)/n
rng=random.Random(5)
for name,par in (('DS-H-like',(6.9,6.64,2.12,0.85)),('PC s=.9-like',(4.03,2.64,0.11,0.74))):
    print(name)
    for kw in (dict(k_unif=1),dict(k_unif=2),dict(k_unif=3),dict(k2=4,fclean=0.0),dict(k2=4,fclean=0.3),dict(k2=4,fclean=0.5),dict(k2=6,fclean=0.3),dict(k2=3,fclean=0.3)):
        b,r,rn=run(par,147,rng=rng,reps=300,**kw)
        print(f"  {kw}: bias {b:+.4f}  rmse {r:.4f}  pair-runs {rn:.0f}")
