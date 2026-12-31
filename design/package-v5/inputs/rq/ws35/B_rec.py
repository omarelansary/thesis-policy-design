import sys,pickle,collections,statistics as st
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
for thr in (0.8,0.5):
    need={}
    for t in tasks:
        sol=[G[k] for k in G if k[2]==t and G[k]['x']['solved']]
        c=collections.Counter(u for g in sol for u in g['used'])
        need[t]={u for u,n in c.items() if n>=max(1,thr*len(sol))}
    print('thr',thr,'mean |needed| %.1f'%st.mean(len(v) for v in need.values()))
    for m in ['ds','gl','gp']:
        for lab,f in (('first',lambda t:t.endswith('_1')),('later',lambda t:not t.endswith('_1'))):
            T=[t for t in tasks if f(t)]
            rec=[];full=0;prec=[]
            for t in T:
                g=G[(m,ON,t)]; dec={d for d in g['declared_list'] if not CORE(d)}
                N=need[t]
                rec.append(len(N&dec)/max(1,len(N))); full+= N<=dec
                prec.append(len(N&dec)/max(1,len(dec)))
            print(' ',m,lab,'n=%d complete list %d (%.0f%%), mean recall %.2f, mean precision %.2f'%(len(T),full,100*full/len(T),st.mean(rec),st.mean(prec)))
