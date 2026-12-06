import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
s=load.stats('hc-ds-a1-ctl'); e=load.ev('hc-ds-a1-ctl'); rr=load.rows('hc-ds-a1-ctl')
byt=collections.defaultdict(list)
for x in rr: byt[x['task']].append(x)
print(sorted(s['tasks'])==sorted(CTL),len(s['tasks']))
C={}
for t in CTL:
    v=s['tasks'][t]; print(t,v['exception'],v['terminated'],'succ',e.get(t,{}).get('success') if e else None,'rows',len(byt[t]),'ok',sum(1 for x in byt[t] if x['status']=='ok'),'searches',v.get('searches'))
    C[t]=bill(byt[t],PR_REF)
a=pertask('a1',PR_REF)
for excl in (None,'4fab96f_2'):
    ts=[t for t in CTL if t!=excl]
    num=sum(C[t] for t in ts); den=sum(a[t] for t in ts)
    pt=[C[t]/a[t] for t in ts]
    f=lambda tt:sum(C[t] for t in tt)/sum(a[t] for t in tt)
    print('excl',excl,'ratio of totals %.3f'%(num/den),'boot task-level',boot(f,ts,cluster=False),'ratios',[round(x,2) for x in pt])
    # requests
    okn=lambda t:sum(1 for x in byt[t] if x['status']=='ok')
    alln=lambda t:len(byt[t])
    ar=lambda t:S.mean(len(okrows(D[('a1',p)][t])) for p in (1,2))
    arA=lambda t:S.mean(len(D[('a1',p)][t]['rows']) for p in (1,2))
    print('  req ok: ctl total',sum(okn(t) for t in ts),'A1 mean total',sum(ar(t) for t in ts),'ratio of totals %.3f'%(sum(okn(t) for t in ts)/sum(ar(t) for t in ts)),'geo %.3f'%math.exp(S.mean(math.log(okn(t)/ar(t)) for t in ts)))
    print('  req all rows: ratio %.3f'%(sum(alln(t) for t in ts)/sum(arA(t) for t in ts)),'geo %.3f'%math.exp(S.mean(math.log(alln(t)/arA(t)) for t in ts)))
    f2=lambda tt:S.mean(math.log(okn(t)/ar(t)) for t in tt); lo,hi=boot(f2,ts,cluster=False); print('  geo ok CI',math.exp(lo),math.exp(hi))
    f3=lambda tt:S.mean(math.log(alln(t)/arA(t)) for t in tt); lo,hi=boot(f3,ts,cluster=False); print('  geo all CI',math.exp(lo),math.exp(hi))
    # cached share
    cs=lambda rows:sum(x['cached'] for x in rows if x['status']=='ok')/sum(x['prompt'] for x in rows if x['status']=='ok')
    print('  cached share ctl %.3f'%cs([x for t in ts for x in byt[t]]),'A1 %.3f'%cs([x for p in (1,2) for t in ts for x in D[('a1',p)][t]['rows']]))
    print('  prompt/req ctl',S.mean(x['prompt'] for t in ts for x in byt[t] if x['status']=='ok'),'A1',S.mean(x['prompt'] for p in (1,2) for t in ts for x in D[('a1',p)][t]['rows'] if x['status']=='ok'))
    for p in (1,2): print('  A1 pass',p,'succ on tasks',sum(1 for t in ts if D[('a1',p)][t]['success']))
    print('  ctl succ',sum(1 for t in ts if e[t]['success']))
