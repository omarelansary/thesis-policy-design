import sys,re,json,collections,pickle,statistics as st
sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35')
from B_lib import *
G=pickle.load(open('/tmp/claude-1000/s/381466899023/scratchpad/B_G.pkl','rb'))
tasks=sorted({k[2] for k in D})
for arm,lab in ((OFF,'OFF'),(ON,'ON')):
  print('=========',lab)
  for m in ['ds','gl','gp']:
    Q=[];nruns=0;nq0=0;usedcat=collections.Counter();firstS=[];par=[];exact=0;small=0;prec=[];qwords=[]
    ncalls_after=0
    for t in tasks:
        x,d,ev,q,pol=load(m,arm,t); g=G[(m,arm,t)]
        sq=[s for qq in q for s in qq['searches']]
        nruns+=1
        used=set(g['used'])
        for s in sq:
            Q.append(s['query']); qwords.append(len(s['query'].split()))
            if '__' in s['query'] or re.fullmatch(r'[a-z_]+',s['query'].strip()): exact+=1
            if len(s['returned'])<=1: small+=1
            if s['returned']: prec.append(len([r for r in s['returned'] if r in used])/len(s['returned']))
        # first search step
        st_=[e['step'] for e in ev if e['type']=='call' and e.get('route')=='search']
        if st_: firstS.append(min(st_))
        # parallel searches per step
        c=collections.Counter(st_); par+=list(c.values())
        for u in used:
            if u in g['ret']: usedcat['after search']+=1
            elif u in g['declared']: usedcat['declared']+=1
            elif u in g['shown']: usedcat['shown elsewhere']+=1
            else: usedcat['by name, never shown']+=1
    print(m,'queries/run %.2f'%(len(Q)/nruns),'words/query %.1f'%st.mean(qwords) if qwords else '','| exact-name-like %.0f%%'%(100*exact/max(1,len(Q))),'| queries returning <=1: %.0f%%'%(100*small/max(1,len(Q))),'| mean share of returned tools later used %.2f'%(st.mean(prec) if prec else 0),'| mean first-search step %.1f'%(st.mean(firstS) if firstS else 0),'| searches per search-step %.2f'%(st.mean(par) if par else 0),'| used-tool origin',dict(usedcat))
