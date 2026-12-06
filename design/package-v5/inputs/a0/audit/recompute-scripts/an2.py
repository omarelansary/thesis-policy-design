import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
T42=[t for t in TASKS if t not in PIL]
def isCap(d,p,t): return D[(d,p)][t]['term'] in CAPT
def capset(d): 
    s=set()
    for (dd,p) in D:
        if dd==d:
            for t in TASKS:
                if isCap(d,p,t): s.add(t)
    return s
for d in ['h','a1','k0','ps','ca']:
    for (dd,p) in sorted(D):
        if dd==d:
            c=[(t,D[(d,p)][t]['term']) for t in TASKS if isCap(d,p,t)]
            nsuc=sum(1 for t in TASKS if D[(d,p)][t]['success'])
            noev=[t for t in TASKS if not D[(d,p)][t]['has_eval']]
            termc=collections.Counter(D[(d,p)][t]['term'] for t in TASKS)
            print(d,p,'succ',nsuc,'capped',len(c),c,'noeval',noev,dict(termc))
# resolve per-pass success
suc={k:{t:int(bool(D[k][t]['success'])) for t in TASKS} for k in D}
def delta_tasks(a,b):
    pa=[p for (d,p) in D if d==a]; pb=[p for (d,p) in D if d==b]
    return {t:S.mean(suc[(a,p)][t] for p in pa)-S.mean(suc[(b,p)][t] for p in pb) for t in TASKS}
def dboot(dt,tasks=TASKS):
    f=lambda ts:S.mean(dt[t] for t in ts); return (f(tasks),)+boot(f,list(tasks))
for name,(a,b) in {'H-A1':('h','a1'),'H-K0':('h','k0'),'H-PS':('h','ps'),'H-CA':('h','ca'),'K0-A1':('k0','a1')}.items():
    dt=delta_tasks(a,b); print(name,'Delta all %.3f (%.3f,%.3f)'%dboot(dt),' 42: %.3f (%.3f,%.3f)'%dboot(dt,T42))
    # per pass for H-A1
dt=delta_tasks('h','a1')
for p in (1,2):
    dp={t:suc[('h',p)][t]-suc[('a1',p)][t] for t in TASKS}; print(' pass',p,'%.3f (%.3f,%.3f)'%dboot(dp))
# without capped
cap_any=capset('h')|capset('a1'); print('capped union H,A1',sorted(cap_any),len(cap_any))
nc=[t for t in TASKS if t not in cap_any]; print('n nocap',len(nc),'delta nocap %.3f (%.3f,%.3f)'%dboot(dt,nc))
# discordant per pass
print('discordant (mean passes != 0):',sum(1 for t in TASKS if dt[t]!=0))
for p in (1,2): print(' pass',p,'discordant',sum(1 for t in TASKS if suc[('h',p)][t]!=suc[('a1',p)][t]))
for d in ('h','a1','ps','ca'):
    print('flip',d,sum(1 for t in TASKS if suc[(d,1)][t]!=suc[(d,2)][t]))
h=pertask('h',PR_REF); a=pertask('a1',PR_REF)
print('nocap bill ratio REF',ratio(h,a,nc),boot(ratio_fn(h,a),nc))
hl=pertask('h',PR_LP); al=pertask('a1',PR_LP)
print('nocap bill ratio LP',ratio(hl,al,nc),boot(ratio_fn(hl,al),nc))
# pass spread: ratio of totals pass1 vs pass2 for H and A1
for d in ('h','a1'):
    b=[sum(bill(D[(d,p)][t]['rows'],PR_REF) for t in TASKS) for p in (1,2)]; print(d,'pass totals',b,'rel spread',abs(b[0]-b[1])/S.mean(b), 'ratio',b[1]/b[0])
# price sweep
for r in (0.025,0.1,0.5,1.0):
    pr=(0.2,0.2*r,0.6)
    print('sweep',r,'%.3f'%ratio(pertask('h',pr),pertask('a1',pr),TASKS))
# cost per passed task
for d in ('h','a1'):
    for lab,pr in (('REF',PR_REF),('LP',PR_LP)):
        tot=sum(bill(D[(d,p)][t]['rows'],pr) for p in (1,2) for t in TASKS); ns=sum(suc[(d,p)][t] for p in (1,2) for t in TASKS)
        print('cost/passed',d,lab,tot/ns, 'pass-mean:',tot/2/(ns/2))
