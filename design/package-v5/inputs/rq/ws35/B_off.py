import sys,pickle,collections,json
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
for m in ['gl','gp','ds']:
    print('=====',m)
    for t in tasks:
        a,b=D[(m,ON,t)]['solved'],D[(m,OFF,t)]['solved']
        if a==b: continue
        win,lose=(ON,OFF) if a else (OFF,ON)
        gw,gl_=G[(m,win,t)],G[(m,lose,t)]
        # needed = tools used by winner and by at least 50% of ALL solved runs for this task (other models/arms)
        sol=[G[k] for k in G if k[2]==t and G[k]['x']['solved']]
        cnt=collections.Counter(u for g in sol for u in g['used'])
        N=[u for u in gw['used'] if cnt[u]>=0.5*len(sol)]
        miss=[u for u in N if u not in gl_['used']]
        notret=[u for u in miss if u not in gl_['ret'] and u not in gl_['shown'] and u not in gl_['declared']]
        retun=[u for u in miss if u not in notret]
        print(('ONLYON ' if a else 'ONLYOFF'),t,'N=%d miss=%d | never-shown %s | shown-but-unused %s'%(len(N),len(miss),[u.split('__')[1] for u in notret],[u.split('__')[1] for u in retun]))
