"""Phase 3.5 (AUTH-097), number 8, second test: the first stopped at 40 rows, the real mistakes were on lists above 90 and on counting without doubles. University's server, no tools, temperature 0, 72 requests.
  sum     how many amounts are above 30, and their total: 100 and 200 rows (invented amounts, seed fixed)
  unique  how many different song ids over three overlapping lists: 40, 90, 150 different ids
Prediction written before: gpt-oss wrong in at least a third of the unique cases with 90 or more; DeepSeek and GLM right in most."""
import json,random,re,sys,collections,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X
def make(kind,n,i):
    R=random.Random(f"{kind}{n}{i}")
    if kind=="sum":
        r=[{"transaction_id":R.randint(1000,9999),"amount":float(R.randint(1,99)),"description":R.choice(["Lunch","Rent share","Taxi","Groceries","Tickets"])} for _ in range(n)]
        return json.dumps(r)+"\n\nHow many amounts are above 30, and what is the sum of all amounts? End with one line: COUNT=<number> SUM=<number>",(sum(x["amount"]>30 for x in r),sum(x["amount"] for x in r))
    u=R.sample(range(1,330),n); L=[sorted(R.sample(u,n//2),key=lambda _:R.random()) for _ in range(2)]; rest=[a for a in u if a not in L[0] and a not in L[1]]; L.append(rest+R.sample([a for a in u if a not in rest],n//5)); R.shuffle(L[2])
    return "\n".join(f"{k}: {json.dumps(l)}" for k,l in zip(("song library","albums","playlists"),L))+"\n\nHow many different song ids are there over all three lists? End with one line: COUNT=<number>",(len({a for l in L for a in l}),)
def ask(j):
    m,k,n,i=j; q,w=make(k,n,i); r=X.post(m,"scads",[{"role":"user","content":q}],max_tokens=12000,timeout=100)
    if "err" in r: return m,k,n,i,"error",r["err"]
    return m,k,n,i,r["text"],w,r["finish"]
def full(j):
    import urllib.request; m,k,n,i=j; q,w=make(k,n,i); b={"model":X.SC[m],"messages":[{"role":"user","content":q}],"temperature":0,"seed":100,"max_tokens":12000}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+X.SK,"Content-Type":"application/json"}),timeout=100))["choices"][0]
    except Exception as e: return m,k,n,i,"error",type(e).__name__,list(w)
    t=re.sub(r"[*,$]","",r["message"].get("content") or ""); c=re.findall(r"COUNT\s*=\s*(\d+)",t); s=re.findall(r"SUM\s*=\s*([\d.]+)",t)
    ok=bool(c) and int(c[-1])==w[0] and (k!="sum" or bool(s) and abs(float(s[-1].rstrip("."))-w[1])<.01); return m,k,n,i,"right" if ok else "no answer" if not c else "wrong",[c[-1:],s[-1:],r.get("finish_reason")],list(w)
if __name__=="__main__":
    J=[(m,k,n,i) for m in("ds","gl","gp") for k,n in(("sum",100),("sum",200),("unique",40),("unique",90),("unique",150)) for i in range(4)]+[(m,"unique",120,i) for m in("ds","gl","gp") for i in range(4)]
    with cf.ThreadPoolExecutor(12) as p: O=list(p.map(full,J))
    json.dump(O,open(X.B+"rq/ws17/live-count-large.json","w"),indent=1); C=collections.defaultdict(collections.Counter); [C[o[1],o[2],o[0]].update([o[4]]) for o in O]
    for k in sorted(C): print(*k,dict(C[k]))
    print([o for o in O if o[4]!="right"][:30])
