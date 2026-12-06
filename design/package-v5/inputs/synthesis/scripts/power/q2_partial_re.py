import sys,csv,collections
sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/power')
from common import *
exec(open('/tmp/claude-1000/s/323883559803/scratchpad/power/q1b_components.py').read().split("rb=run")[0])
print("Relative efficiency of partial-credit mean-difference vs success difference, per cell (single run, same harm m converted to partial scale as m*(1-q), q = mean partial credit of failed A1 runs)")
for lab,stA,mo,X in pairs:
    A,Xp,ts=comps(S,stA,mo,X,'a0' if stA=='a0' else None)
    A2,X2,_=comps(PC,stA,mo,X,'a0' if stA=='a0' else None)
    fails=[A2[p][t] for p in (0,1) for t in ts if A[p][t]==0]
    q=mean(fails) if fails else float('nan')
    d_b=[Xp[0][t]-A[0][t] for t in ts]+[Xp[1][t]-A[1][t] for t in ts]
    d_p=[X2[0][t]-A2[0][t] for t in ts]+[X2[1][t]-A2[1][t] for t in ts]
    print(f"{lab:22s} nfail={len(fails):3d} q={q:.2f} var_bin={var(d_b):.4f} var_pc={var(d_p):.4f} RE={(var(d_p)/(1-q)**2)/var(d_b):.2f}")
allf=[float(r['n_pass'])/float(r['num_tests']) for r in P if r['success']=='0' and r['study']!='a0']
import statistics
print("failed runs:",len(allf)," median partial",statistics.median(allf)," share with 0 tests passed",sum(a==0 for a in allf)/len(allf)," share >=0.5",sum(a>=0.5 for a in allf)/len(allf))
