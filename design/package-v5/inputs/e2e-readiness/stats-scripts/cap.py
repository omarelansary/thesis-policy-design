import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
def cap(r): return {t for t,v in r.items() if v[2]>=48}
mm=D['MiniMax-R3']
print('MiniMax B2 capped r1,r2,overlap:',len(cap(mm['B2']['r1'])),len(cap(mm['B2']['r2'])),len(cap(mm['B2']['r1'])&cap(mm['B2']['r2'])))
p=D['P2']
for mod in ['gpt-5-mini']:
    for arm in ['all','drop','enf','instr']:
        a,b=cap(p[f'p2-main-{mod}-{arm}-r1']),cap(p[f'p2-main-{mod}-{arm}-r2']); print(mod,arm,len(a),len(b),len(a&b))
# bill per success & per-run share of the top-1 task
for lab,runs in [('MiniMax B1',[mm['B1']['r1'],mm['B1']['r2']]),('MiniMax B2',[mm['B2']['r1'],mm['B2']['r2']])]:
    for i,r in enumerate(runs):
        c=sum(v[1] for v in r.values()); s=sum(v[0] for v in r.values()); print(lab,f'r{i+1} bill per task {c/57:.4f} bill per success {c/s:.4f}; bill/request {c/sum(v[2] for v in r.values()):.5f}; requests/task {sum(v[2] for v in r.values())/57:.1f}')
g=D['GLM-R3']
for a in ['B1','B2']:
    r=g[a]['r1']; c=sum(v[1] for v in r.values()); s=sum(v[0] for v in r.values()); print('GLM',a,f'bill/task {c/57:.4f} per success {c/s:.4f}; per request {c/sum(v[2] for v in r.values()):.5f}; req/task {sum(v[2] for v in r.values())/57:.1f}')
# A vs B per-request: ratio-of-sums vs mean of per-task rates
for lab,r in [('MM B1 r1',mm['B1']['r1']),('MM B2 r1',mm['B2']['r1']),('GLM B1',g['B1']['r1']),('GLM B2',g['B2']['r1'])]:
    A=sum(v[1] for v in r.values())/sum(v[2] for v in r.values()); Bm=st.mean(v[1]/v[2] for v in r.values()); print(lab,f'A(per request, ratio of sums)={A:.5f}  B(mean of per-task rates)={Bm:.5f}')
