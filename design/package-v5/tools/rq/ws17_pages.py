"""Phase 3.5, H1: a list result that is exactly one page long and whose next page is never asked for (the tool does not say that there is more). All runs of version 3, solved ones as control; full logs."""
import json,glob,re,collections,multiprocessing,pathlib,sys
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
D={k:v["function"] for k,v in json.load(open(C.P+"rq/ws16/live/defs.json")).items()}
def one(j):
    k,f=j; msgs=None
    for l in open(f):
        if "Real Task Instruction" in l: last=l
    x=json.loads(last); ms=x["input"]["messages"]; o=x["output"]["choices"][0]["message"] if (x.get("output") or {}).get("choices") else None
    i=max(i for i,q in enumerate(ms) if q.get("role")=="user" and "Real Task Instruction" in str(q.get("content"))); pend={}; got=collections.defaultdict(dict); gather=0
    for q in ms[i:]:
        for c in q.get("tool_calls") or []:
            n,a=c["function"]["name"],c["function"]["arguments"] or "{}"
            try: a=json.loads(a)
            except Exception: a={}
            if n=="tools__gather": gather+=1
            if n=="tools__call": n=a.get("name"); a=a.get("arguments") or {}
            if isinstance(a,str):
                try: a=json.loads(a)
                except Exception: a={}
            pend[c["id"]]=(n,a)
        if q.get("role")=="tool":
            n,a=pend.get(q.get("tool_call_id"),(None,{})); p=D.get(n,{}).get("parameters",{}).get("properties",{})
            if "page_limit" not in p or not isinstance(a,dict): continue
            try: r=json.loads(q["content"])
            except Exception: continue
            if not isinstance(r,list): continue
            lim=a.get("page_limit") or p["page_limit"].get("default") or 5; key=(n,json.dumps({z:v for z,v in a.items() if z not in("page_index","page_limit","access_token")},sort_keys=True)); got[key][int(a.get("page_index") or 0)]=(len(r),int(lim),"page_limit" in a)
    cut=[]
    for (n,a),pg in got.items():
        m=max(pg); 
        if pg[m][0]>=pg[m][1]: cut.append((n,a,m,pg[m]))
    return k,cut,len(got),gather
if __name__=="__main__":
    print({n:(p["page_limit"].get("default"),p["page_limit"].get("maximum")) for n,d in list(D.items()) for p in [d["parameters"].get("properties",{})] if "page_limit" in p and n in("venmo__show_social_feed","venmo__show_sent_payment_requests","spotify__show_song_library","gmail__show_inbox_threads","phone__show_alarms")}); print(json.dumps(D["venmo__show_sent_payment_requests"])[:1500])
    J=[]
    for run,src in(("runs-ws14","practice"),("runs-ws15","held1")):
        for f in glob.glob(f"{C.L}{run}/sc*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
            d=f.split(run+"/")[1][:4]; t=f.split("/tasks/")[1].split("/")[0]; k=(src,d[2:4],t)
            if k in C.ev: J.append((k,f))
    with multiprocessing.Pool(4) as p: R=p.map(one,J,chunksize=8)
    json.dump([[list(k),c,n,g] for k,c,n,g in R],open(C.P+"rq/ws17/live-pages.json","w"))
    T=collections.defaultdict(lambda:[0,0]); PT=collections.Counter()
    for k,c,n,g in R:
        ok=bool(C.ev[k].get("success")); T[C.half(k[2]),k[1],ok][0]+=1; T[C.half(k[2]),k[1],ok][1]+=bool(c)
        for z in c: PT[z[0],ok,z[3][2]]+=1
    for k in sorted(T): print(k,T[k],f"{T[k][1]/T[k][0]:.0%} with an unfinished list")
    # same task: solved and failed runs side by side
    W=collections.defaultdict(lambda:[[],[]])
    for k,c,n,g in R: W[k[2]][not C.ev[k].get("success")].append(bool(c))
    m=[(sum(a)/len(a),sum(b)/len(b)) for a,b in W.values() if a and b]; print("tasks with solved and failed runs",len(m),"mean share unfinished: solved",round(sum(x for x,_ in m)/len(m),2),"failed",round(sum(y for _,y in m)/len(m),2))
    print("limit given by the agent?",collections.Counter((ok,g) for (n,ok,g),v in PT.items() for _ in range(v))); print(PT.most_common(24))
