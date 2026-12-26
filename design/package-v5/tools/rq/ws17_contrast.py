"""Phase 3.5: each failed run of version 3 against ALL solved runs of the same task (any model, any version): which (tool, argument) pairs do at least 80% of the solved runs have and the failed one lacks, and which does the failed one have that no solved run has. Needs 3 solved runs. Offline."""
import json,collections,sys,re
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
IGN={"access_token","page_index","page_limit","file_system_access_token"}
def feats(r):
    f=set()
    for _,n,a,_,bad in C.calls(r):
        try: j=json.loads(a)
        except Exception: continue
        if not isinstance(j,dict): continue
        if n=="tools__gather":
            n=j.get("name") or "?"; e=j.get("for_each") or []; g=dict(j.get("arguments") or {}) if isinstance(j.get("arguments"),dict) else {}
            for z in e if isinstance(e,list) else []: g.update(z if isinstance(z,dict) else {})
            j=g
        if bad or n.startswith(("supervisor__","tools__")) or n.endswith("__login"): continue
        f.add((n,"")); f|={(n,k+("="+str(v) if isinstance(v,(bool,)) or k in("status","direction","sort_by","relationship") else "")) for k,v in j.items() if k not in IGN and v not in(None,"")}
    return f
R=collections.defaultdict(list)
for l in open(C.P+"rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is not None and r["steps"]: R[r["t"]].append((r["m"],r["arm"],r["ok"],feats(r)))
if __name__=="__main__":
    X=json.load(open(C.P+"rq/ws17/live-census.json")); out=[]; G=collections.defaultdict(list)
    for x in X:
        ok=[f for m,a,o,f in R[x["t"]] if o]
        if len(ok)<3 or x["miss_not_shown"]: continue
        f=feats(C.S[x["src"],x["m"],x["t"]]); n=collections.Counter(z for q in ok for z in q); lack=sorted(z for z,c in n.items() if c>=.8*len(ok) and z not in f); extra=sorted(z for z in f if not n[z])
        G[x["t"].split("_")[0]].append((x["half"][0],x["m"],x["t"][-1],len(ok),["/".join(z).split("__")[1] for z in lack][:4],["/".join(z).split("__")[1] for z in extra][:4]))
    for k in sorted(G):
        for g in G[k]: print(k,*g)
    # one general test: text search ("query") on a show_ tool, where the same tool was also read without it by others
    T=collections.defaultdict(lambda:collections.Counter())
    for t,rs in R.items():
        tools={n for *_,f in rs for n,a in f if a=="query" and "__show_" in n}
        for n in tools:
            q=[o for *_,o,f in rs if (n,"query") in f]; w=[o for *_,o,f in rs if (n,"") in f and (n,"query") not in f]
            if len(q)>=2 and len(w)>=2 and 0<sum(q+w)<len(q+w): c=T[C.half(t)]; c["tasks"]+=1; c["query n"]+=len(q); c["query solved"]+=sum(q); c["whole list n"]+=len(w); c["whole list solved"]+=sum(w); c["query worse"]+=sum(q)/len(q)<sum(w)/len(w); c["query better"]+=sum(q)/len(q)>sum(w)/len(w)
    for h in T: print(h,dict(T[h]))
