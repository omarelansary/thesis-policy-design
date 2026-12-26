"""K: two repairs simulated on held-out part 1 (now practice), v3 and v0.
 R1 the harness searches as soon as the agent writes that a function/API is missing (query = that sentence; also + the request); is the needed tool among the 5 results?
 R2 the start list is completed: a listed tool that REQUIRES x_id brings the reading tool of the same app that lists x"""
import json,collections,re,importlib.util
B="/home/omar/Documents/thesis-policy-design/design/package-v5/"
sp=importlib.util.spec_from_file_location("fs",B+"tools/fixed_surface/fixed_surface.py"); fs=importlib.util.module_from_spec(sp); sp.loader.exec_module(fs)
D={k:v for k,v in json.load(open(B+"inputs/rq/ws16/live/defs.json")).items() if "__" in k and not k.startswith("tools__")}
N=json.load(open(B+"inputs/rq/ws15/live/need.json")); print("definitions",len(D))
exec(re.search(r"GAP=.*",open("/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq/ws16/says_missing.py").read())[0])
bm=fs.BM25(list(D.values())); V=[n for n in D if re.search(r"__(show|search)_",n)]
def supplier(app,x):
    c=[n for n in V if n.startswith(app+"__") and re.sub(r"^.*?__(show|search)_","",n).rstrip("s") in (x,x+"e") or n in (f"{app}__show_{x}s",f"{app}__show_{x}es",f"{app}__search_{x}s")]
    return set(c)
def close(L):
    out=set()
    for n in L:
        d=D.get(n); 
        if not d: continue
        for p in d["function"]["parameters"].get("required",[]):
            if p.endswith("_id"): out|=supplier(n.split("__")[0],p[:-3])
    return out-set(L)
R=[json.loads(l) for l in open(B+"inputs/rq/ws16/live/steps.jsonl")]; C=collections.defaultdict(collections.Counter); cache={}
def top(q):
    if q not in cache: cache[q]=bm.rank(q)
    return cache[q]
for r in R:
    if r["src"]!="held1" or r["arm"] not in("v0","v3") or r["dec"] is None or r["t"] not in N: continue
    k=(r["m"],r["arm"]); c=C[k]; shown=set(); G=[]; dec=set(r["dec"]); req=r["task"].split("Disclaimer")[0].replace("# Real Task Instruction","")
    for s in r["steps"]:
        for q in s["res"]: shown.update(q.get("shown") or [])
        G+=[z.strip() for z in GAP.findall(s["why"]+" "+s["text"]) if "No function calls available" not in z]
    c["runs"]+=1; lost=set(N[r["t"]])-dec-shown; add=close(dec); c["R2 tools added"]+=len(add); c["runs with a gap sentence"]+=bool(G); c["gap sentences"]+=len(G)
    m0=set(N[r["t"]])-dec; c["R2 missing at start"]+=len(m0); c["R2 supplied"]+=len(m0&add); c["R2 lists incomplete"]+=bool(m0); c["R2 made complete"]+=bool(m0) and m0<=add
    if lost:
        c["runs with a tool never shown"]+=1; c["tools never shown"]+=len(lost)
        a=set(); b=set()
        for g in G:
            a|=set([n for n in top(g) if n not in dec][:5]); b|=set([n for n in top(g+" "+req) if n not in dec][:5])
        c["R1 found by the sentence"]+=len(lost&a); c["R1 found, sentence+request"]+=len(lost&(a|b)); c["R1 runs repaired"]+=lost<=(a|b); c["R1+R2 runs repaired"]+=lost<=(a|b|add); c["R1+R2 at least one"]+=bool(lost&(a|b|add))
for k in sorted(C): print(k); [print("     ",a,b) for a,b in C[k].items()]
