"""Phase 3.5 (AUTH-099): orders placed without having looked at the cart: how often, solved or not, and what else the failed runs of version 3 show. Offline."""
import json,sys,re,collections
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_effects as F
cov={(a,b):g for a,b,g,_ in json.load(open(C.P+"rq/ws17/cover.json"))}; A=collections.Counter(); out=[]
for l in open(C.P+"rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if not r["steps"]: continue
    Q=[F.un(n,a) for s in r["steps"] for _,n,a in s["calls"]]; i=next((i for i,q in enumerate(Q) if q[0]=="amazon__place_order"),None)
    if i is None: continue
    look=any(q[0] in("amazon__show_cart","amazon__clear_cart") or re.search(r'clear_cart_first"?:\s*true',q[1]) or "amazon__show_cart" in q[1] for q in Q[:i]); A["looked" if look else "not looked","solved" if r["ok"] else "failed"]+=1; A[r["arm"],"looked" if look else "not looked","solved" if r["ok"] else "failed"]+=1
    out.append([r["src"],r["m"],r["arm"],r["t"],"looked" if look else "not looked","solved" if r["ok"] else "failed"])
json.dump(out,open(C.P+"rq/ws17/cartlook.json","w"))
for k,v in sorted(A.items(),key=str): print(*k,v)
print("version 3, not looked, failed:")
g=collections.Counter()
for s,m,arm,t,w,ok in out:
    if arm=="v3" and w=="not looked" and ok=="failed":
        e=C.ev.get((s,m,t)); tr=" ".join(f["trace"] for f in e["failures"]) if e else ""; ordr=bool(re.search(r"product|order|Order",tr)); g[m,cov.get((m,t)),"checker speaks of the order" if ordr else "other check"]+=1
for k,v in sorted(g.items(),key=str): print("  ",*k,v)
