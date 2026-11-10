import sys; sys.path.insert(0,"/home/omar/.claude/jobs/54b71024/tmp/r1-stats")
from lib import *
from scale import tcrit
K=json.load(open('comps.json'))
def prof(src,keys):
    A=[K[src][k] for k in keys]; return A
succ_keys=[k for k,v in K['succ'].items() if v[1] is not None]
bill_keys=[k for k,v in K['bill'].items() if v[1] is not None]
def V(ab,r): return ab[0]+ab[1]/r
def hw(ab,m,r): return tcrit(m-1)*math.sqrt(V(ab,r)/m)
# profiles: for success
P={'succ':{
 'MiniMax-like (57 tasks, 2 runs observed)':K['succ']['MiniMax B2/B1, mean of 2 runs'],
 'median of 11 two-run contrasts':[st.median([K['succ'][k][0] for k in succ_keys]),st.median([K['succ'][k][1] for k in succ_keys])],
 'worst (P2 gpt-5-mini instr)':K['succ']['P2 gpt-5-mini instr/all, 2 runs'],
 'best (P2b GLM temp0 / P4)':K['succ']['P2b GLM instr/all, 2 runs']}}
print('success-diff components (a,b):',{k:[round(x,4) for x in v] for k,v in P['succ'].items()})
print('SUCCESS DIFF half-width (points), t-based, cluster-level; columns r=1,2,3')
for name,ab in P['succ'].items():
    for lab,m in [('57 dev (19 scen)',19),('147 train+dev (49)',49),('315 +test-normal (105)',105)]:
        print(f'{name:42s}{lab:24s}',' '.join(f'{100*hw(ab,m,r):5.1f}' for r in (1,2,3)))
# scenarios needed for +-3 points
print('\nscenarios needed for half-width 3 points (t~1.98; iterate)')
for name,ab in P['succ'].items():
    row=[]
    for r in (1,2,3):
        m=20
        for _ in range(30): m=V(ab,r)*tcrit(m-1)**2/0.03**2
        row.append(round(m))
    print(f'{name:42s}',row)
print('and for +-5 points')
for name,ab in P['succ'].items():
    row=[]
    for r in (1,2,3):
        m=20
        for _ in range(30): m=V(ab,r)*tcrit(max(1,round(m)-1))**2/0.05**2
        row.append(round(m))
    print(f'{name:42s}',row)
# bill
Bp={'MiniMax B2/B1 (large effect x0.42; 2 capped runs/arm)':K['bill']['MiniMax B2/B1, mean of 2 runs'],
 'median of 10 two-run contrasts':[st.median([K['bill'][k][0] for k in bill_keys]),st.median([K['bill'][k][1] for k in bill_keys])],
 'low-noise (P2b GLM instr/all)':K['bill']['P2b GLM instr/all, 2 runs'],
 'high (P1 pop6/none, runaways)':K['bill']['P1 pop6/none, 2 runs (33 sessions)']}
print('\nbill comps',{k:[round(x,4) for x in v] for k,v in Bp.items()})
print('LOG BILL RATIO half-width, shown as +-% on the ratio (approx exp(hw)-1); columns r=1,2,3')
for name,ab in Bp.items():
    for lab,m in [('57 dev (19)',19),('147 (49)',49),('315 (105)',105)]:
        print(f'{name:55s}{lab:14s}',' '.join(f'{100*(math.exp(hw(ab,m,r))-1):5.1f}%' for r in (1,2,3)))
print('\nscenarios for +-5% / +-10% on bill ratio')
for name,ab in Bp.items():
    out=[]
    for tgt in (0.05,0.10):
        for r in (1,2,3):
            m=20
            for _ in range(30): m=V(ab,r)*tcrit(max(1,round(m)-1))**2/math.log(1+tgt)**2
            out.append(round(m))
    print(f'{name:55s}','+-5%:',out[:3],' +-10%:',out[3:])
