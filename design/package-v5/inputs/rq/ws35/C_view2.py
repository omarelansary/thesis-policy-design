import sys; sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws35")
from C_view import *
def head(r):
    pl=pol(r); ev_=ev(r)
    mem=[p for p in pl if p["kind"]=="memory"]; ex=[p for p in pl if p["kind"]=="exposure"]; sl=[p for p in pl if p["kind"]=="shortlist"]; ck=[p for p in pl if p["kind"]=="check"]
    un=[e["inner"] for e in ev_ if e["type"]=="call" and e.get("inner") and not e.get("shown_before") and e["inner"]!="tools__program"]
    sr=[e for e in ev_ if e["type"]=="call" and e["name"]=="tools__search"]
    used=collections.Counter()
    for e in ev_:
        if e["type"]=="call" and e.get("inner") and e["inner"]!="tools__program": used[e["inner"]]+=1
        if e["type"]=="program":
            for n,h in e["calls"]: used[n]+=1
    core=lambda n:n.startswith("supervisor__") or n.endswith("__login")
    sh=lambda n:n.split("__",1)[-1] if False else n
    print("  mem hit:",[(m["hit"],len(m["tools"] or []),m["source"]) for m in mem],"short:",[(s["all"],s["read"]) for s in sl],"declared:",[[x.replace("__",".") for x in e["declared"]] for e in ex],"checks:",[(c["alarm"],[x.replace("__",".") for x in c.get("added") or []]) for c in ck])
    print("  searches:",len(sr),"unshown calls:",un)
    dec=set(sum([e["declared"] for e in ex],[]))|set(sum([m["tools"] or [] for m in mem],[]))
    miss=[n for n in used if not core(n) and n not in dec]
    print("  used-not-predicted/reused:",[x.replace("__",".") for x in miss])
def clean(s): 
    s=re.sub(r"eyJ[\w\-\.]+","<tok>",s); return s
def show2(r,cw=230,rw=130,maxi=30):
    print("=== %s %s %s solved=%d bill=%.1f req=%d err=%s"%(r["agent"],r["model"],r["task"],r["solved"],r["bill"],r["requests"],r["counts"].get("errors")))
    head(r)
    for n,t in inter(r)[:maxi]:
        m=re.search(r"```python\n(.*?)```",t,re.S)
        code=m.group(1) if m else t[:cw]
        code=re.sub(r"try:\n\s*(.*?)\nexcept Exception.*","\\1",code,flags=re.S)
        res=t[m.end():] if m else ""
        res=re.sub(r"\s+"," ",res).replace("```","")
        print("[%s] %s\n    -> %s"%(n,clean(re.sub(r"\s+"," ",code))[:cw],clean(res)[:rw]))
if __name__=="__main__":
    k,m,task=sys.argv[1:4]; cw=int(sys.argv[4]) if len(sys.argv)>4 else 230; rw=int(sys.argv[5]) if len(sys.argv)>5 else 130; mi=int(sys.argv[6]) if len(sys.argv)>6 else 30
    a,b=P[k]; print("failed v5p:",[x[:150] for x in a[(m,task)][0]["failed checks"][:2]],"| failed v6:",[x[:150] for x in b[(m,task)][0]["failed checks"][:2]])
    show2(a[(m,task)][0],cw,rw,mi); show2(b[(m,task)][0],cw,rw,mi)
