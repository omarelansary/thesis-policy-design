import sys,pickle,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
# needed: non-core tools used in >=50% of solved runs of that task (6 runs max)
need={}
for t in tasks:
    sol=[G[k] for k in G if k[2]==t and G[k]['x']['solved']]
    c=collections.Counter()
    for g in sol:
        for u in g['used']: c[u]+=1
    need[t]={u for u,n in c.items() if n>=max(1,len(sol)/2)}
out=collections.defaultdict(list)
for m in ['ds','gl','gp']:
    rows=[]
    for t in tasks:
        g=G[(m,ON,t)]
        N=need[t]; dec=set(g['declared_list'])
        miss=N-dec
        rows.append((t,len(N),len(miss),g['x']['solved'],g['x']['counts']['searches'],g['x']['counts'].get('asked by name',0)))
    n=len(rows)
    full=[r for r in rows if r[2]==0]; part=[r for r in rows if r[2]>0]
    print(m,'ON tasks: complete list',len(full),'solved',sum(r[3] for r in full),'| incomplete',len(part),'solved',sum(r[3] for r in part),
      '| avg searches complete %.2f incomplete %.2f'%(sum(r[4] for r in full)/max(1,len(full)),sum(r[4] for r in part)/max(1,len(part))),
      '| avg asked-by-name complete %.2f incomplete %.2f'%(sum(r[5] for r in full)/max(1,len(full)),sum(r[5] for r in part)/max(1,len(part))))
    # first vs later
    for lab,f in (('first',lambda t:t.endswith('_1')),('later',lambda t:not t.endswith('_1'))):
        rr=[r for r in rows if f(r[0])]
        print('   ',lab,'n',len(rr),'incomplete',sum(1 for r in rr if r[2]>0),'solved of incomplete',sum(r[3] for r in rr if r[2]>0),'/ complete solved',sum(r[3] for r in rr if r[2]==0),'/',sum(1 for r in rr if r[2]==0))
    # unnecessary: declared but unused fraction
    ex=[len(set(G[(m,ON,t)]['declared_list'])-set(G[(m,ON,t)]['used'])-{c for c in G[(m,ON,t)]['declared_list'] if CORE(c)}) for t in tasks]
    dl=[len(G[(m,ON,t)]['declared_list']) for t in tasks]
    print('   declared avg %.1f, declared-but-unused avg %.1f'%(sum(dl)/len(dl),sum(ex)/len(ex)))
