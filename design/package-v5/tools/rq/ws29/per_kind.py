import sys; sys.path.insert(0,'/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq/ws29')
from bill_parts import D
A=['m5_rabk','m6_tool','ca','ca_early','a1_execsearch']
import collections
for m in('ds','gl','gp'):
  T=sorted(D[m,'m6_tool']); ks=sorted({t.split('_')[0] for t in T}); print('\n',m,'per kind: solved/bill   ',A)
  for k in ks:
    print(k,' '.join(f"{sum(D[m,a][t]['solved'] for t in T if t.startswith(k))}/{sum(D[m,a][t]['bill'] for t in T if t.startswith(k))/3e3:6.0f}" for a in A))
  # best single choice between m6 and ca per task / per kind (hindsight), solved first then bill
  for pair in(('m6_tool','ca'),('m6_tool','a1_execsearch'),('m6_tool','m5_rabk')):
    o=[min((not D[m,a][t]['solved'],D[m,a][t]['bill']) for a in pair) for t in T]; k_=0;kb=0
    for k in ks:
      z=min(((-sum(D[m,a][t]['solved'] for t in T if t.startswith(k)),sum(D[m,a][t]['bill'] for t in T if t.startswith(k))) for a in pair)); k_-=z[0]; kb+=z[1]
    print(pair,'hindsight per task',30-sum(x[0] for x in o),round(sum(x[1] for x in o)/3e4,1),' per kind',k_,round(kb/3e4,1))
  tot=sum(D[m,'m6_tool'][t]['bill'] for t in T); fl=[t for t in T if not D[m,'m6_tool'][t]['solved']]; v=sorted((D[m,'m6_tool'][t]['bill'] for t in T),reverse=True)
  print('failed tasks share of m6 bill',round(100*sum(D[m,'m6_tool'][t]['bill'] for t in fl)/tot),'%', 'top 5 tasks share',round(100*sum(v[:5])/tot),'%')
