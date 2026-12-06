import sys, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
rows=[]
for c in a0_cells()+csv_cells():
    ts=c['tasks']; cp=[t for t in ts if c['cap'][t]]
    sx=sum(c['num'][t] for t in cp)/sum(c['num'].values()); sy=sum(c['den'][t] for t in cp)/sum(c['den'].values())
    rows.append((c['label'],len(cp),len(ts),sx,sy))
for r in rows[:3]: print(r[0],f'capped {r[1]}/{r[2]}  share of arm bill {r[3]:.2f}  share of A1 bill {r[4]:.2f}')
print('median share arm',round(st.median(r[3] for r in rows),2),'range',round(min(r[3] for r in rows),2),round(max(r[3] for r in rows),2),'| baseline median',round(st.median(r[4] for r in rows),2),'range',round(min(r[4] for r in rows),2),round(max(r[4] for r in rows),2))
# A0 delta from the single re-roll task
c1,c2=a0_cells()[:2]; s1=stats(c1,c1['tasks']); s2=stats(c2,c2['tasks'])
print('A0 re-roll vs counted:',{k:(round(s1[k],3),round(s2[k],3),round(math.log(s2[k]/s1[k]),3)) for k in s1} if False else {k:(round(s1[k],3),round(s2[k],3)) for k in s1})
import math
print({k:round(math.log(s2[k]/s1[k]),3) for k in s1})
t='37a8675_2'; print('task',t,'num',c1['num'][t],c2['num'][t],'den',c1['den'][t],'cap',c1['cap'][t],'; total H bill',sum(c1['num'].values()),'A1',sum(c1['den'].values()),' median task bill H',st.median(c1['num'].values()))
# rank of top task in A0
top=sorted(c2['num'].items(),key=lambda x:-x[1])[:3]; print('top3 H bills (co2)',top)
