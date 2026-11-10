import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
import sys
# contrasts: name -> (list of runs of comparator, list of runs of treatment) ; runs are dicts task->(s,cost,calls)
def contr():
    C={}
    m=D['MiniMax-R3']
    C['MiniMax B2(subset)/B1(all), r1 vs r1']=([m['B1']['r1']],[m['B2']['r1']])
    C['MiniMax B2/B1, r2 vs r2']=([m['B1']['r2']],[m['B2']['r2']])
    C['MiniMax B2/B1, mean of 2 runs']=([m['B1']['r1'],m['B1']['r2']],[m['B2']['r1'],m['B2']['r2']])
    g=D['GLM-R3']; C['GLM B2/B1, 1 run']=([g['B1']['r1']],[g['B2']['r1']])
    p=D['P2']
    for mod in ['gpt-5-mini','gpt-5.4-mini']:
        for arm in ['enf','instr','drop']:
            C[f'P2 {mod} {arm}/all, 2 runs']=([p[f'p2-main-{mod}-all-r{i}'] for i in (1,2)],[p[f'p2-main-{mod}-{arm}-r{i}'] for i in (1,2)])
    q=D['P2b']; C['P2b GLM instr/all, 2 runs']=([q[f'p2b-or-glm-5.3-all-r{i}'] for i in (1,2)],[q[f'p2b-or-glm-5.3-instr-r{i}'] for i in (1,2)])
    k=D['P4']; C['P4 mask/keep, 2 runs (20 tasks)']=([k['keep-r1'],k['keep-r2']],[k['mask-r1'],k['mask-r2']])
    o=D['P1']; common=set(o['none-r1'])&set(o['none-r2'])&set(o['pop6-r1'])&set(o['pop6-r2'])
    f=lambda r:{t:r[t] for t in common}
    C['P1 pop6/none, 2 runs (33 sessions)']=([f(o['none-r1']),f(o['none-r2'])],[f(o['pop6-r1']),f(o['pop6-r2'])])
    return C
def build(c):
    ps=[pairs(a,b) for a,b in zip(*c)] if False else None
    runsC,runsT=c
    pl=[pairs(runsC[i],runsT[i]) for i in range(len(runsC))]
    return avg_runs(pl)
E_ROT=lambda T:math.log(sum(x['ct'] for x in T)/sum(x['cc'] for x in T))
E_GM=lambda T:sum(math.log(x['ct']/x['cc']) for x in T)/len(T)
E_MR=lambda T:math.log(sum(x['ct']/x['cc'] for x in T)/len(T))
def E_MED(T): return math.log(st.median([x['ct']/x['cc'] for x in T]))
def E_DROP(T):
    U=[x for x in T if not x['capped']]; return E_ROT(U)
def E_WIN(T,mult=5):
    # winsorise each task's per-run-averaged bill at mult x median comparator bill (pre-specifiable)
    m=st.median([x['cc'] for x in T]); cap=mult*m
    return math.log(sum(min(x['ct'],cap) for x in T)/sum(min(x['cc'],cap) for x in T))
def E_TRIM(T,frac=.1):
    # drop the frac of tasks with the largest max(ct,cc) (task-level paired trimming)
    k=int(round(len(T)*frac)); U=sorted(T,key=lambda x:max(x['ct'],x['cc']))[:len(T)-k] ; return E_ROT(U)
def E_PERREQ(T): # bill per request ratio, ratio of sums
    return math.log((sum(x['ct'] for x in T)/sum(x['nt'] for x in T))/(sum(x['cc'] for x in T)/sum(x['nc'] for x in T)))
if __name__=='__main__':
    C=contr()
    print("ratios are treatment/comparator (x). columns: ROT(all) | ROT(drop tasks capped in any run) [#dropped] | winsor5xmed | trim10% | geomean per-task | mean per-task ratio | median per-task | per-request ROT | succ diff")
    for name,c in C.items():
        T=build(c)
        row=[]
        for f in [E_ROT,E_DROP,E_WIN,E_TRIM,E_GM,E_MR,E_MED,E_PERREQ]:
            v=f(T); lo,hi=boot_ci(T,f,B=1500,seed=1)
            row.append(f"{math.exp(v):.2f}[{math.exp(lo):.2f},{math.exp(hi):.2f}]")
        ncap=sum(x['capped'] for x in T)
        sd=sum(x['st']-x['sc'] for x in T)/len(T); lo,hi=boot_ci(T,lambda U:sum(x['st']-x['sc'] for x in U)/len(U),B=1500,seed=1)
        print(f"{name}\n  n={len(T)} scen={len(set(x['s'] for x in T))} capped={ncap}\n  "+" | ".join(row)+f"\n  succ diff {sd:+.3f} [{lo:+.3f},{hi:+.3f}]")
