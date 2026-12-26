"""Why did a search not return the needed tool? For every needed tool missing from the list: best rank over all queries of the run, with today's ranker and with simple changes. All arms."""
import json,collections,re,importlib.util
P="/home/omar/Documents/thesis-policy-design/design/package-v5/"; B=P+"inputs/rq/"
sp=importlib.util.spec_from_file_location("fs",P+"tools/fixed_surface/fixed_surface.py"); fs=importlib.util.module_from_spec(sp); sp.loader.exec_module(fs)
D={k:v for k,v in json.load(open(B+"ws16/live/defs.json")).items() if "__" in k and not k.startswith(("tools__","supervisor__")) and not k.endswith("__login")}; N=json.load(open(B+"ws15/live/need.json"))
w0=fs._words
def stem(w): return w[:-3]+"y" if w.endswith("ies") and len(w)>4 else w[:-2] if re.search("(ss|ch|sh|x)es$",w) else w[:-1] if w.endswith("s") and not w.endswith("ss") and len(w)>3 else w
A=fs.BM25(list(D.values())); fs._words=lambda s:[stem(w) for w in w0(s)]; S=fs.BM25(list(D.values())); fs._words=w0
apps={n.split("__")[0] for n in D}; ca,cs={},{}
def ra(q):
    if q not in ca: ca[q]=A.rank(q)
    return ca[q]
def rs(q):
    if q not in cs: fs._words=lambda s:[stem(w) for w in w0(s)]; cs[q]=S.rank(q); fs._words=w0
    return cs[q]
C=collections.defaultdict(collections.Counter); L=[]
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["src"]!="held1" or r["t"] not in N or r["dec"] is None: continue
    Q=[]; shown=set()
    for s in r["steps"]:
        for _,n,a in s["calls"]:
            if n=="tools__search":
                z=re.search(r'"query":\s*"([^"]*)',a.replace('\\"','"')); Q.append(z[1] if z else "")
        for q in s["res"]: shown.update(q.get("shown") or [])
    if not Q: continue
    for x in set(N[r["t"]])-set(r["dec"]):
        if x not in D: continue
        a=min((ra(q).index(x)+1 if x in ra(q) else 999) for q in Q); b=min((rs(q).index(x)+1 if x in rs(q) else 999) for q in Q); c=C[r["m"],r["arm"]]; c["n"]+=1
        for k in (3,5,10): c[f"now top{k}"]+=a<=k; c[f"stem top{k}"]+=b<=k
        c["really shown"]+=x in shown
        if x not in shown and r["arm"] in("v0","v3"): L.append((r["m"],r["arm"],r["t"],x,"rank now",a,"stemmed",b,Q[:7]))
for k in sorted(C): print(k,dict(C[k]))
for e in sorted(L,key=str): print(e)
