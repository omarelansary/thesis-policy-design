"""Phase 3.5: four families measured on ALL stored runs (every model and version), solved runs as control, two halves. Offline.
  cart     bought something without ever looking at the cart or clearing it   (tasks in which an order is placed)
  side     a call that reads for the agent but changes the user's data: download_attachment, download of receipts, create_directory while the solved runs of the task never do it
  serial   calls per step; runs that end at the step limit; changes of the same kind sent one by one
  head     answer = a number or name computed from a long list: items read, solved or not"""
import json,collections,sys,re,statistics as st
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
R=[r for r in map(json.loads,open(C.P+"rq/ws16/live/steps.jsonl")) if r["dec"] is not None and r["steps"]]
pc=lambda a,b: f"{a}/{b}={a/b:.0%}" if b else "-"
cart=collections.defaultdict(lambda:[0,0]); side=collections.defaultdict(lambda:[0,0]); par=collections.defaultdict(list); cap=collections.defaultdict(lambda:[0,0,0]); ser=collections.defaultdict(list); sidetools=collections.Counter(); ordres=collections.Counter()
SOL=collections.defaultdict(set)
for r in R:
    if r["ok"]:
        for _,n,a,_,b in C.calls(r):
            if not b: SOL[r["t"]].add(C.opened(n,a))
for r in R:
    L=list(C.calls(r)); h=C.half(r["t"]); m=r["m"]; ok=[n for _,n,a,_,b in L if not b]; a1={n for n in ok}
    if "amazon__place_order" in a1:
        look="amazon__show_cart" in a1 or any(n=="amazon__clear_cart" for n in ok) or any('"clear_cart_first": true' in a for _,n,a,_,b in L if n=="amazon__add_product_to_cart"); k=(h,m,"looked or cleared" if look else "did not look"); cart[k][0]+=1; cart[k][1]+=r["ok"]
    d=[C.opened(n,a) for _,n,a,_,b in L if not b and re.search("download_attachment|download_order_receipt|download_prime|download_",n) and "song" not in n and "album" not in n and "playlist" not in n]
    if d or any("download" in x for x in SOL[r["t"]]):
        pass
    if d and not any("download" in x and "song" not in x for x in SOL[r["t"]]): side[h,m,"downloaded, solved runs never do"][0]+=1; side[h,m,"downloaded, solved runs never do"][1]+=r["ok"]; sidetools.update(set(d))
    n=[len(s["calls"]) for s in r["steps"] if s["calls"]]; par[m]+=n; c=cap[m,r["arm"]]; c[0]+=1; c[1]+=len(r["steps"])>=48 and not r["ok"]
    w=collections.Counter(x for _,x,a,_,b in L if "__" in x and not re.search(r"__(show|search|login)|supervisor|tools__",x)); c[2]+=len(r["steps"])>=48 and not r["ok"] and bool(w) and max(w.values())>=10
print("CART (runs, solved)"); [print("  ",k,pc(cart[k][1],cart[k][0])) for k in sorted(cart)]
print("SIDE EFFECT"); [print("  ",k,"n",side[k][0],"solved",side[k][1]) for k in sorted(side)]; print("  ",sidetools)
print("CALLS PER STEP"); [print("  ",m,"mean",round(st.mean(v),2),"steps with 2+:",f"{sum(x>1 for x in v)/len(v):.0%}","max",max(v)) for m,v in par.items()]
print("STEP LIMIT AND FAILED: runs, at the limit, of these 10+ changes of one kind"); [print("  ",k,cap[k]) for k in sorted(cap)]
import ast
D=json.load(open(C.P+"rq/ws16/live/defs.json")); print(json.dumps(D["amazon__add_product_to_cart"]["function"])[:900]); print(D["amazon__place_order"]["function"]["description"],"|",D.get("gmail__download_attachment",{}).get("function",{}).get("description")); print(json.dumps(D["phone__create_alarm"]["function"]["parameters"]["properties"].get("repeat_days")))
z=[(n,t[:300]) for r in R[:900] for _,n,a,t,b in C.calls(r) if n in("amazon__add_product_to_cart","amazon__place_order","gmail__download_attachment") and not b]; seen=set(); [ (print(n,"=>",t), seen.add(n)) for n,t in z if n not in seen]
