#!/usr/bin/env python3
"""WS8 deep analysis, causes (offline, no model request; exploratory, chosen after seeing the results): cache misses, repeat runs, when Recall helps, how tasks fail, login tokens copied by the model, calls per turn, noise, time.
  python3 -I tools/rq/ws8_deep_causes.py > inputs/rq/ws8/offline/deep-causes.txt      (note: inputs/rq/ws8/DEEP-ANALYSIS-2026-12-24.md)"""
import pathlib
__file__ = str(pathlib.Path(__file__).resolve().parent / "ws8_deep.py")
exec(open(__file__).read().split("\nif __name__")[0])

bl=lambda r:r["prompt"]-.92*(r["cached"] or 0)+4*r["completion"]
print("### A. new input: really new text vs text sent before but not served from the cache (share of bill); reasoning share of output")
for (m,a,l),D in R.items():
    if a not in("pol_nocon","pol_full","pol_mtool"): continue
    BB=sum(x["bill"] for x in D.values()); first=fresh=miss=pred=rea=out=0; perfect=0
    for x in D.values():
        pr=None
        for r in x["L"]:
            out+=r["completion"]; rea+=r["reasoning_tokens"] or 0; n=r["prompt"]-(r["cached"] or 0)
            if r["n_tools"]==0: pred+=n; continue
            if pr is None: first+=n
            else:
                new=max(0,r["prompt"]-pr); f=min(n,new); fresh+=f; miss+=n-f
            pr=r["prompt"]
    print(m,a,l,"first request %.0f%% new text %.0f%% cache misses %.0f%% | reasoning %.0f%% of output"%(100*first/BB,100*fresh/BB,100*.92*miss/BB,100*rea/max(1,out)), "| bill if no miss: %.3f"%(1-.92*miss/BB))
print("\n### B. v0 twice: what changed between the two runs (per task)")
for m in("ds","gl"):
    X,Y=R[m,"pol_nocon","t"],R[m,"pol_nocon","c"]; T=[t for t in Y if t in X]
    for k in("bill","req","prompt","cached","out","calls","chars","model_s"): print(m,k,round(sum(X[t][k] for t in T)/len(T)),"->",round(sum(Y[t][k] for t in T)/len(T)),end=" | ")
    c=sum(X[t]["cached"] for t in T)/sum(X[t]["prompt"] for t in T); eq=lambda Z:sum(Z[t]["prompt"]*(1-.92*c)+4*Z[t]["out"] for t in T); print("ratio at equal cache rate",round(eq(Y)/eq(X),3)); big=sorted(T,key=lambda t:-abs(Y[t]["bill"]-X[t]["bill"]))[:5]; print("   largest",[(t,round(X[t]["bill"]),round(Y[t]["bill"]),X[t]["ok"],Y[t]["ok"],X[t]["req"],Y[t]["req"]) for t in big],"w/o 3 largest",round(sum(Y[t]["bill"] for t in T if t not in big[:3])/sum(X[t]["bill"] for t in T if t not in big[:3]),3))
print("\n### C. Recall right list vs v0 (92 tasks): when does it help? groups")
def grp(m,A,Bs,T,lab):
    if len(T)>=5: r=boot(A,Bs,T,ratio("bill")); q=boot(A,Bs,T,ratio("req")); print("  ",m,lab,"n",len(T),"bill %.3f [%.3f, %.3f] turns %.3f"%(r[0],r[1],r[2],q[0]),"cheaper in %.0f%%"%(100*sum(A[t]["bill"]<Bs[t]["bill"] for t in T)/len(T)),"median ratio %.3f"%S.median(A[t]["bill"]/Bs[t]["bill"] for t in T))
for m in NAME:
    A,Bs=R[m,"pol_mtool","t"],R[m,"pol_nocon","t"]; T=[t for t in A if t in Bs]
    grp(m,A,Bs,[t for t in T if (A[t]["cov"] or 0)>=.999],"list has every needed tool"); grp(m,A,Bs,[t for t in T if (A[t]["cov"] or 0)<.999],"list misses a needed tool")
    q=sorted(T,key=lambda t:sum(R[m,a,"t"][t]["bill"] for a in("pol_mnote","pol_mproc") if t in R[m,a,"t"])); h=len(q)//2; grp(m,A,Bs,q[:h],"cheaper half (size judged by other runs)"); grp(m,A,Bs,q[h:],"dearer half")
    d={k:sum(A[t]["kinds"].get(k,0)-Bs[t]["kinds"].get(k,0) for t in T)/sum(Bs[t]["bill"] for t in T) for k in("predictor","search","login/setup","work","finish","text only","cut answer")}; print("   change by part, % of v0 bill:",{k:round(100*v,1) for k,v in d.items()})
print("\n### D. v1 against v0 in the compact run, change by part (% of v0 bill)")
for m in("ds","gl"):
    for a,b in(("pol_full","pol_nocon"),("pol_mwchk","pol_mwrong")):
        A,Bs=R[m,a,"c"],R[m,b,"c"]; T=[t for t in A if t in Bs]; print("  ",m,a,b,{k:round(100*sum(A[t]["kinds"].get(k,0)-Bs[t]["kinds"].get(k,0) for t in T)/sum(Bs[t]["bill"] for t in T),1) for k in("predictor","search","login/setup","work","finish","text only","cut answer")},"median ratio %.3f"%S.median(A[t]["bill"]/Bs[t]["bill"] for t in T),"cheaper in",sum(A[t]["bill"]<Bs[t]["bill"] for t in T))
print("\n### E. how tasks fail: checks failed (v0 and v1)")
def evf(tag,t):
    p=RUNS/tag/"evaluation.json"; 
    if not p.exists(): return ["graded offline"]
    e=json.load(open(p))["individual"].get(t,{}); return [f["requirement"].replace("\n"," ")[:110] for f in e.get("failures",[])]
def cls(F):
    s=" ".join(F).lower()
    if not F: return "none listed"
    if "graded offline" in s: return s
    a="answers match" in s; b="model changes match" in s or "records" in s or "added" in s or "updated" in s
    return "answer and data wrong" if a and b else "answer wrong" if a else "data wrong or missing"
for m in NAME:
    for a,l in(("pol_nocon","t"),("pol_mtool","t"))+((("pol_nocon","c"),("pol_full","c")) if m!="gp" else ()):
        F=[(t,x) for t,x in R[m,a,l].items() if not x["ok"]]; print(m,a,l,len(F),collections.Counter((x["end"],cls(evf(x["tag"],t))) for t,x in F).most_common())
        if m!="gp":
            for t,x in F: print("      ",t,x["end"],"turns",x["req"],"bill",round(x["bill"]),evf(x["tag"],t)[:2])

import datetime as DT
ts=lambda r:DT.datetime.strptime(r["ts"],"%Y-%m-%dT%H:%M:%SZ").timestamp()
print("### cache misses: how big, after what pause, by hour")
for m,l in(("ds","t"),("ds","c"),("gp","t"),("gl","t"),("gl","c")):
    tot=0; full=part=0; gap=collections.defaultdict(lambda:[0,0,0]); hr=collections.defaultdict(lambda:[0,0]); n=0
    for (mm,a,ll),D in R.items():
        if mm!=m or ll!=l or a in("pol_mwrong",): continue
        for x in D.values():
            pr=None; L=[r for r in x["L"] if r["n_tools"]]
            for r in L:
                if pr:
                    exp=pr["prompt"]; ms=max(0,exp-(r["cached"] or 0)); n+=1; big=ms>.5*exp; g=ts(r)-ts(pr)-(pr["latency_s"] or 0); k="<5s" if g<5 else "5-10s" if g<10 else "10-30s" if g<30 else ">30s"
                    gap[k][0]+=1; gap[k][1]+=big; gap[k][2]+=ms; h=hr[r["ts"][5:13]]; h[0]+=1; h[1]+=big; full+=big
                pr=r
    print(NAME[m],l,"requests",n,"with more than half of the known text missed: %.1f%%"%(100*full/n),{k:f"{v[0]} req, {100*v[1]/v[0]:.0f}% missed" for k,v in sorted(gap.items())}); print("    by hour (UTC):"," ".join(f"{k[3:]}:{100*v[1]/v[0]:.0f}%" for k,v in sorted(hr.items()) if v[0]>=25))

import re,os
def solve(X,y):
    n=len(X[0]); A=[[sum(a[i]*a[j] for a in X) for j in range(n)]+[sum(a[i]*b for a,b in zip(X,y))] for i in range(n)]
    for i in range(n):
        p=max(range(i,n),key=lambda r:abs(A[r][i])); A[i],A[p]=A[p],A[i]
        for r in range(n):
            if r!=i: f=A[r][i]/A[i][i]; A[r]=[u-f*v for u,v in zip(A[r],A[i])]
    return [A[i][n]/A[i][i] for i in range(n)]
def steps(tag,t):
    f=glob.glob(str(RUNS/tag/f"experiments/outputs/*/tasks/{t}/logs/environment_io.md"))
    if not f: return {}
    s=open(f[0],errors="replace").read(); S_=collections.defaultdict(list)
    for m in re.finditer(r"(?m)^### Environment Interaction (\d+)\.?(\d*)\s*\n-+\n```python\nprint\((\w+__\w+)\(\*\*(\{.*?\})\)\)\s*\n```",s,re.S):
        a=m[4]; k=re.search(r"'access_token': '([^']*)'",a); S_[int(m[1])].append((m[3],len(a),len(k[1]) if k else 0))
    return S_
print("### login tokens written by the model")
ex=None
for m in NAME:
    for a,l in(("pol_nocon","t"),("pol_full","c")):
        if (m,a,l) not in R: continue
        X=[];y=[];rows=[];chars=tk=nc=nt=0; per=[]
        for t,x in R[m,a,l].items():
            S_=steps(x["tag"],t); L=[r for r in x["L"] if r["n_tools"]]
            for i,r in enumerate(L):
                C=S_.get(i+1) or []
                k=[c for c in (r["tool_calls"] or [])]
                if not C or len(C)!=len(k) or [c[0] for c in C]!=list(k): continue
                o=r["completion"]-(r["reasoning_tokens"] or 0)
                T=sum(c[2] for c in C); O=sum(c[1]-c[2] for c in C)
                X.append([1,len(C),T,O]); y.append(o); rows.append((T,o,r["completion"],r)); nc+=len(C); nt+=sum(c[2]>0 for c in C)
                per+=[c[2] for c in C if c[2]]
        tot_bill=sum(x["bill"] for x in R[m,a,l].values()); allreq=sum(len([r for r in x["L"] if r["n_tools"]]) for x in R[m,a,l].values())
        if len(X)<30: print(m,a,"matched too few",len(X)); continue
        if all(u[1]==1 for u in X): b=solve([[u[0],u[2],u[3]] for u in X],y); b=[b[0],0,b[1],b[2]]
        else: b=solve(X,y)
        sav=0
        for t,x in R[m,a,l].items():
            S_=steps(x["tag"],t); L=[r for r in x["L"] if r["n_tools"]]
            for i,r in enumerate(L):
                q=sum(max(0,c[2]*b[2]-6) for c in (S_.get(i+1) or []) if c[2]); sav+=q*(4+(1 if i+1<len(L) else 0)+.08*max(0,len(L)-i-2))
        print("   if a short name stood in for the token: about %.0f%% of the whole bill (every copy: 4x when written, 1x when first re-sent, 0.08x on each later turn)"%(100*sav/tot_bill)) if False else None
        SAV=100*sav/sum(x["bill"] for x in R[m,a,l].values())
        tokout=sum(v[0]*b[2] for v in rows); mb=sum(bl["prompt"]-.92*(bl["cached"] or 0)+4*bl["completion"] for *_,bl in rows)
        yh=[sum(p*q for p,q in zip(u,b)) for u in X]; my=sum(y)/len(y); r2=1-sum((p-q)**2 for p,q in zip(y,yh))/sum((p-my)**2 for p in y)
        print(m,a,l,"matched requests",len(X),"of",allreq,"| coef (const, per call, per token-char, per other char)",[round(v,3) for v in b],"R2 %.2f"%r2,"| calls with login token %.0f%%, token length %d chars = about %d tokens"%(100*nt/nc,S.median(per),S.median(per)*b[2]),"| share of all output tokens %.0f%%, output cost alone as share of these requests' bill %.0f%%"%(100*tokout/sum(v[2] for v in rows),100*4*tokout/mb),"| all copies, input included: %.0f%% of the whole bill"%SAV)
print("\n### calls per turn, and outcome against the number of calls a task needs")
for m in NAME:
    D=R[m,"pol_nocon","t"]; k=collections.Counter()
    for x in D.values():
        for r in x["L"]:
            if r["n_tools"] and r["tool_calls"]: k[min(10,len(r["tool_calls"]))]+=1
    n=sum(k.values()); print(NAME[m],"calls per turn: 1: %.0f%%, 2-4: %.0f%%, 5-9: %.0f%%, 10+: %.0f%%"%tuple(100*v/n for v in(k[1],k[2]+k[3]+k[4],sum(k[i] for i in range(5,10)),k[10])))
ref=R["ds","pol_nocon","t"]; g=R["gp","pol_nocon","t"]; gl=R["gl","pol_nocon","t"]
for lo,hi in((0,15),(16,30),(31,60),(61,9999)):
    T=[t for t in g if t in ref and lo<=ref[t]["calls"]<=hi]
    if T: print(f"tasks where DeepSeek made {lo}-{hi} calls: n {len(T)} solved gpt-oss {sum(g[t]['ok'] for t in T)}, GLM {sum(gl[t]['ok'] for t in T)}, DeepSeek {sum(ref[t]['ok'] for t in T)} | gpt-oss calls {S.mean(g[t]['calls'] for t in T):.0f}, turns {S.mean(g[t]['req'] for t in T):.0f}, step cap {sum(g[t]['end']=='step_cap' for t in T)}")
print("\n### Recall and v1 if the server never lost the cache (every request finds the previous request's text)")
def ideal(x):
    b=0;pr=0
    for r in x["L"]:
        c=(r["cached"] or 0)
        if r["n_tools"]: c=max(c,pr); pr=r["prompt"]
        b+=r["prompt"]-.92*min(c,r["prompt"])+4*r["completion"]
    return b
for m in NAME:
    for a,b,l in(("pol_mtool","pol_nocon","t"),("pol_mproc","pol_nocon","t"),("pol_mwrong","pol_nocon","t"),("pol_full","pol_nocon","c")):
        if (m,a,l) not in R: continue
        A,Z=R[m,a,l],R[m,b,l]; T=[t for t in A if t in Z]; I=lambda D:{t:{"i":ideal(D[t])} for t in T}; r=boot(I(A),I(Z),T,ratio("i")); q=boot(A,Z,T,ratio("bill")); print(m,a,l,"measured %.3f [%.3f, %.3f]"%q[:3],"no lost cache %.3f [%.3f, %.3f]"%r[:3])
if "ds": 
    A,Z=R["ds","pol_nocon","t"],R["ds","pol_nocon","c"]; T=list(Z); print("DeepSeek v0 twice, no lost cache",round(sum(ideal(Z[t]) for t in T)/sum(ideal(A[t]) for t in T),3))

print("### gpt-oss: total output fitted on token characters and other argument characters (one call per turn)")
X=[];y=[]; rows=[]
for t,x in R["gp","pol_nocon","t"].items():
    S_=steps(x["tag"],t); L=[r for r in x["L"] if r["n_tools"]]
    for i,r in enumerate(L):
        C=S_.get(i+1) or []
        if len(C)==1 and list(r["tool_calls"] or [])==[C[0][0]]: X.append([1,C[0][2],C[0][1]-C[0][2]]); y.append(r["completion"]); rows.append((t,i,len(L),C[0][2],r["completion"]))
b=solve(X,y); tot=sum(x["bill"] for x in R["gp","pol_nocon","t"].values()); print("coef",[round(v,3) for v in b],"token of 153 chars =",round(153*b[1]),"| output share %.0f%%"%(100*sum(r[3]*b[1] for r in rows)/sum(y)),"| all copies %.0f%% of the bill"%(100*sum(max(0,r[3]*b[1]-6)*(4+(r[1]+1<r[2])+.08*max(0,r[2]-r[1]-2)) for r in rows if r[3])/tot))
print("\n### tasks finished but wrong: was a needed tool never called? how much work was done against a solved run of another model")
best={}
for m in("ds","gl"):
    for t,x in R[m,"pol_nocon","t"].items():
        if x["ok"]: best.setdefault(t,[]).append(x["calls"])
for m in NAME:
    F=[(t,x) for t,x in R[m,"pol_nocon","t"].items() if not x["ok"] and x["end"]=="completed_called"]; G=[(t,x) for t,x in R[m,"pol_nocon","t"].items() if x["ok"]]
    q=lambda Z:[x["calls"]/min(best[t]) for t,x in Z if t in best]
    print(NAME[m],"finished but wrong",len(F),"with a needed tool never called",sum(bool(set(x["needed"])-set(x["called"])) for t,x in F),"| calls relative to the leanest solved run: wrong",round(S.median(q(F)),2) if q(F) else None,"solved",round(S.median(q(G)),2),"| solved runs that also skip a listed needed tool",sum(bool(set(x["needed"])-set(x["called"])) for t,x in G),"of",len(G))
c=collections.Counter()
for t,x in R["gp","pol_nocon","t"].items():
    if not x["ok"] and x["end"]=="completed_called":
        for f in (json.load(open(RUNS/x["tag"]/"evaluation.json"))["individual"].get(t,{}).get("failures",[]) if (RUNS/x["tag"]/"evaluation.json").exists() else [])[:1]: c[f["requirement"].replace("\n"," ")[:75]]+=1
print(c.most_common(12))
print("\n### loops at the 50-turn limit: the most repeated tool")
for m in NAME:
    c=collections.Counter(); n=0
    for t,x in R[m,"pol_nocon","t"].items():
        if x["end"]=="step_cap": n+=1; k=collections.Counter(q for r in x["L"] for q in set(r["tool_calls"] or [])); c[k.most_common(1)[0][0]]+=1
    print(NAME[m],n,c.most_common(6))
print("\n### noise: sum ratio against geometric mean of per-task ratios")
for m,a,l,bb,lb in(("ds","pol_nocon","c","pol_nocon","t"),("gl","pol_nocon","c","pol_nocon","t"),("ds","pol_full","c","pol_nocon","c"),("gl","pol_full","c","pol_nocon","c"),("ds","pol_mtool","t","pol_nocon","t"),("gp","pol_mtool","t","pol_nocon","t"),("gl","pol_mtool","t","pol_nocon","t"),("ds","pol_mproc","t","pol_nocon","t"),("gp","pol_mproc","t","pol_nocon","t"),("gl","pol_mproc","t","pol_nocon","t")):
    A,Z=R[m,a,l],R[m,bb,lb]; T=[t for t in A if t in Z]; f=lambda P:math.exp(sum(math.log(p["bill"]/q["bill"]) for p,q in P)/len(P)); r=boot(A,Z,T,f); sd=S.pstdev([math.log(A[t]["bill"]/Z[t]["bill"]) for t in T]); print(NAME[m],a,l,"typical-task ratio %.3f [%.3f, %.3f]"%r[:3],"sum ratio %.3f"%boot(A,Z,T,ratio("bill"))[0],"sd log %.2f -> tasks for 10%%: %d, 5%%: %d"%(sd,math.ceil((2.8*sd/.105)**2),math.ceil((2.8*sd/.051)**2)))
print("\n### time: model seconds per task and per turn (the rest of the wall time is our own request spacing)")
for k in(("ds","pol_nocon","c"),("ds","pol_full","c"),("gp","pol_nocon","t"),("gl","pol_nocon","c"),("gl","pol_full","c"),("gl","pol_mwrong","c"),("gl","pol_mwchk","c")):
    D=R[k]; v=sorted(x["model_s"] for x in D.values()); print(k,"median task %.0f s, slowest %.0f s, per turn %.1f s, output tokens per second %.0f"%(S.median(v),v[-1],sum(v)/sum(x["req"] for x in D.values()),sum(x["out"] for x in D.values())/sum(v)))
