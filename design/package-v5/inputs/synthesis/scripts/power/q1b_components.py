import sys,csv,collections,math,random
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
P=list(csv.DictReader(open('/tmp/claude-1000/s/323883559803/scratchpad/power/partial.csv')))
S=collections.defaultdict(dict); PC=collections.defaultdict(dict)
for r in P:
    k=(r['study'],r['model'],r['design'],int(r['pass']))
    S[k][r['task']]=int(r['success'])
    PC[k][r['task']]=int(r['n_pass'])/int(r['num_tests'])
# pairs: (label, study_A, model_A, study_X, model_X, X)
pairs=[('MM ps','main_groupb','mm','ps'),('MM ca','main_groupb','mm','ca'),('MM h','main_groupb','mm','h'),
       ('GLMor ps','main_groupb','glm','ps'),('GLMor ca','main_groupb','glm','ca'),('GLMor h','main_groupb','glm','h'),
       ('D4 ps','d4','glm_scads','ps'),('D4 ca','d4','glm_scads','ca'),
       ('DS ps','deepseek','ds_scads','ps'),('DS ca','deepseek','ds_scads','ca'),('DS H(A0) vs stored A1','a0','ds_scads','h')]
def comps(Q, stA, mo, X, stX=None):
    stX=stX or stA
    A=[Q[(stA if stA!='a0' else 'deepseek',mo,'a1',p)] for p in (1,2)]
    Xp=[Q[(stX,mo,X,p)] for p in (1,2)]
    ts=sorted(set(A[0])&set(A[1])&set(Xp[0])&set(Xp[1]))
    return A,Xp,ts
def stats(A,Xp,ts,binary=True):
    nrm=(lambda a,b: a!=b) if binary else (lambda a,b:(a-b)**2)
    # within-run variance per arm: E[p(1-p)] estimated as 1/2 * mean (y1-y2)^2 (unbiased for Var(y|task))
    wA=0.5*mean([(A[0][t]-A[1][t])**2 for t in ts]); wX=0.5*mean([(Xp[0][t]-Xp[1][t])**2 for t in ts])
    D1=[Xp[0][t]-A[0][t] for t in ts]; D2=[Xp[1][t]-A[1][t] for t in ts]
    Vp=cov(D1,D2)
    mu=mean(D1+D2)/1
    return wA,wX,Vp,mu
def run(Q,binary,label):
    print('\n==',label)
    print('cell | n sA sX | wA wX | Vp(persistent var of arm diff) | single-run var of diff Vp+wA+wX | share persistent')
    res={}
    for lab,stA,mo,X in pairs:
        stX=stA
        A,Xp,ts=comps(Q,stA,mo,X, 'a0' if stA=='a0' else None)
        wA,wX,Vp,mu=stats(A,Xp,ts,binary)
        sA=mean([(A[0][t]+A[1][t])/2 for t in ts]); sX=mean([(Xp[0][t]+Xp[1][t])/2 for t in ts])
        tot=Vp+wA+wX
        print(f"{lab:22s} n={len(ts)} sA={sA:.3f} sX={sX:.3f} | wA={wA:.3f} wX={wX:.3f} | Vp={Vp:+.4f} | var1={tot:.4f} | persistent share={Vp/tot:.2f}")
        res[lab]=(wA,wX,Vp,ts,A,Xp)
    return res
rb=run(S,True,'binary success'); 
rp=run(PC,False,'partial credit (fraction of unit tests passed)')
import pickle
