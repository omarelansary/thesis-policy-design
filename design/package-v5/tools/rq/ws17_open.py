"""Phase 3.5, open questions, all offline.
  search  does a text search return rows that were created for the task (the newest ones)? full logs, every model and version
  cart    is looking at the cart tied to having show_cart in view?
  ids     listing tool of the same app in view but not run: what did the agent write
  head    gpt-oss, number as answer, same task: longest list read, right or wrong"""
import json,collections,sys,re,glob,multiprocessing
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_pages as P
def lists(f):
    last=None
    for l in open(f):
        if "Real Task Instruction" in l: last=l
    if not last: return []
    ms=json.loads(last)["input"]["messages"]; i=max(i for i,q in enumerate(ms) if q.get("role")=="user" and "Real Task Instruction" in str(q.get("content"))); pend={}; out=[]
    for q in ms[i:]:
        for c in q.get("tool_calls") or []:
            n,a=c["function"]["name"],c["function"]["arguments"] or "{}"
            try: a=json.loads(a)
            except Exception: a={}
            if n=="tools__call": n=a.get("name"); a=a.get("arguments") or {}
            pend[c["id"]]=(n,a if isinstance(a,dict) else {})
        if q.get("role")=="tool":
            n,a=pend.get(q.get("tool_call_id"),(None,{}))
            if n in P.D and "page_limit" in P.D[n]["parameters"].get("properties",{}):
                try: r=json.loads(q["content"])
                except Exception: continue
                if isinstance(r,list) and r and isinstance(r[0],dict): out.append((n,a,r))
    return out
def job(f):
    d=f.split("/experiments/")[0].split("/")[-1]; t=f.split("/tasks/")[1].split("/")[0]; o=[]
    for n,a,r in lists(f):
        idk=[k for k in r[0] if k.endswith("_id")][:1]
        if idk: o.append((n,{k:v for k,v in a.items() if k!="access_token"},[(x.get(idk[0]),str(x.get("created_at"))[:16]) for x in r]))
    return d[2:4],t,o
if __name__=="__main__":
    F=[f for run in("runs-ws14","runs-ws15") for f in glob.glob(f"{C.L}{run}/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
    with multiprocessing.Pool(4) as p: R=p.map(job,F,chunksize=8)
    new=collections.defaultdict(set); W=collections.defaultdict(lambda:[0,0,0]); ORD=collections.defaultdict(lambda:[0,0])
    for m,t,o in R:
        for n,a,r in o:
            if not a.get("query"): new[t,n]|={i for i,c in r if isinstance(i,int)}
    print("SEARCH, task 60d0b5b"); 
    for m,t,o in R:
        if t.startswith("60d0b5b"):
            for n,a,r in o:
                if "sent_payment" in n: W[t,"with query" if a.get("query") else "without"][0]+=1; W[t,"with query" if a.get("query") else "without"][1]+=any(i==6097 for i,_ in r); W[t,"with query" if a.get("query") else "without"][2]=max(W[t,"with query" if a.get("query") else "without"][2],int(a.get("page_index") or 0))
    for k in sorted(W): print("  ",k,"calls",W[k][0],"newest request in the answer",W[k][1],"highest page",W[k][2])
    for m,t,o in R:
        for n,a,r in o:
            if len(r)>=4 and "created_at" and all(c!="None" for _,c in r) and not a.get("sort_by"):
                k=("with query" if a.get("query") else "without",n.split("__")[1]); s=[c for _,c in r]; ORD[k][0]+=1; ORD[k][1]+=s==sorted(s,reverse=True)
    print("ORDER: lists of 4+ rows without sort_by, newest first"); [print("  ",k,ORD[k][1],"of",ORD[k][0]) for k in sorted(ORD) if ORD[k][0]>=25]
    # cart
    K=collections.defaultdict(lambda:[0,0])
    for r in map(json.loads,open(C.P+"rq/ws16/live/steps.jsonl")):
        if r["dec"] is None or not r["steps"]: continue
        L=[(C.opened(n,a),a) for _,n,a,_,b in C.calls(r) if not b]
        if not any(n=="amazon__place_order" for n,_ in L): continue
        kn=set(r["dec"]).union(*[q.get("shown") or [] for s in r["steps"] for q in s["res"]]); lo=any(n in("amazon__show_cart","amazon__clear_cart") or n=="amazon__add_product_to_cart" and re.search(r'clear_cart_first"?:\s*true',a) for n,a in L); k=K[r["m"],"show_cart in view" if "amazon__show_cart" in kn else "not in view"]; k[0]+=1; k[1]+=lo
    print("CART"); [print("  ",k,"looked or cleared",v[1],"of",v[0]) for k,v in sorted(K.items())]
    print("IDS in view, not run"); z=0
    for (s,m,t),r in C.S.items():
        ran=set(); known=set(r["dec"]); done=False
        for st in r["steps"]:
            res={q["id"]:q["t"] for q in st["res"]}
            for c,n,a in st["calls"]:
                if n=="tools__call": y=re.search(r'"name":\s*"([^"]+)"',a); n=y[1] if y else "?"
                if not res.get(c,"").startswith("Execution failed"): ran.add(n); continue
                if re.search("does not (exist|belong)",res.get(c,"")) and not done:
                    done=True; app=n.split("__")[0]; w=re.findall(r'"(\w+)_id"',a); f=lambda S:[d for y in w for d in S if re.search(rf"^{app}__(show|search)_(\w+_)?{y}(s|es)?$",d)]
                    if f(known) and not f(ran): print("  ",m,t,r["ok"],n,"in start list" if set(f(known))&set(r["dec"]) else "found by search",f(known)[:2],"|",(st["why"] or st["text"])[-260:].replace("\n"," "))
            for q in st["res"]: known.update(q.get("shown") or [])
