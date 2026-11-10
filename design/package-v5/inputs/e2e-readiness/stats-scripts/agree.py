import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
def agree(a,b):
    T=list(a); n=len(T)
    both=sum(a[t][0] and b[t][0] for t in T); none=sum((not a[t][0]) and (not b[t][0]) for t in T)
    flips=n-both-none; po=(both+none)/n
    pa=sum(a[t][0] for t in T)/n; pb=sum(b[t][0] for t in T)/n
    pe=pa*pb+(1-pa)*(1-pb); k=(po-pe)/(1-pe) if pe<1 else float('nan')
    return n,flips,flips/n,k,both,none
rows=[('MiniMax B1 (all)',D['MiniMax-R3']['B1']['r1'],D['MiniMax-R3']['B1']['r2']),('MiniMax B2 (subset)',D['MiniMax-R3']['B2']['r1'],D['MiniMax-R3']['B2']['r2'])]
for mod in ['gpt-5-mini','gpt-5.4-mini']:
    for arm in ['all','enf','instr','drop']:
        rows.append((f'P2 {mod} {arm}',D['P2'][f'p2-main-{mod}-{arm}-r1'],D['P2'][f'p2-main-{mod}-{arm}-r2']))
for arm in ['all','instr']: rows.append((f'P2b GLM {arm}',D['P2b'][f'p2b-or-glm-5.3-{arm}-r1'],D['P2b'][f'p2b-or-glm-5.3-{arm}-r2']))
for arm in ['keep','mask']: rows.append((f'P4 {arm}',D['P4'][arm+'-r1'],D['P4'][arm+'-r2']))
o=D['P1']; common=set(o['none-r1'])&set(o['none-r2'])&set(o['pop6-r1'])&set(o['pop6-r2'])
for arm in ['none','pop6']: rows.append((f'P1 {arm} (33)',{t:o[arm+'-r1'][t] for t in common},{t:o[arm+'-r2'][t] for t in common}))
print('arm | n | flips | discord rate q | kappa | both pass | both fail')
qs=[]
for name,a,b in rows:
    n,f,q,k,bo,no=agree(a,b); print(f'{name:24s} {n:3d} {f:3d} {q:.3f} {k:.2f} {bo} {no}')
# bill run-to-run: per-task correlation of log cost between runs
import math
def lc(a,b):
    x=[math.log(a[t][1]) for t in a]; y=[math.log(b[t][1]) for t in a]
    mx,my=st.mean(x),st.mean(y); return sum((i-mx)*(j-my) for i,j in zip(x,y))/math.sqrt(sum((i-mx)**2 for i in x)*sum((j-my)**2 for j in y))
print('\nrun-to-run per-task log-bill correlation and total-bill ratio r2/r1, CV of per-task between-run log diff sd')
for name,a,b in rows:
    d=[math.log(b[t][1]/a[t][1]) for t in a]
    print(f'{name:24s} corr={lc(a,b):.2f} total r2/r1={sum(b[t][1] for t in b)/sum(a[t][1] for t in a):.2f} sd(log r2/r1 per task)={st.stdev(d):.2f}')
