import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
import load
for d in ['h','a1','k0','ps','ca']:
  for p in (1,2):
    if d=='k0' and p==2: continue
    res,dup=load.load(d,p,verbose=True)
    print(d,p,load.tags(d,p),len(res),'dups',dup)
