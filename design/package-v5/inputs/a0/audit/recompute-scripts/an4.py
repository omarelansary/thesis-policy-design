import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
def allr(d,p,t): return len(D[(d,p)][t]['rows'])
for d in ('h','a1','ps','ca','k0'):
    ps=[p for (dd,p) in D if dd==d]
    print(d,'all rows/task %.3f'%S.mean(S.mean(allr(d,p,t) for p in ps) for t in TASKS),' error rows',sum(1 for p in ps for t in TASKS for x in D[(d,p)][t]['rows'] if x['status']!='ok'))
h={t:S.mean(allr('h',p,t) for p in (1,2)) for t in TASKS}; a={t:S.mean(allr('a1',p,t) for p in (1,2)) for t in TASKS}
ps_={t:S.mean(allr('ps',p,t) for p in (1,2)) for t in TASKS}
f=lambda ts:S.mean(math.log(h[t]/a[t]) for t in ts)
lo,hi=boot(f,TASKS); print('ALL-rows log ratio',math.exp(f(TASKS)),math.exp(lo),math.exp(hi),'totals',sum(h.values())/sum(a.values()),'H/PS',sum(h.values())/sum(ps_.values()))
# H without predictor row
for p in (1,2):
    ms=[x['n_tools'] for t in TASKS for x in okrows(D[('h',p)][t])[1:]]
    print('H later rows mean tools',S.mean(ms),len(ms))
    nn=[len(set(x['n_tools'] for x in okrows(D[('h',p)][t])[1:])) for t in TASKS]
H=[x for p in (1,2) for t in TASKS for x in okrows(D[('h',p)][t])]
print('H mean tools all ok rows',S.mean(x['n_tools'] for x in H))
# predictor rows count & prompt tokens
pre=[okrows(D[('h',p)][t])[0] for p in (1,2) for t in TASKS]
print('predictor rows n tools',collections.Counter(x['n_tools'] for x in pre), 'mean prompt',S.mean(x['prompt'] for x in pre),'completion',S.mean(x['completion'] for x in pre),'max compl',max(x['completion'] for x in pre))
