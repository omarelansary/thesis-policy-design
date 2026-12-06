# Latent-model simulation: (1) fit a logit-normal bivariate task-probability model to moments of a cell; (2) compare uniform repeats vs two-stage (screen then extra runs on non-(1,1) tasks)
# for estimating theta = mean_i (pX_i - pA_i) over N tasks. Stdlib only. Illustrative: the latent model is an assumption [S], moments are [F].
import math,random,sys
random.seed(7)
def sig(x): return 1/(1+math.exp(-x))
def draw_latent(n,par,rng):
    a,tau,dl,rho=par; out=[]
    for _ in range(n):
        z1=rng.gauss(0,1); z2=rng.gauss(0,1)
        pA=sig(a+tau*z1); pX=sig(a+dl+tau*(rho*z1+math.sqrt(1-rho*rho)*z2))
        out.append((pA,pX))
    return out
def moments(par,n=20000,seed=1):
    rng=random.Random(seed); L=draw_latent(n,par,rng)
    sA=sum(a for a,_ in L)/n; sX=sum(x for _,x in L)/n
    wA=sum(a*(1-a) for a,_ in L)/n; wX=sum(x*(1-x) for _,x in L)/n
    d=[x-a for a,x in L]; md=sum(d)/n; Vp=sum((v-md)**2 for v in d)/n
    return sA,sX,wA,wX,Vp
def fit(target,iters=3000):
    best=None;rng=random.Random(3)
    for _ in range(iters):
        par=(rng.uniform(0,4),rng.uniform(0.3,4),rng.uniform(-1,2),rng.uniform(0,1))
        m=moments(par,4000,seed=5)
        err=sum(((m[i]-target[i])/ (0.05 if i<2 else 0.01 if i<4 else 0.01))**2 for i in range(5))
        if best is None or err<best[0]: best=(err,par)
    # refine
    err,par=best
    for _ in range(1500):
        cand=tuple(max(0.05,min(v+rng.gauss(0,0.1),9)) if i!=3 else max(0,min(1,v+rng.gauss(0,0.05))) for i,v in enumerate(par))
        cand=(cand[0],cand[1],par[2]+rng.gauss(0,0.1),cand[3])
        m=moments(cand,4000,seed=5)
        e=sum(((m[i]-target[i])/(0.05 if i<2 else 0.01))**2 for i in range(5))
        if e<err: err,par=e,cand
    return par,moments(par,40000,seed=9),err
def run_design(par,N,design,reps,rng):
    ests=[];runs=[];truths=[]
    for _ in range(reps):
        L=draw_latent(N,par,rng)
        truth=sum(x-a for a,x in L)/N
        if design[0]=='uniform':
            k=design[1]; tot=0
            for a,x in L:
                ya=sum(rng.random()<a for _ in range(k)); yx=sum(rng.random()<x for _ in range(k))
                tot+=(yx-ya)/k
            est=tot/N; r=N*k
        else:
            k2=design[1]; k1=design[2] if len(design)>2 else 1
            # stage 1: k1 pair-runs for all; screen: tasks with all runs pass in both arms are 'clean'
            strata={}
            nclean=0; sum_other=0.0; cnt_other=0; runs_used=N*k1
            for a,x in L:
                y1a=[rng.random()<a for _ in range(k1)]; y1x=[rng.random()<x for _ in range(k1)]
                if all(y1a) and all(y1x):
                    nclean+=1; continue
                ya=sum(rng.random()<a for _ in range(k2)); yx=sum(rng.random()<x for _ in range(k2))
                sum_other+=(yx-ya)/k2; cnt_other+=1; runs_used+=k2
            # estimator: stratum 'clean' assumed diff 0 ; others: mean stage-2 diff (stage-2 only: unbiased given selection)
            est=sum_other/N
            r=runs_used
        ests.append(est);truths.append(truth);runs.append(r)
    n=len(ests)
    bias=sum(e-t for e,t in zip(ests,truths))/n
    mse=sum((e-t)**2 for e,t in zip(ests,truths))/n
    return bias,math.sqrt(mse),sum(runs)/n
if __name__=='__main__':
    targets={'DS-H (A0)':(0.842,0.904,0.035,0.026,0.050),'PC s=.9-like':(0.886,0.84,0.061,0.100,0.0265)}
    # PC s=.9 profile: sA .9 sX .9, w_each .055, Vp .0265
    targets['PC s=.9-like']=(0.90,0.90,0.055,0.055,0.0265)
    for name,t in targets.items():
        par,m,err=fit(t,1200)
        print(name,'target',t,'fit par',tuple(round(v,2) for v in par),'moments',tuple(round(v,3) for v in m))
        rng=random.Random(11)
        N=147
        print('  design: (bias, RMSE vs pool-mean truth, mean pair-runs)  [N=147; RMSE here is error about the realised pool mean = run-noise + stage-selection error only]')
        for d in (('uniform',1),('uniform',2),('uniform',3),('two',4,1),('two',3,1),('two',6,1),('two',2,1)):
            b,r,runs=run_design(par,N,d,300,rng)
            print(f"   {d}: bias {b:+.4f} rmse {r:.4f} runs {runs:.0f}")
