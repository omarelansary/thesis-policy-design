import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/estimand'); sys.dont_write_bytecode=True
from lib import *
D=load_csv()
for a in ('ps','ca','k0'):
    for pp in ((1,),(1,2)):
        xs=[D[('d5','ds_scads',a,p)] for p in pp if ('d5','ds_scads',a,p) in D]; ys=[D[('d5','ds_scads','a1',p)] for p in pp]
        ts=set.intersection(*[set(d) for d in xs+ys])
        print(a,pp,round(sum(sum(d[t]['bill'] for d in xs)/len(xs) for t in ts)/sum(sum(d[t]['bill'] for d in ys)/len(ys) for t in ts),3))
