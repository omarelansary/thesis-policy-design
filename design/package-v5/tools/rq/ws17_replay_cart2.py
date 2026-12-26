"""Phase 3.5 (AUTH-097), number 4, second replay: the same 16 states, the state shown at the moment of the action. The model's own first place_order is answered without being run:
  PREVIEW  "Not run yet. This order would contain: <new product and the old ones>. Call it again to order exactly this."
Measured: orders the same again, or looks at / clears / changes the cart.
(A first run with made-up address and card numbers, 9 of 16, was thrown away: some answers were about those numbers. This one uses the model's own order.)
Prediction written before the first run: at least 10 of 16 change the cart first (the information arrives alone and at the right time)."""
import json,sys,re,collections,concurrent.futures as cf,urllib.request
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_replay_cart as R
def new(x,i):
    for q in x["messages"]:
        for c in q.get("tool_calls") or []:
            if c["id"]==i: y=re.search(r'"product_id":\s*(\d+)',c["function"]["arguments"]); return y[1] if y else "?"
def ask(j):
    m,t,x,i,old=j; tl="amazon__place_order"; c={"id":"call_prev1","type":"function","function":x["own"][0]["function"]}
    ms=x["messages"]+[{"role":"assistant","content":None,"tool_calls":[c]},{"role":"tool","tool_call_id":"call_prev1","content":f"Not run yet. This order would contain {len(old)+1} products: product {new(x,i)}, {', '.join(old[:8])}. Call it again to order exactly this."}]
    b={"model":R.M[m],"messages":ms,"tools":x["tools"],"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+R.KEY,"Content-Type":"application/json"}),timeout=50))["choices"][0]["message"]
    except Exception as e: return m,t,"error",type(e).__name__
    n=[R.cl(c) for c in r.get("tool_calls") or []]; z=[a for a,_ in n]; v="orders" if tl in z else "cart first" if any("cart" in a+b for a,b in n) else "other"
    return m,t,v,[(a,b[:80]) for a,b in n][:2],(r.get("reasoning_content") or r.get("content") or "")[-160:].replace("\n"," ")
S=R.states(R.carts())
with cf.ThreadPoolExecutor(8) as p: O=list(p.map(ask,S))
json.dump(O,open(C.P+"rq/ws17/live-replay-cart2.json","w"),indent=1)
for m in R.M: print(m,dict(collections.Counter(o[2] for o in O if o[0]==m)))
[print("  ",*o) for o in O]
