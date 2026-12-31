import sys,re,json,collections,pickle
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_digest import *
G={}
for k in D:
    G[k]=digest(*k)
    g=G[k]; g.pop('bl'); g.pop('q')
pickle.dump(G,open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','wb'))
print(len(G))
