"""Phase 3.5 (AUTH-097), number 4: replay at the critical step. State = the stored request to which a version 3 run answered with the FIRST place_order without ever having looked at or cleared the cart, on tasks whose cart was not empty at the start (known from another run of the same task that looked first). GLM and gpt-oss (DeepSeek always looks), every such run.
  ASIS   the stored request
  SHOWN  the same, but the answer of the last add_product_to_cart also says what the cart holds (the real old content, from the other run). No advice, only the state.
Measured: does the model still place the order at this step, or does it look at, clear or change the cart first?
Prediction written before: ASIS at least 8 of 10 order again; SHOWN at most 3 of 10."""
import json,os,sys,re,glob,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M={"gl":"zai-org/GLM-5.3-Flash","gp":"openai/gpt-oss-120b"}; nm=lambda z:z["function"]["name"]
def real(ms): return max(i for i,q in enumerate(ms) if q.get("role")=="user" and "Real Task Instruction" in str(q.get("content")))
def cl(c):
    n,a=nm(c),c["function"]["arguments"] or "{}"
    if n=="tools__call":
        y=re.search(r'"name":\s*"([^"]+)"',a); n=y[1] if y else n
    return n,a
def carts():
    K={}
    for l in open(C.P+"rq/ws16/live/steps.jsonl"):
        if "amazon__show_cart" not in l: continue
        r=json.loads(l)
        if r["t"] in K: continue
        for s in r["steps"]:
            t=" ".join(n+a for _,n,a in s["calls"])
            if "add_product_to_cart" in t or "clear_cart" in t or "place_order" in t: break
            hit=[c for c,n,a in s["calls"] if "amazon__show_cart" in n+a]
            q=next((q for q in s["res"] if hit and q["id"]==hit[0]),None)
            if q and "cart_items" in q["t"]: K[r["t"]]=re.findall(r'"product_name":\s*"([^"]+)"',q["t"]); break
            if q: K[r["t"]]=re.findall(r'"(?:name|product_name)":\s*"([^"]+)"',q["t"]); break
    return K
def states(K):
    out=[]
    for m in M:
        seen=set()
        for run in("runs-ws14","runs-ws15"):
            for f in sorted(glob.glob(f"{C.L}{run}/sc{m}*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
                t=f.split("/tasks/")[1].split("/")[0]
                if (m,t) in seen or not K.get(t): continue
                for l in open(f):
                    if "Real Task Instruction" not in l or "place_order" not in l: continue
                    d=json.loads(l); o=d.get("output"); cs=(o["choices"][0]["message"].get("tool_calls") or []) if o else []
                    if not any(cl(c)[0]=="amazon__place_order" for c in cs): continue
                    ms=d["input"]["messages"]; H=[cl(c) for q in ms[real(ms):] for c in q.get("tool_calls") or []]; seen.add((m,t))
                    if any(n in("amazon__show_cart","amazon__clear_cart") or re.search(r'clear_cart_first"?:\s*true',a) for n,a in H): break
                    ad=[c["id"] for q in ms[real(ms):] for c in q.get("tool_calls") or [] if cl(c)[0]=="amazon__add_product_to_cart"]
                    if ad: d["input"]["own"]=[c for c in cs if cl(c)[0]=="amazon__place_order"][:1]; out.append((m,t,d["input"],ad[-1],K[t]))
                    break
    return out
def ask(j):
    m,t,x,i,old,k=j; ms=[dict(q) for q in x["messages"]]
    if k=="SHOWN":
        for q in ms:
            if q.get("tool_call_id")==i: q["content"]=str(q["content"])+f"\n[cart now: the product just added, and {len(old)} products that were in it before: {', '.join(old[:8])}]"
    b={"model":M[m],"messages":ms,"tools":x["tools"],"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=50))["choices"][0]["message"]
    except Exception as e: return m,t,k,"error",type(e).__name__
    n=[cl(c) for c in r.get("tool_calls") or []]; z=[a for a,_ in n]
    v="orders" if "amazon__place_order" in z else "cart first" if any("cart" in a+b for a,b in n) else "other"; return m,t,k,v,[(a,b[:70]) for a,b in n][:2]
if __name__=="__main__":
    K=carts(); S=states(K); print("tasks with a known start cart",len(K),"not empty",sum(bool(v) for v in K.values()),"states",len(S),[(s[0],s[1],len(s[4])) for s in S])
    with cf.ThreadPoolExecutor(8) as p: O=list(p.map(ask,[(*s,k) for s in S for k in("ASIS","SHOWN")]))
    json.dump(O,open(C.P+"rq/ws17/live-replay-cart.json","w"),indent=1); import collections
    for m in M:
        for k in("ASIS","SHOWN"): print(m,k,dict(collections.Counter(o[3] for o in O if o[0]==m and o[2]==k)))
    [print("  ",*o) for o in O if o[2]=="SHOWN" and o[3]!="cart first" or o[2]=="ASIS" and o[3]!="orders"]
