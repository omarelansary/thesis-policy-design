import sys,pickle,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
thr=0.8
need={}
for t in tasks:
    sol=[G[k] for k in G if k[2]==t and G[k]['x']['solved']]
    c=collections.Counter(u for g in sol for u in g['used'])
    need[t]={u for u,n in c.items() if n>=max(1,thr*len(sol))}
for m in ['ds','gl','gp']:
    cat=collections.defaultdict(lambda:[0,0]); lst=[]
    for t in tasks:
        g=G[(m,ON,t)]; dec=set(g['declared_list']); miss=need[t]-dec
        if not miss: continue
        ok=[u for u in miss if u in g['used']]
        if len(ok)==len(miss): c='all missing tools used anyway (by name/search)'
        elif ok: c='some missing used, some not'
        else: c='no missing tool used'
        cat[c][0]+=1; cat[c][1]+=g['x']['solved']
        lst.append((t,g['x']['solved'],len(miss),len(ok),g['x']['counts']['searches']))
    print(m,{k:tuple(v) for k,v in cat.items()})
    print('   first-task incomplete:',sum(1 for l in lst if l[0].endswith('_1')),' later:',sum(1 for l in lst if not l[0].endswith('_1')))
    print('   ',[l for l in lst if not l[1]][:20])
