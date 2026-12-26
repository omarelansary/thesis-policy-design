"""Problem 9/10: of the runs found by ws20_defaultpage.py, did the list really have more rows (seen in other runs of the same task that read it with a larger page)? Same task with against without. Offline; run ws20_defaultpage.py first."""
import sys,glob,json,collections,re,random,multiprocessing as mp
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws20_defaultpage as Q, ws19_states as S
def filt(a): return json.dumps({k:v for k,v in a.items() if k not in("access_token","page_limit","page_index","query","sort_by") and v not in(None,"")},sort_keys=True)
def one(f):
    t=f.split("/tasks/")[1].split("/")[0]; last=None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l: last=l
    if not last: return []
    ms=json.loads(last)["input"]["messages"]; i=max(i for i,q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); p={}; o=[]; tag=f.split("/experiments/")[0].split("/")[-1]
    for q in ms[i:]:
        for c in q.get("tool_calls") or []: p[c["id"]]=c
        if q.get("role")=="tool" and q.get("tool_call_id") in p:
            c=p[q["tool_call_id"]]; raw=S.obj(c["function"]["arguments"]); n,a=S.inner(c); r=Q.rows(str(q["content"]))
            if r is None: continue
            if c["function"]["name"]=="tools__gather":
                if raw.get("all_pages") and not raw.get("for_each"): o.append((tag,t,str(raw.get("name")),filt(raw.get("arguments") or {}),"big",r))
            elif n in Q.PG and isinstance(a,dict) and not a.get("query"): 
                idx=int(a.get("page_index") or 0); lim=a.get("page_limit")
                o.append((tag,t,n,filt(a),"default" if not lim and not idx else "big", r if idx==0 else (idx*int(lim or 5)+r if r else 0)))
    return o
F=[f for r in("runs-ws14","runs-ws15","runs-ws18","runs-ws20","runs-ws8","runs-ws10") for f in glob.glob(f"{Q.L}{r}/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
with mp.get_context("fork").Pool(4) as p: O=[x for y in p.imap_unordered(one,F,chunksize=8) for x in y]
size=collections.defaultdict(int)
for tag,t,n,fl,k,r in O: size[t,n,fl]=max(size[t,n,fl],r)
seen={(t,n,fl) for _,t,n,fl,k,_ in O if k=="big"}
R=json.load(open(Q.C.P+"rq/ws20/defaultpage.json")); hits=collections.defaultdict(list)
for tag,t,n,fl,k,r in O:
    if k=="default" and r==5: hits[tag[2:4],tag,t,n].append(fl)
full=collections.Counter(); rows=[]
for m,arm,t,ok,h,used,fo in R:
    if not h: rows.append((m,arm,t,ok,"none",fo)); continue
    st=[]
    for n in h:
        for (mm,tag,tt,nn),fls in hits.items():
            if mm==m and tt==t and nn==n and re.search(r"-"+arm+"-",tag) :
                for fl in fls: st.append("more" if size[t,n,fl]>5 else "five" if (t,n,fl) in seen else "unknown")
    s="more" if "more" in st else "unknown" if "unknown" in st or not st else "five"; rows.append((m,arm,t,ok,s,fo))
found=Q.FOUND
for m in("gp","gl","ds"):
    for lab,sel in(("WS20",lambda r:r[5]=="runs-ws20"),("other runs, other kinds",lambda r:r[5]!="runs-ws20" and r[2].split("_")[0] not in found)):
        c=collections.Counter((r[4],r[3]) for r in rows if r[0]==m and sel(r)); print(m,lab,{s:(c[s,True],"solved of",c[s,True]+c[s,False]) for s in("more","five","unknown","none")})
        G=collections.defaultdict(lambda:[[],[]]); [G[r[2]][0 if r[4]=="more" else 1].append(r[3]) for r in rows if r[0]==m and sel(r)]; P={t:sum(a)/len(a)-sum(b)/len(b) for t,(a,b) in G.items() if a and b}
        if P: 
            ks=collections.defaultdict(list); [ks[t.split("_")[0]].append(v) for t,v in P.items()]; rn=random.Random(6); f=lambda K:sum(sum(ks[k]) for k in K)/sum(len(ks[k]) for k in K); z=sorted(f(rn.choices(sorted(ks),k=len(ks))) for _ in range(3000)); w=[G[t] for t in P]
            print("    same task, really more rows: %d tasks, %d kinds, solved with %.2f without %.2f, difference %.2f [%.2f, %.2f]"%(len(P),len(ks),sum(sum(a)/len(a) for a,b in w)/len(w),sum(sum(b)/len(b) for a,b in w)/len(w),f(sorted(ks)),z[75],z[2924]))
print("gpt-oss, really more, failed/solved by kind:",sorted(collections.Counter((r[2].split("_")[0],r[3]) for r in rows if r[0]=="gp" and r[4]=="more").items()))
