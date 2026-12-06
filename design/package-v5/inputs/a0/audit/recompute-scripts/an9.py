import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
from an import *
def pt(d,allr):
    ps=[p for (dd,p) in D if dd==d]
    return {t:S.mean((len(D[(d,p)][t]['rows']) if allr else len(okrows(D[(d,p)][t]))) for p in ps) for t in TASKS}
for allr in (True,False):
    h=pt('h',allr)
    for o in ('ps','k0','ca','a1'):
        x=pt(o,allr)
        print('allrows' if allr else 'okonly','H/%s geomean %.3f totals %.3f'%(o,math.exp(S.mean(math.log(h[t]/x[t]) for t in TASKS)),sum(h.values())/sum(x.values())))
