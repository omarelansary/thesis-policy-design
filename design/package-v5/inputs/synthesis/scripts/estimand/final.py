import sys, json, math, statistics as st; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from cells import *
R=json.load(open(SCR+'results.json'))
R=[r for r in R if not r['label'].startswith('A0/ds/H-vs-A1 (first')]
for k in ('A','MR','MdR','GM','RM'):
    w=[math.log(r['ci'][k][1]/r['ci'][k][0]) for r in R]
    print('median log-width of 95% cluster-bootstrap interval',k,round(st.median(w),3),' max',round(max(w),3))
print('MR>=GM in all cells:',all(r['base']['MR']>=r['base']['GM']-1e-12 for r in R))
for c in a0_cells()[:2]+[x for x in csv_cells() if x['label'] in ('d4/glm_scads/ps-vs-a1','deepseek/ds_scads/ps-vs-a1','d5/ds_scads/ps-vs-a1','main_groupb/glm/ca-vs-a1')]:
    ts=c['tasks']; cp=[t for t in ts if c['cap'][t]]; un=[t for t in ts if not c['cap'][t]]
    Y=sum(c['den'].values())
    cx=sum(c['num'][t] for t in cp); cy=sum(c['den'][t] for t in cp); ux=sum(c['num'][t] for t in un); uy=sum(c['den'][t] for t in un)
    print(c['label'],f"A-1 = {(cx+ux)/Y-1:+.3f} = capped part {(cx-cy)/Y:+.3f} + uncapped part {(ux-uy)/Y:+.3f}  ({len(cp)} capped of {len(ts)})")
