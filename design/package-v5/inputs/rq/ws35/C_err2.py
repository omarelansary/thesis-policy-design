import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view3 import *
a,b=P["108"]
for m in ("gl","ds","gp"):
  for nm,d in (("v5p",a),("v6",b)):
    cls=collections.Counter(); per=[]
    for x,rs in d.items():
        if x[0]!=m: continue
        r=rs[0]; es=ev(r); calls={}
        for e in es:
            if e["type"]=="call": calls[e["step"]]=e
        ne=0
        for e in es:
            if e["type"]=="result" and e.get("error"):
                c=calls.get(e["step"],{}); ne+=1
                cls[(c.get("name"),c.get("route"),bool(c.get("error_text")))]+=1
        per.append((ne,r["bill"],r["requests"],r["solved"],x[1]))
    with_=[p for p in per if p[0]>0]; wo=[p for p in per if p[0]==0]
    av=lambda L,i:sum(p[i] for p in L)/max(1,len(L))
    print(m,nm,"errors/task %.2f"%av(per,0),"tasks with err %d: bill %.1f req %.1f solved %d/%d | without %d: bill %.1f req %.1f solved %d/%d"%(len(with_),av(with_,1),av(with_,2),sum(p[3] for p in with_),len(with_),len(wo),av(wo,1),av(wo,2),sum(p[3] for p in wo),len(wo)),dict(cls.most_common(6)))
