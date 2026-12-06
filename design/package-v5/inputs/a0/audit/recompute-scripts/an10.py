import sys; sys.path.insert(0,'/tmp/claude-1000/s/323883559803/scratchpad/recomp')
import load,statistics as S
for p,tags in ((1,['h1-ds-h-c0','h1-ds-h-c1','h1-ds-h-c1-r2','h1-ds-h-c2']),(2,['h2-ds-h-c0','h2-ds-h-c1','h2-ds-h-c2'])):
    dn=nd=0; ncs=[]
    res,_=load.load('h',p)
    for t in tags:
        for k,v in load.stats(t)['tasks'].items():
            if res[k]['tag']!=t: continue
            dn+=v['declared_needed']; nd+=v['needed']; ncs.append(v['declared_non_core'])
    print(p,'needed share pooled %.3f'%(dn/nd),'mean declared non core %.3f'%S.mean(ncs),len(ncs))
