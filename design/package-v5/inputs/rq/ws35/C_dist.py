import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
import json,collections,statistics as S
from C_pair import *
print("tasks overlap 30/108:",len({k[1] for k in P["30"][0]}&{k[1] for k in P["108"][0]}))
for k,(a,b) in P.items():
  for m in ("ds","gl","gp","all"):
    ks=[x for x in a if (m=="all" or x[0]==m)]
    d=sorted([(b[x][0]["bill"]-a[x][0]["bill"],x[1],x[0]) for x in ks])
    tot=sum(v[0] for v in d)
    cheaper=sum(1 for v in d if v[0]<0)
    pct=[b[x][0]["bill"]/a[x][0]["bill"]-1 for x in ks]
    top=sum(v[0] for v in d[:5]); bot=sum(v[0] for v in d[-5:])
    # excluding 5 largest savings
    print(k,m,"n",len(ks),"total diff %.0f"%tot,"cheaper %d dearer %d"%(cheaper,len(ks)-cheaper),"median diff %.1f"%S.median([v[0] for v in d]),"median %% %.0f"%(100*S.median(pct)),"top5 savings %.0f (%.0f%%), top5 increases %.0f"%(top,100*top/tot,bot),"total w/o top5 %.0f"%(tot-top))
    if m!="all": print("   top3 savings",[(round(v[0],1),v[1]) for v in d[:3]],"top3 incr",[(round(v[0],1),v[1]) for v in d[-3:]])
# step vs lean 30
a,b=P["30"]
for m in ("ds","gl","gp"):
  ks=[x for x in L if x[0]==m]
  for kind in ("first","later","all"):
    kk=[x for x in ks if kind=="all" or (x[1].endswith("_1")==(kind=="first"))]
    f=lambda d,i:sum((d[x][0]["bill"] if i is None else d[x][0]["parts"][i]) for x in kk)/len(kk)
    print("lean vs step",m,kind,len(kk),"lean %.1f step %.1f"%(f(L,None),f(b,None)),"parts d(step-lean)",[round(f(b,i)-f(L,i),1) for i in range(6)],"req %.1f->%.1f"%(sum(L[x][0]["requests"] for x in kk)/len(kk),sum(b[x][0]["requests"] for x in kk)/len(kk)),"solved lean %d step %d v5p %d"%(sum(L[x][0]["solved"] for x in kk),sum(b[x][0]["solved"] for x in kk),sum(a[x][0]["solved"] for x in kk)),"lean vs v5p bill %.1f"%(f(a,None)))
