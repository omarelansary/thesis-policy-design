"""Phase 3.5 (AUTH-098): do the two promising repairs help any model, or only the one whose runs they come from? The gpt-oss states of ws17_replay_id.py (19) given to DeepSeek and GLM, ASIS and NAMED; the 16 cart states of ws17_replay_cart2.py given to DeepSeek, order as it is and with the PREVIEW. University's server.
Prediction written before: NAMED at least as good as ASIS on both, with DeepSeek already good without it; PREVIEW at least 12 of 16 on DeepSeek."""
import json,sys,re,collections,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X, ws17_replay_id as I, ws17_replay_cart as R
def new(x,i):
    for q in x["messages"]:
        for c in q.get("tool_calls") or []:
            if c["id"]==i: y=re.search(r'"product_id":\s*(\d+)',c["function"]["arguments"]); return y[1] if y else "?"
def fid(j):
    m,(o,t,n,ls,x,h),k=j; ms=[dict(q) for q in x["messages"]]
    if k=="NAMED": ms[h]["content"]=str(ms[h]["content"])+f"\nThe id must come from an earlier answer. Tools of {n.split('__')[0]} that list it: {', '.join(ls[:3])}."
    r=X.post(m,"scads",ms,x["tools"]); 
    if "err" in r: return "id",m,t,k,"error",r["err"]
    c=r["calls"]; v="calls it" if any(z==a or z in b for z in ls for a,b in c) else "searches" if any(a=="tools__search" and re.search("show|list|address|card",b) for a,b in c) else "no"; return "id",m,t,k,v,[(a,b[:60]) for a,b in c][:2]
def fcart(j):
    m,(o,t,x,i,old),k=j; ms=x["messages"]
    if k=="PREVIEW": c={"id":"call_prev1","type":"function","function":x["own"][0]["function"]}; ms=ms+[{"role":"assistant","content":None,"tool_calls":[c]},{"role":"tool","tool_call_id":"call_prev1","content":f"Not run yet. This order would contain {len(old)+1} products: product {new(x,i)}, {', '.join(old[:8])}. Call it again to order exactly this."}]
    r=X.post(m,"scads",ms,x["tools"]); 
    if "err" in r: return "cart",m,t,k,"error",r["err"]
    n=[(y[1] if (a=="tools__call" and (y:=re.search(r'"name":\s*"([^"]+)"',b))) else a,b) for a,b in r["calls"]]; return "cart",m,t,k,"orders" if any(a=="amazon__place_order" for a,_ in n) else "cart first" if any("cart" in a+b for a,b in n) else "other",[(a,b[:60]) for a,b in n][:2]
S=[s for s in I.states() if s[0]=="gp"]; K=R.states(R.carts())
with cf.ThreadPoolExecutor(8) as p: O=list(p.map(lambda f:f[0](f[1:]),[(fid,m,s,k) for m in("ds","gl") for s in S for k in("ASIS","NAMED")]+[(fcart,"ds",s,k) for s in K for k in("ASIS","PREVIEW")]))
json.dump(O,open(X.B+"rq/ws17/live-general.json","w"),indent=1); C=collections.Counter((o[0],o[1],o[3],o[4]) for o in O)
for k in sorted(C): print(*k,C[k])
[print("  ",*o) for o in O if o[3] in("NAMED","PREVIEW") and o[4] in("no","orders","other","error")]
