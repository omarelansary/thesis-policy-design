"""Which information is needed when? stored runs, version 3 and default. 1 definitions returned by searches: size, share ever called  2 failed calls by cause, and whether the definition had been seen  3 after an argument error: right at the next try?"""
import json,collections,re
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; D={k:len(json.dumps(v))/4 for k,v in json.load(open(B+"ws16/live/defs.json")).items()}
S=collections.defaultdict(collections.Counter); F=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list)
def cause(t):
    if t.startswith("error"): return "harness: not a direct tool" if "not a direct tool" in t else "harness: other"
    if "422" in t or "validation" in t.lower() or "unexpected keyword" in t or "missing" in t and "argument" in t: return "arguments wrong"
    m=re.search(r"status code is (\d+)",t); return "login or rights "+m[1] if m and m[1] in("401","403") else "other "+m[1] if m else "other"
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None or r["arm"] not in("a1","v3"): continue
    k=(r["m"],"default" if r["arm"]=="a1" else "v3"); s_=S[k]; f=F[k]; dec=set(r["dec"]); shown=[]; called=set(); last={}
    for s in r["steps"]:
        res={q["id"]:q["t"] for q in s["res"]}
        for i,n,a in s["calls"]:
            inner=n
            if n=="tools__call":
                z=re.search(r'"name":\s*"([^"]+)"',a); inner=z[1] if z else "?"
            if n=="tools__search": s_["searches"]+=1; continue
            called.add(inner); t=res.get(i,""); bad=t.startswith(("Execution failed","error")) or "Traceback" in t[:200]; f["calls"]+=1
            if last.pop(inner,None): f["  next call of that tool after an argument error: right"]+=not bad; f["  ... tried again"]+=1
            if bad:
                c=cause(t); f[c]+=1
                if c=="arguments wrong":
                    last[inner]=1; f["  definition seen before"]+=inner in dec or inner in shown
                    if len(ex[k])<3: ex[k].append((inner,a[:110],t[-170:]))
        for q in s["res"]: shown+=q.get("shown") or []
    s_["definitions returned"]+=len(shown); s_["different"]+=len(set(shown)); s_["of these called later"]+=len(set(shown)&called); s_["tokens of definitions"]+=round(sum(D.get(x,160) for x in shown)); s_["tokens of the called ones"]+=round(sum(D.get(x,160) for x in set(shown)&called))
for k in sorted(S): print(k,dict(S[k])); print("     ",dict(F[k]))
for k in ex: print(k,ex[k])
