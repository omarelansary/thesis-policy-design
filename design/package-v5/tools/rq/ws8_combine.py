#!/usr/bin/env python3
# ws8_combine.py MODEL (dsflash|gptoss|glmflash). Offline (AUTH-093): what would EXTRA tools bring if predictor, similar-task memory, keyword search, popularity and co-use were combined?
# History = needed tools of the other scenarios (leave-scenario-out; gold, so a cleaner history than real traces). No model request.
import sys,json,math,collections,re,random
m=sys.argv[1]; sys.path.insert(0,str(__import__("pathlib").Path(__file__).resolve().parent)); import ws8_memory as M
W7=M.W7; core=M.core; scen=M.scen; C=[c["function"] for c in W7.catalogue() if not core(c["function"]["name"])]; N=[c["name"] for c in C]; ix={n:i for i,n in enumerate(N)}; V=len(N); size=[len(json.dumps(c))/4 for c in C]
toks=lambda s:[w for w in re.findall(r"[a-z]+",s.lower()) if w not in M.STOP]; docs=[toks(n.replace("_"," ")+" "+c.get("description","")) for n,c in zip(N,C)]; cnt=[collections.Counter(d) for d in docs]; df=collections.Counter(w for c in cnt for w in c); av=sum(map(len,docs))/V
def bm(q):
    s=[0.]*V
    for w in set(q):
        if w in df:
            idf=math.log(1+(V-df[w]+.5)/(df[w]+.5))
            for i,c in enumerate(cnt):
                if w in c: s[i]+=idf*c[w]*2.2/(c[w]+1.2*(.25+.75*len(docs[i])/av))
    z=max(s) or 1; return [x/z for x in s]
T=[t for s in("train","dev") for t in M.ids(s)]; G={t:{ix[n] for n in W7.gold(t) if not core(n) and n in ix} for t in T}; rep=sorted(t for t in T if t.endswith("_1")); sim=M.Sim(rep)
R={r["task"]:r for r in map(json.loads,open(M.W8/f"screen/{m}-base.jsonl")) if not r.get("error")}; Q=[t for t in R if G.get(t)]; P={t:{ix[n] for n in R[t]["pred"] if n in ix} for t in Q}
def feats(t):
    o=[r for r in rep if scen(r)!=scen(t)]; w={x:v*v for v,x in sim.rank(t,skip={scen(t)})}; W=sum(w.values()) or 1; pop=[0.]*V; mem=[0.]*V
    for r in o:
        for j in G[r]: pop[j]+=1/len(o); mem[j]+=w[r]/W
    co=[0.]*V
    for p in P[t]:
        H=[r for r in o if p in G[r]]; c=collections.Counter(j for r in H for j in G[r])
        for j,k in c.items(): co[j]=max(co[j],k/(len(H)+1))
    a={N[j].split("__")[0] for j in P[t]}; return list(zip(mem,bm(toks(M.instr(t))),pop,co,[float(n.split("__")[0] in a) for n in N]))
F={t:feats(t) for t in Q}; out={t:[j for j in range(V) if j not in P[t]] for t in Q}; miss=sum(len(G[t]-P[t]) for t in Q); need=sum(len(G[t]) for t in Q)
def solve(A,b):
    n=len(b); A=[r[:]+[x] for r,x in zip(A,b)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(A[r][i])); A[i],A[p]=A[p],A[i]
        for r in range(n):
            if r!=i: f=A[r][i]/A[i][i]; A[r]=[x-f*y for x,y in zip(A[r],A[i])]
    return [A[i][n]/A[i][i] for i in range(n)]
def fit(X,Y,wt):                      # weighted logistic regression, ridge 1; negatives sampled 1 in 6 and weighted back
    n=len(X[0])+1; b=[0.]*n; b[0]=-5.
    for _ in range(12):
        g=[-x for x in b]; H=[[float(i==j) for j in range(n)] for i in range(n)]
        for x,y,w in zip(X,Y,wt):
            z=(1.,)+x; q=1/(1+math.exp(-max(-30,min(30,sum(a*c for a,c in zip(b,z)))))); e=w*(y-q); h=w*q*(1-q)
            for i in range(n):
                g[i]+=e*z[i]; hi=h*z[i]
                for j in range(n): H[i][j]+=hi*z[j]
        d=solve(H,g); d=[max(-3,min(3,x)) for x in d]; b=[x+y for x,y in zip(b,d)]
        if max(map(abs,d))<1e-4: break
    return b
rng=random.Random(1); S=sorted({scen(t) for t in Q}); rng.shuffle(S); fold={s:i%8 for i,s in enumerate(S)}; pr={}; B=[]
for f in range(8):
    X,Y,w=[],[],[]
    for t in Q:
        if fold[scen(t)]==f: continue
        for j in out[t]:
            y=j in G[t]
            if y or rng.random()<1/6: X.append(F[t][j]); Y.append(float(y)); w.append(1. if y else 6.)
    b=fit(X,Y,w); B.append(b)
    for t in Q:
        if fold[scen(t)]==f: pr[t]=[1/(1+math.exp(-max(-30,min(30,b[0]+sum(a*c for a,c in zip(b[1:],x)))))) for x in F[t]]
bill,req,sh,ns={"dsflash":(105148,15.8,.133,1.14),"gptoss":(71550,28.1,.04,.35),"glmflash":(64942,11.1,.06,.25)}[m]; cs=bill*sh/ns; tc=[s*(1+.08*(req-1)) for s in size]
def rank(v):
    r=[0]*V
    for i,j in enumerate(sorted(range(V),key=lambda j:-v[j])): r[j]=i
    return r
K=["similar-task memory","keyword search","popularity","used-together"]; sc={k:{t:[x[i] for x in F[t]] for t in Q} for i,k in enumerate(K)}
sc["equal mix"]={t:[sum(1/(60+r[j]) for r in rk) for j in range(V)] for t in Q for rk in [[rank([x[i] for x in F[t]]) for i in range(4)]]}; sc["learned mix"]=pr
print(f"\n== {m}: {len(Q)} tasks; needed {need}, predictor misses {miss} ({miss/len(Q):.2f}/task) in {sum(bool(G[t]-P[t]) for t in Q)} tasks; list {sum(len(P[t]) for t in Q)/len(Q):.1f}; one search {cs:.0f} units, one extra tool {sorted(tc)[V//2]:.0f}; a perfect addition would save {100*miss/len(Q)*cs/bill:.1f}%"); res={}
for k,s in sc.items():
    row=[]
    for n in(1,2,3,5):
        h=c=0
        for t in Q: top=sorted(out[t],key=lambda j:-s[t][j])[:n]; h+=sum(j in G[t] for j in top); c+=sum(tc[j] for j in top)
        row.append((n,h,round(100*(h*cs-c)/len(Q)/bill,2)))
    res[k]=row; print(f"  {k:20s}","   ".join(f"+{n}: {h:2d}/{miss} net {x:+.1f}%" for n,h,x in row))
h=c=n=0
for t in Q:
    for j in out[t]:
        if pr[t][j]*cs>tc[j]: n+=1; h+=j in G[t]; c+=tc[j]
print(f"  priced rule: adds {n/len(Q):.2f}/task, finds {h}/{miss}, net {100*(h*cs-c)/len(Q)/bill:+.2f}%   mean weights "+str([round(sum(b[i] for b in B)/8,2) for i in range(6)]))
res["priced"]=[n,h,round(100*(h*cs-c)/len(Q)/bill,3)]; json.dump({"miss":miss,"need":need,"tasks":len(Q),"search_cost":cs,"res":res},open(M.W8/f"offline/combine-{m}.json","w"),indent=1)
