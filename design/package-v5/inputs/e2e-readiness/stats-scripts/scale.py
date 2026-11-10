import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
from est import contr
import itertools
# t critical values for 95% two-sided, df=m-1 (approx table)
def tcrit(df):
    tab={1:12.71,2:4.30,3:3.18,4:2.78,5:2.57,6:2.45,7:2.36,8:2.31,9:2.26,10:2.23,12:2.18,14:2.14,16:2.12,18:2.10,20:2.09,25:2.06,30:2.04,40:2.02,60:2.00,120:1.98}
    ks=sorted(tab); 
    for k in ks:
        if df<=k: return tab[k]
    return 1.96
def clus(T):
    cl={}
    for x in T: cl.setdefault(x['s'],[]).append(x)
    return cl
def var_succ(T):
    """variance of overall mean d: cluster-mean-based (ratio estimator over tasks) -> returns (Var, m, naive task-level Var)"""
    cl=clus(T); m=len(cl); N=len(T); dbar=sum(x['st']-x['sc'] for x in T)/N
    Sc=[sum((x['st']-x['sc']-dbar) for x in v) for v in cl.values()]
    var=m/(m-1)*sum(s*s for s in Sc)/N**2
    naive=st.variance([x['st']-x['sc'] for x in T])/N
    return var,m,naive
def var_logrot(T):
    cl=clus(T); m=len(cl); SC=sum(x['cc'] for x in T); ST=sum(x['ct'] for x in T)
    U=[sum(x['ct']/ST-x['cc']/SC for x in v) for v in cl.values()]
    return m/(m-1)*sum(u*u for u in U), m
def run_view(c, idx_c, idx_t):
    runsC,runsT=c
    return pairs(runsC[idx_c],runsT[idx_t])
def comps(c,fn):
    """returns V1,V2 (variance at r=1 averaged over run combos, and at r=2) scaled to per-cluster units: V*m"""
    runsC,runsT=c
    nr=len(runsC); v1=[]
    for i in range(nr):
        for j in range(nr):
            T=run_view(c,i,j); r=fn(T); v1.append(r[0]*r[1])
    T2=build_avg(c); r=fn(T2); v2=r[0]*r[1]
    return st.mean(v1),v2,len(runsC),r[1]
def build_avg(c):
    runsC,runsT=c
    return avg_runs([pairs(runsC[i],runsT[i]) for i in range(len(runsC))])
if __name__=='__main__':
    C=contr()
    print('SUCCESS DIFF: per-cluster variance V (Var_total = V/m), r=1 combos avg, r=2; a=task-level component, b=run-noise component; naive-vs-cluster ratio')
    comp_s={}
    for name,c in C.items():
        if len(c[0])<2 and 'GLM B2/B1' not in name: continue
        if len(c[0])==1:
            T=build_avg(c); v,m,nv=var_succ(T); print(f'{name:42s} r=1 only: V1={v*m:.4f} m={m} SE@obs={math.sqrt(v):.3f} deff={v/nv:.2f}'); comp_s[name]=(v*m,None); continue
        v1,v2,nr,m=comps(c,var_succ)
        b=max(0,2*(v1-v2)); a=max(0,2*v2-v1)
        T=build_avg(c); v,m,nv=var_succ(T)
        comp_s[name]=(a,b)
        print(f'{name:42s} V1={v1:.4f} V2={v2:.4f} -> a={a:.4f} b={b:.4f} m={m} SE@r=2={math.sqrt(v2/m):.3f} deff(r2)={v/nv:.2f}')
    print('\nLOG BILL RATIO (ratio of totals): per-cluster variance')
    comp_b={}
    for name,c in C.items():
        if len(c[0])==1:
            T=build_avg(c); v,m=var_logrot(T); print(f'{name:42s} r=1: V1={v*m:.4f} m={m} SE={math.sqrt(v):.3f}'); comp_b[name]=(v*m,None); continue
        v1,v2,nr,m=comps(c,var_logrot)
        b=max(0,2*(v1-v2)); a=max(0,2*v2-v1); comp_b[name]=(a,b)
        print(f'{name:42s} V1={v1:.4f} V2={v2:.4f} -> a={a:.4f} b={b:.4f} m={m} SE@r=2={math.sqrt(v2/m):.3f}')
    json.dump({'succ':comp_s,'bill':comp_b},open('comps.json','w'))
