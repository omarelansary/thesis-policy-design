import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view3 import *
core=lambda n:n.startswith("supervisor__") or n.endswith("__login") or n.startswith("tools__")
def info(r):
    pl=pol(r); es=ev(r)
    dec=set(); hit=False
    for p in pl:
        if p["kind"]=="exposure": dec|=set(p["declared"])
        if p["kind"]=="memory" and p["hit"]: dec|=set(p["tools"] or []); hit=True
    used=collections.Counter()
    for e in es:
        if e["type"]=="call" and e.get("inner") and e["inner"]!="tools__program": used[e["inner"]]+=1
        if e["type"]=="program":
            for n,h in e["calls"]:
                if h=="ok": used[n]+=1
    used={n for n in used if not core(n)}
    return dec,used,hit
res=[]
for k,(a,b) in P.items():
  for x in sorted(a):
    da,ua,ha=info(a[x][0]); db,ub,hb=info(b[x][0])
    res.append((k,x,da,ua,ha,db,ub,hb))
for k in ("108","30"):
  for m in ("ds","gl","gp"):
    R=[r for r in res if r[0]==k and r[1][0]==m]
    n=len(R)
    f5=sum(1 for r in R if r[3]-r[2]); f6=sum(1 for r in R if r[6]-r[5])
    # needed (used by v5p and by v6 ...) tool missing from v6 declared but present in v5p declared, and used by v5p
    lost=[r for r in R if (r[2]&r[3])-r[5]]
    gained=[r for r in R if (r[5]&r[6])-r[2]]
    # same restricted to tasks where v6 prediction (not reuse) ,i.e. not hb
    lostP=[r for r in lost if not r[7]]
    print(k,m,n,"tasks using a tool not in own list: v5p %d v6 %d"%(f5,f6),"| tool in v5p list & used by v5p but not in v6 list: %d (of which v6 not reuse %d), reverse: %d"%(len(lost),len(lostP),len(gained)),"| mem hits v5p %d v6 %d"%(sum(r[4] for r in R),sum(r[7] for r in R)))
import pickle; pickle.dump(res,open("/tmp/claude-1000/s/381466899023/scratchpad/C_miss.pkl","wb"))
print("LOST detail")
for r in res:
    lost=(r[2]&r[3])-r[5]
    if lost and not r[7]:
        a,b=P[r[0]]; print(r[0],r[1],sorted(x.replace("__",".") for x in lost),"v5p solved",a[r[1]][0]["solved"],"v6 solved",b[r[1]][0]["solved"],"v6 used it anyway?",bool(lost&r[6]), "v6 searched",b[r[1]][0]["counts"].get("searches"))
