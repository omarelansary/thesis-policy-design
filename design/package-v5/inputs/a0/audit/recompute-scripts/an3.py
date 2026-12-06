import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
T42=[t for t in TASKS if t not in PIL]
def nreq(d,p,t): return len(okrows(D[(d,p)][t]))
def req_pt(d): 
    ps=[p for (dd,p) in D if dd==d]; return {t:S.mean(nreq(d,p,t) for p in ps) for t in TASKS}
def srch_pt(d):
    ps=[p for (dd,p) in D if dd==d]; return {t:S.mean(D[(d,p)][t]['searches'] or 0 for p in ps) for t in TASKS}
for d in ('h','a1','k0','ps','ca'):
    r=req_pt(d); s=srch_pt(d)
    rows=[x for (dd,p) in D if dd==d for t in TASKS for x in okrows(D[(dd,p)][t])]
    npass=len([1 for (dd,p) in D if dd==d])
    pr=sum(x['prompt'] for x in rows)/len(rows); ca=sum(x['cached'] for x in rows)/sum(x['prompt'] for x in rows); co=sum(x['completion'] for x in rows)/len(rows)
    nt=S.mean(x['n_tools'] for x in rows)
    print(d,'req/task %.2f'%S.mean(r.values()),'searches/task %.3f'%S.mean(s.values()),'prompt/req %.0f cached share %.4f compl/req %.0f ntools/req %.2f'%(pr,ca,co,nt),'total rows',len(rows))
    for p in [p for (dd,p) in D if dd==d]:
        print('   pass',p,'req/task %.2f'%S.mean(nreq(d,p,t) for t in TASKS),'searches %.3f'%S.mean(D[(d,p)][t]['searches'] or 0 for t in TASKS))
h=req_pt('h'); a=req_pt('a1')
print('req ratio totals H/A1 %.3f'%(sum(h.values())/sum(a.values())),'geo log ratio',math.exp(S.mean(math.log(h[t]/a[t]) for t in TASKS)))
f=lambda ts:S.mean(math.log(h[t]/a[t]) for t in ts)
lo,hi=boot(f,TASKS); print('log ratio req %.3f (%.3f to %.3f)  exp: %.3f (%.3f,%.3f)'%(math.exp(f(TASKS)),math.exp(lo),math.exp(hi),f(TASKS),lo,hi))
print('H/PS req totals',sum(h.values())/sum(req_pt('ps').values()),'PS/A1',sum(req_pt('ps').values())/sum(a.values()),'K0/A1',sum(req_pt('k0').values())/sum(a.values()))
# "compared tasks" searches: A1 3.6 vs H 0.47
# H n_tools consistency
for p in (1,2):
    bad=[];cnt=collections.Counter()
    for t in TASKS:
        rs=okrows(D[('h',p)][t])
        if not rs: bad.append((t,'norows')); continue
        if rs[0]['n_tools']!=0: bad.append((t,'first',rs[0]['n_tools']))
        later=set(x['n_tools'] for x in rs[1:]); 
        shas=set(x['tools_sha'] for x in rs[1:])
        if len(later)>1 or len(shas)>1: bad.append((t,later,shas))
        for n in later: cnt[n]+=1
        z=[x for x in rs[1:] if x['n_tools']==0]
        if z: bad.append((t,'zero-later',len(z)))
        if rs[1:] and not (17<=min(later) and max(later)<=36): bad.append((t,'range',later))
    print('H pass',p,'bad',bad,'ntools dist',sorted(cnt.items()))
# A1 n_tools
for p in (1,2):
    c=collections.Counter(x['n_tools'] for t in TASKS for x in okrows(D[('a1',p)][t])); print('A1',p,c)
