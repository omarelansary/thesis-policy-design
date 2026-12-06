import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
T='37a8675_2'
fa=[x for x in load.rows('h1-ds-h-c1') if x['task']==T]
print('first attempt rows',len(fa),collections.Counter(x['status'] for x in fa),'bill REF',bill(fa,PR_REF),'LP',bill(fa,PR_LP))
print('max prompt',max(x['prompt'] for x in fa if x['status']=='ok'),'completion>=16384 rows',sum(1 for x in fa if x.get('completion')==16384),collections.Counter(x.get('finish_reason') for x in fa))
rr=D[('h',1)][T]; print('rerun',rr['tag'],len(rr['rows']),'bill',bill(rr['rows'],PR_REF),'success',rr['success'],rr['term'])
print('rerun pass 2',bill(D[('h',2)][T]['rows'],PR_REF),D[('h',2)][T]['success'])
print('a1 on task',[bill(D[('a1',p)][T]['rows'],PR_REF) for p in (1,2)])
s=load.stats('h1-ds-h-c1')['tasks'][T];print('stats first attempt',{k:s.get(k) for k in ('exception','terminated','spend','calls','steps')})
for lab,pr in (('REF',PR_REF),('LP',PR_LP)):
    h=pertask('h',pr); a=pertask('a1',pr)
    h2=dict(h); h2[T]=(bill(fa,pr)+bill(D[('h',2)][T]['rows'],pr))/2
    f=ratio_fn(h2,a); print(lab,'sens ratio %.3f'%f(TASKS),boot(f,TASKS), 'task typical per-task bill mean H',S.mean(h.values()))
# success sensitivity
suc={k:{t:int(bool(D[k][t]['success'])) for t in TASKS} for k in D}
s1=dict(suc[('h',1)]); s1[T]=0
dt={t:S.mean([s1[t],suc[('h',2)][t]])-S.mean([suc[('a1',1)][t],suc[('a1',2)][t]]) for t in TASKS}
f=lambda ts:S.mean(dt[t] for t in ts); print('sens delta %.3f'%f(TASKS),boot(f,TASKS),'rerun success',suc[('h',1)][T])
