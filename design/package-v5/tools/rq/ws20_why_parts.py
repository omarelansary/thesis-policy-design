"""WS20, offline: how often each part of version 5 fires, single-call steps, and the bill against the mean of both rounds of version 3 on the same 60 tasks. Writes ws20/why-both.json."""
import collections, glob, json, re, math, random, statistics as st, sys, multiprocessing as mp
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws20_why as W
L=W.K.L
def run(a):
    t,f=a; q=[json.loads(l) for l in open(f)]; q=[(r["input"],r["output"]["choices"][0]["message"]) for r in q if r.get("output") and r["input"].get("tools")]
    res={m["tool_call_id"]:str(m["content"]) for m in q[-1][0]["messages"] if m.get("role")=="tool"}; c=collections.Counter()
    c["steps"]=len(q); prev=None
    for x,o in q:
        cs=o.get("tool_calls") or []; c["single"]+=len(cs)<=1; c["parallel"]+=len(cs)>1; names=[]
        for y in cs[:200]:
            n=y["function"]["name"]; r=res.get(y["id"],""); s=y["function"]["arguments"] or ""
            c["list of changes"]+=n=="tools__call" and '"for_each"' in s; c["stop before order"]+=r.startswith("Not run yet"); c["id explained"]+=("ids come from" in r or "is listed by" in r or "lists these ids" in r)
            c["repeat refused"]+=("already" in r[:200] and "same" in r[:300]); c["clock"]+="current_date_and_time" in n+s; names.append(n)
        k=tuple(sorted(set(names)))
        if len(cs)==1 and prev==k and len(k)==1 and not k[0].startswith("tools__"): c["same tool again, one per step"]+=1
        prev=k if len(cs)==1 else None
    d=q[0][0]["tools"]; c["search def chars"]=max([len(json.dumps(z)) for z in d if z["function"]["name"]=="tools__search"]+[0]); c["call def chars"]=max([len(json.dumps(z)) for z in d if z["function"]["name"]=="tools__call"]+[0]); return t,c
def load(ws,m,a):
    F={}
    for w in ws:
        for f in sorted(glob.glob(f"{L}runs-{w}/sc{m}-*{a}_rabk-*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
            t=f.split("/tasks/")[1].split("/")[0]
            if t in NEED: F[t]=f
    with mp.get_context("fork").Pool(3) as p: return dict(p.map(run,F.items(),chunksize=5))
NEED={f.split("/tasks/")[1].split("/")[0] for f in glob.glob(f"{L}runs-ws20/scds-m20*-m3_rabk-*/experiments/outputs/*/tasks/*/logs")}
OUT={}
worst={"ds":"2a163ab_2","gl":"f86d850_1","gp":None}
for m in("ds","gl","gp"):
    X={"v3 old":load(("ws14","ws15"),m,"m3"),"v3":load(("ws20",),m,"m3"),"v5":load(("ws20",),m,"m5")}; T=sorted(NEED); print("\n==",m)
    for k in("steps","single","parallel","same tool again, one per step","list of changes","stop before order","clock"):
        print(f"  {k:30s}",{n:(sum(D[t][k] for t in T),f"in {sum(D[t][k]>0 for t in T)} runs") for n,D in X.items()})
    print("  chars of tools__search / tools__call text",{n:(st.median(D[t]['search def chars'] for t in T),st.median(D[t]['call def chars'] for t in T)) for n,D in X.items()})
    s3,s5=(sum(X[n][t]["single"] for t in T if t!=worst[m]) for n in("v3","v5")); so=sum(X["v3 old"][t]["single"] for t in T if t!=worst[m]); print("  single-call steps without the dearest task",so,s3,s5)
    share=lambda D,t:D[t]["single"]/D[t]["steps"]; up=[share(X["v5"],t)>max(share(X["v3"],t),share(X["v3 old"],t)) for t in T]; dn=[share(X["v5"],t)<min(share(X["v3"],t),share(X["v3 old"],t)) for t in T]; print("  share of single-call steps above both v3 runs in",sum(up),"below both in",sum(dn))
    v3=W.arm(f"runs-ws20/sc{m}-m20*-m3_rabk-*")[0]; v5=W.arm(f"runs-ws20/sc{m}-m20*-m5_rabk-*")[0]; old={}
    for ws in("ws14","ws15"): old.update(W.arm(f"runs-{ws}/sc{m}-*m3_rabk-*")[0])
    base={t:(v3[t]["bill"]+old[t]["bill"])/2 for t in T}; K=collections.defaultdict(list); [K[t.split("_")[0]].append(t) for t in T]; ks=sorted(K)
    def rep(n,Q):
        r=random.Random(20); g=lambda ts:sum(v5[t]["bill"] for t in ts if t in Q)/max(1,sum(base[t] for t in ts if t in Q))-1; s=sorted(g([t for k in r.choices(ks,k=len(ks)) for t in K[k]]) for _ in range(4000)); OUT[m+" "+n]=[g(T),s[100],s[3899]]; print(f"  {n}: {len(Q)} tasks, total {100*g(T):+.0f}% [{100*s[100]:+.0f}, {100*s[3899]:+.0f}]")
    rep("all",set(T))
    if worst[m]: rep("without the dearest task",set(T)-{worst[m]})
    fired={t for t in T if X["v5"][t]["list of changes"] or X["v5"][t]["stop before order"]}; rep("list or stop fired",fired); rep("neither fired",set(T)-fired)
json.dump(OUT,open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws20/why-both.json","w"),indent=1)
