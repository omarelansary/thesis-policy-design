import sys,pickle,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
for thr in (0.5,0.8):
    need={}
    for t in tasks:
        sol=[G[k] for k in G if k[2]==t and G[k]['x']['solved']]
        c=collections.Counter(u for g in sol for u in g['used'])
        need[t]={u for u,n in c.items() if n>=max(1,thr*len(sol))}
    print('=== threshold',thr)
    for m in ['ds','gl','gp']:
        R_=collections.Counter(); S=collections.Counter()
        acts=collections.Counter()
        for t in tasks:
            g=G[(m,ON,t)]; dec=set(g['declared_list']); miss=need[t]-dec
            key='complete' if not miss else 'incomplete'
            R_[key]+=1; S[key]+=g['x']['solved']
            for u in miss:
                if u in g['used']:
                    how='used after search' if u in g['ret'] else ('used, shown in text' if u in g['shown'] else 'used by name, never shown')
                else: how='not used'
                acts[(how, g['x']['solved'])]+=1
        print(m,{k:(S[k],R_[k]) for k in R_}, dict(sorted(acts.items(),key=lambda a:str(a))))
