import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
import load,json,random,math,statistics as S,collections
I=load.I
TASKS=json.load(open(I+'main/MAIN-TASKS.json'))['tasks']
PIL=set(json.load(open(I+'pilot/PILOT-TASKS.json'))['tasks'])
CTL=json.load(open(I+'a0/A0-CONTROL-TASKS.json'))['tasks']
PR_REF=(0.2,0.02,0.6); PR_LP=(0.18,0.0036,0.72)
def rowbill(x,pr):
    f=x['prompt']-x['cached']
    return (f*pr[0]+x['cached']*pr[1]+x['completion']*pr[2])/1e6
def bill(rs,pr): return sum(rowbill(x,pr) for x in rs if x['status']=='ok')
def sc(t): return t.split('_')[0]
D={}
for d,ps in [('h',(1,2)),('a1',(1,2)),('k0',(1,)),('ps',(1,2)),('ca',(1,2))]:
    for p in ps:
        r,dup=load.load(d,p)
        assert set(r)==set(TASKS),(d,p,set(TASKS)-set(r))
        D[(d,p)]=r
CAPT=('task_cap','step_cap','refused_400')
def okrows(r): return [x for x in r['rows'] if x['status']=='ok']
def pertask(d,pr,tasks=TASKS,passes=None):
    ps=[p for (dd,p) in D if dd==d]
    out={}
    for t in tasks: out[t]=S.mean(bill(D[(d,p)][t]['rows'],pr) for p in ps)
    return out
def ratio(num,den,tasks): return sum(num[t] for t in tasks)/sum(den[t] for t in tasks)
def boot(fn,tasks,B=2000,seed=0,cluster=True):
    rng=random.Random(seed)
    if cluster:
        sc_=collections.defaultdict(list)
        for t in tasks: sc_[sc(t)].append(t)
        keys=sorted(sc_)
    out=[]
    for _ in range(B):
        if cluster:
            ts=[t for k in (rng.choice(keys) for _ in keys) for t in sc_[k]]
        else:
            ts=[rng.choice(tasks) for _ in tasks]
        out.append(fn(ts))
    out.sort()
    return out[int(0.025*B)],out[int(0.975*B)-1] if False else out[int(round(0.975*B))-1]
def ratio_fn(num,den):
    def f(ts): return sum(num[t] for t in ts)/sum(den[t] for t in ts)
    return f
def rep(name,num,den,tasks=TASKS,cluster=True):
    f=ratio_fn(num,den); pt=f(tasks); lo,hi=boot(f,list(tasks),cluster=cluster)
    print('%-40s %.3f (%.3f to %.3f)'%(name,pt,lo,hi)); return pt,lo,hi
if __name__=='__main__':
    T42=[t for t in TASKS if t not in PIL]; print('n pilot in tasks',len(TASKS)-len(T42))
    for lab,pr in (('REF',PR_REF),('LP',PR_LP)):
        print('==',lab)
        h=pertask('h',pr); a=pertask('a1',pr); k=pertask('k0',pr); ps=pertask('ps',pr); ca=pertask('ca',pr)
        print('totals H %.4f A1 %.4f K0 %.4f PS %.4f CA %.4f'%tuple(sum(x.values()) for x in (h,a,k,ps,ca)))
        rep('A H/A1 57',h,a); rep('H/A1 42',h,a,T42)
        pt=[h[t]/a[t] for t in TASKS]
        print('B mean %.3f median %.3f geo %.3f'%(S.mean(pt),S.median(pt),math.exp(S.mean(map(math.log,pt)))))
        rep('H/K0',h,k); rep('H/K0 42',h,k,T42); rep('H/PS',h,ps); rep('H/PS 42',h,ps,T42); rep('H/CA',h,ca); rep('H/CA 42',h,ca,T42); rep('K0/A1',k,a); rep('K0/A1 42',k,a,T42)
        rep('PS/A1',ps,a); rep('CA/A1',ca,a)
