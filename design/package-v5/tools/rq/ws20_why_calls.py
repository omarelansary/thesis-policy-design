"""WS20, offline: refused calls, calls of unlisted tools never looked up, and whether these explain the bill; version 5 against both rounds of version 3."""
import collections, glob, json, re, multiprocessing as mp
L="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"
def run(a):
    t,f=a; q=[json.loads(l) for l in open(f)]; q=[(r["input"],r["output"]["choices"][0]["message"]) for r in q if r.get("output") and r["input"].get("tools")]
    own={x["function"]["name"] for x in q[0][0]["tools"]}; res={}
    for m in q[-1][0]["messages"]:
        if m.get("role")=="tool": res[m["tool_call_id"]]=str(m["content"])
    E=[]; reads=collections.Counter(); seen=set(); searched=set(); par=[]; blind=0; page=0; pagesize=[]
    for i,(x,o) in enumerate(q):
        cs=o.get("tool_calls") or []; par.append(len(cs))
        for y in cs:
            n=y["function"]["name"]
            try: g=json.loads(y["function"]["arguments"] or "{}")
            except ValueError: g={}
            g=g if isinstance(g,dict) else {}; real=str(g.get("name") or n) if n in("tools__call","tools__gather") else n; r=res.get(y["id"],"")
            if n=="tools__search": searched.update(re.findall(r'"name": "(\w+__\w+)"',r)); continue
            bad="Exception:" in r or "status code is 4" in r or "nexpected" in r[:300]
            un=real not in own
            if un and real not in searched: blind+=1
            if bad: E.append((real,"unlisted, never looked up" if un and real not in searched else "unlisted, looked up" if un else "in own list",n," ".join(re.sub(r"\^+|\d+","",r).split())[-170:]))
            ar=g.get("arguments") if isinstance(g.get("arguments"),dict) else g
            if ar.get("page_index"): page+=1
    return t,dict(E=E,steps=len(q),blind=blind,page=page,par=sum(par)/len(par),single=sum(p<=1 for p in par))
def load(ws,m,a):
    F={}
    for w in ws:
        for f in sorted(glob.glob(f"{L}runs-{w}/sc{m}-*{a}_rabk-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
            t=f.split("/tasks/")[1].split("/")[0]
            if t in NEED: F[t]=f
    with mp.get_context("fork").Pool(3) as p: return dict(p.map(run,F.items(),chunksize=5))
NEED={f.split("/tasks/")[1].split("/")[0] for f in glob.glob(f"{L}runs-ws20/scds-m20*-m3_rabk-*/experiments/outputs/*/tasks/*/logs")}
for m in("ds","gl","gp"):
    X={"v3 old":load(("ws14","ws15"),m,"m3"),"v3":load(("ws20",),m,"m3"),"v5":load(("ws20",),m,"m5")}; T=sorted(set.intersection(*map(set,X.values()))); print("\n==",m,len(T))
    for n,D in X.items():
        e=[z for t in T for z in D[t]["E"]]; print(f" {n:7s} steps {sum(D[t]['steps'] for t in T)}, steps with one call or none {sum(D[t]['single'] for t in T)}, later pages asked {sum(D[t]['page'] for t in T)}, unlisted never looked up {sum(D[t]['blind'] for t in T)} calls in {sum(D[t]['blind']>0 for t in T)} runs; refused calls {len(e)} in {sum(bool(D[t]['E']) for t in T)} runs:",dict(collections.Counter(z[1] for z in e)))
    e=[z for t in T for z in X["v5"][t]["E"]]; print("  v5 refused, by tool:",collections.Counter((z[0],z[1][:22]) for z in e).most_common(12))
    for z in [z for z in e if z[1].startswith("unlisted, never")][:5]: print("    ",z[0],"|",z[3])
print("\n\n######## cost")
import sys, math, random, statistics as st
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws20_why as W
def ci(d,seed=20):
    ks=collections.defaultdict(list)
    for t,v in d.items(): ks[t.split("_")[0]].append(v)
    k=sorted(ks); r=random.Random(seed); s=sorted(st.mean([v for q in r.choices(k,k=len(k)) for v in ks[q]]) for _ in range(4000)); f=lambda z:round(100*(math.exp(z)-1))
    return f"{f(st.mean(d.values())):+d}% [{f(s[100]):+d}, {f(s[3899]):+d}]"
for m in("ds","gl","gp"):
    v3=W.arm(f"runs-ws20/sc{m}-m20*-m3_rabk-*")[0]; v5=W.arm(f"runs-ws20/sc{m}-m20*-m5_rabk-*")[0]; old={}
    for ws in("ws14","ws15"): old.update(W.arm(f"runs-{ws}/sc{m}-*m3_rabk-*")[0])
    X5=load(("ws20",),m,"m5"); base={t:(v3[t]["bill"]+old[t]["bill"])/2 for t in v3 if t in old}; T=sorted(base)
    tot=lambda q:sum(q[t]["bill"] for t in T)
    r=random.Random(20); K=collections.defaultdict(list); [K[t.split("_")[0]].append(t) for t in T]; ks=sorted(K); g=lambda ts:sum(v5[t]["bill"] for t in ts)/sum(base[t] for t in ts)-1; s=sorted(g([t for k in r.choices(ks,k=len(ks)) for t in K[k]]) for _ in range(4000))
    print("\n",m,f"total v5 against the mean of both v3 runs {100*g(T):+.0f}% [{100*s[100]:+.0f}, {100*s[3899]:+.0f}]; v5 above both v3 runs in {sum(v5[t]['bill']>max(v3[t]['bill'],old[t]['bill']) for t in T)}, below both in {sum(v5[t]['bill']<min(v3[t]['bill'],old[t]['bill']) for t in T)} of {len(T)} (chance 20 each)")
    lg={t:math.log(v5[t]["bill"]/base[t]) for t in T}; print("   typical task, all:",ci(lg))
    # median robust
    print("   median task: %+.0f%%"%(100*(math.exp(st.median(lg.values()))-1)))
    for n,f in(("ran unlisted tools never looked up",lambda t:X5[t]["blind"]>0),("did not",lambda t:X5[t]["blind"]==0)):
        q={t:lg[t] for t in T if f(t)}
        if len(q)>3: print(f"   {n}: {len(q)} tasks, typical {ci(q)}, share of the extra bill {100*sum(v5[t]['bill']-base[t] for t in q)/sum(base.values()):+.0f} points; short tasks' base bill {st.median(base[t] for t in q)/1000:.0f}k")
    # length
    med=st.median(base.values()); 
    for n,f in(("short tasks",lambda t:base[t]<=med),("long tasks",lambda t:base[t]>med)): q={t:lg[t] for t in T if f(t)}; print(f"   {n}: typical {ci(q)}, extra start text+rereads fixed? points {100*sum(v5[t]['bill']-base[t] for t in q)/sum(base.values()):+.1f}")
    ex=[v5[t]["start"]-(v3[t]["start"]+old[t]["start"])/2 for t in T]; print(f"   start text longer by {st.median(ex):.0f} (median); sent once + read again {100*sum((e+.08*e*(v5[t]['requests']-1)) for e,t in zip(ex,T))/sum(base.values()):+.1f}% of the bill")
