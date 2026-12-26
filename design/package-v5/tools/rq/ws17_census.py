"""Phase 3.5 (AUTH-097): every failed run of version 3, practice (WS14) and held-out part 1 (WS15): task, failed checks, end, features. Offline."""
import json,glob,re,collections,pathlib
P="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/"; L=P+"pilot/local/"; D=set(json.load(open(P+"rq/ws16/live/defs.json")))
S={}
for l in open(P+"rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["arm"]=="v3" and r["dec"] is not None: S[r["src"],r["m"],r["t"]]=r
ev={}
for run,src in(("runs-ws14","practice"),("runs-ws15","held1")):
    for f in glob.glob(f"{L}{run}/sc*/evaluation.json"):
        d=pathlib.Path(f).parent.name
        if "m3_rabk" not in d: continue
        for t,e in json.load(open(f))["individual"].items(): ev[src,d[2:4],t]=e

import hashlib
half=lambda t: "discovery" if int(hashlib.sha256(("v3.5|"+t.split("_")[0]).encode()).hexdigest(),16)%2 else "check"
def calls(r):
    """(step, tool, arguments, result, failed) with tools__call opened"""
    for i,s in enumerate(r["steps"]):
        res={q["id"]:q["t"] for q in s["res"]}
        for c,n,a in s["calls"]:
            if n=="tools__call":
                try: j=json.loads(a); n=j.get("name") or n; a=json.dumps(j.get("arguments") or {})
                except Exception: pass
            t=res.get(c,""); yield i,n,a,t,t.startswith(("Execution failed","error")) or "Traceback" in t[:200]
def opened(n,a):
    if n=="tools__gather":
        m=re.search(r'"(?:name|tool)":\s*"([^"]+)"',a); return m[1] if m else n
    return n
SKIP=("supervisor__","tools__"); 
def need():
    """tools used without error in EVERY solved run of a task, any model and version, at least 2 solved runs"""
    U=collections.defaultdict(list)
    for l in open(P+"rq/ws16/live/steps.jsonl"):
        r=json.loads(l)
        if r["dec"] is None or not r["ok"]: continue
        U[r["t"]].append({opened(n,a) for _,n,a,_,bad in calls(r) if not bad and "__" in opened(n,a) and not opened(n,a).startswith(SKIP) and not opened(n,a).endswith("__login")})
    return {t:(set.intersection(*u),len(u)) for t,u in U.items() if len(u)>=2}
def facts():
    N=need(); out=[]
    for k,e in sorted(ev.items()):
        if e.get("success"): continue
        r=S[k]; C=list(calls(r)); used={opened(n,a) for _,n,a,_,b in C if not b}; tried={opened(n,a) for _,n,a,_,b in C}; nd,ns=N.get(k[2],(None,0)); fin=[(a,t) for _,n,a,t,b in C if n=="supervisor__complete_task" and not b]
        shown=set(r["dec"]).union(*[q.get("shown") or [] for s in r["steps"] for q in s["res"]]) if r["steps"] else set()
        end="no end, step limit" if not fin and len(r["steps"])>=48 else "no end" if not fin else "said it failed" if re.search('"status":\\s*"fail',fin[-1][0]) else "said done"
        keys=[tuple((n,a) for _,n,a in s["calls"]) for s in r["steps"]]; run=best=1
        for a,b in zip(keys,keys[1:]): run=run+1 if a and a==b else 1; best=max(best,run)
        f=e["failures"]; wrong_answer=any("answer" in x["requirement"] for x in f)
        miss=sorted((nd or set())-used); out.append(dict(src=k[0],m=k[1],t=k[2],half=half(k[2]),end=end,steps=len(r["steps"]),loop=best,errors=sum(b for *_,b in C),nsolved=ns,miss_not_shown=[x for x in miss if x not in shown],miss_shown=[x for x in miss if x in shown],answer_only=wrong_answer and len(f)==1,fails=[re.sub(r"\s+"," ",x["requirement"])[:150]+" => "+re.sub(r"\s+"," ",x["trace"].split("----------")[-1])[:170] for x in f],task=r["task"].split("# Real Task Instruction")[-1].split("Disclaimer")[0].strip()[-420:],answer=(fin[-1][0] if fin else "")[:140],last=(r["steps"][-1]["text"] or r["steps"][-1]["why"])[-200:],finish=r["steps"][-1]["finish"]))
    return out
if __name__=="__main__":
    F=facts(); json.dump(F,open(P+"rq/ws17/live-census.json","w"),indent=1)
    def group(x): return "A a needed tool was never shown" if x["miss_not_shown"] else "B a needed tool was in view, not used" if x["miss_shown"] else "D no comparison (fewer than 2 solved runs)" if x["nsolved"]<2 else "C all needed tools used, result wrong"
    for h in("discovery","check"):
        T=collections.Counter((group(x),x["m"]) for x in F if x["half"]==h); print(h); [print("  ",g,{m:T[g,m] for m in("ds","gl","gp")}) for g in sorted({g for g,_ in T})]
    print(collections.Counter((x["end"],x["m"]) for x in F)); print("finish",collections.Counter((x["finish"],x["m"],x["end"]) for x in F if x["end"].startswith("no end")))
    print("answer only wrong",collections.Counter((x["answer_only"],x["m"]) for x in F),"loop>=4",collections.Counter(x["m"] for x in F if x["loop"]>=4))
    print("tasks that no version of any model solved:",len({x["t"] for x in F if x["nsolved"]==0}),"kinds failing on 2+ models",len({k for k in {x["t"].split("_")[0] for x in F} if len({x["m"] for x in F if x["t"].startswith(k)})>1}))
