"""Phase 3.5: fair comparison INSIDE the same task and model: runs with the behaviour against runs without it (only tasks where both occur for that model). All versions. Offline."""
import json,collections,sys,re
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
R=[r for r in map(json.loads,open(C.P+"rq/ws16/live/steps.jsonl")) if r["dec"] is not None and r["steps"]]
def okc(r): return [(C.opened(n,a),a) for _,n,a,_,b in C.calls(r) if not b]
def cart(r):
    L=okc(r)
    if not any(n=="amazon__place_order" for n,_ in L): return None
    return not any(n in("amazon__show_cart","amazon__clear_cart") or n=="amazon__add_product_to_cart" and re.search(r'clear_cart_first"?:\s*true',a) for n,a in L)
def down(r): return any(re.search(r"download_(attachment|order_receipt|prime)",n) for n,_ in okc(r))
def test(name,f,same_model=True):
    G=collections.defaultdict(lambda:[[],[]])
    for r in R:
        v=f(r)
        if v is not None: G[(r["m"],r["t"]) if same_model else r["t"]][0 if v else 1].append(r["ok"])
    for h in("discovery","check"):
        P=[(k,a,b) for k,(a,b) in G.items() if a and b and C.half(k[1] if same_model else k)==h]
        if P: print(name,h,"same model" if same_model else "all models","| tasks",len(P),"| with:",sum(sum(a) for _,a,_ in P),"of",sum(len(a) for _,a,_ in P),"solved | without:",sum(sum(b) for *_,b in P),"of",sum(len(b) for *_,b in P),"| mean share",round(sum(sum(a)/len(a) for _,a,_ in P)/len(P),2),"vs",round(sum(sum(b)/len(b) for *_,b in P)/len(P),2))
for s in(True,False): test("ordered without looking at the cart",cart,s); test("downloaded a file",down,s)
# legitimate downloads: tasks whose solved runs download
print("tasks where a solved run downloads:",len({r["t"] for r in R if r["ok"] and down(r)}),"| tasks with any download",len({r["t"] for r in R if down(r)}))
c=collections.Counter()
for r in R:
    if cart(r) is not None:
        txt=" ".join(t for _,n,a,t,b in C.calls(r) if n=="amazon__place_order" and not b); c[r["m"],"order placed"]+=1
        for i,s in enumerate(r["steps"]):
            if any("place_order" in a or n=="amazon__place_order" for _,n,a in s["calls"]): c[r["m"],"thought about existing cart items before"]+=bool(re.search(r"(already|existing|other|current|empty).{0,40}cart|cart.{0,40}(already|existing|other items|empty)"," ".join(z["why"]+z["text"] for z in r["steps"][:i+1]),re.I)); break
print(dict(c))
# answers that must be computed: answer is a number, by number of items read
H=collections.defaultdict(lambda:[0,0])
for r in R:
    fin=[a for _,n,a,_,b in C.calls(r) if n=="supervisor__complete_task" and not b]
    if not fin: continue
    m=re.search(r'"answer":\s*"?(-?[\d.]+)"?\s*[,}]',fin[-1])
    if not m: continue
    n=max([q["n"] for s in r["steps"] for q in s["res"] if q.get("n")] or [0]); k=(r["m"],"small lists (<2,000 characters)" if n<2000 else "middle" if n<8000 else "large (8,000+)"); H[k][0]+=1; H[k][1]+=r["ok"]
for k in sorted(H): print("number as answer",k,H[k][1],"of",H[k][0],f"{H[k][1]/H[k][0]:.0%}")
