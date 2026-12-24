#!/usr/bin/env python3
"""WS8: how much each candidate module could remove from v0's bill, on recorded development runs with behaviour held fixed (offline; ceilings that overlap, not savings).
  python3 -I tools/rq/ws8_module_room.py > inputs/rq/ws8/offline/module-room.txt"""
import pathlib
H_ = pathlib.Path(__file__).resolve().parent; __file__ = str(H_ / "ws8_deep.py")
exec(open(__file__).read().split("\nif __name__")[0])
c=open(H_ / "ws8_deep_causes.py").read()
import re,os
exec(c[c.index("def solve("):c.index('print("### login tokens written')])
def results(tag,t):
    f=glob.glob(str(RUNS/tag/f"experiments/outputs/*/tasks/{t}/logs/environment_io.md")); O=collections.defaultdict(list)
    if not f: return O
    p=re.split(r"(?m)^### Environment Interaction (\d+)\.?(\d*)\s*\n",open(f[0],errors="replace").read())
    for i in range(1,len(p),3):
        m=re.search(r"print\((\w+__\w+)\(\*\*(\{.*?\})\)\)\s*\n```",p[i+2],re.S)
        if m: O[int(p[i])].append((m[1],p[i+2][m.end():].replace("```","").strip()))
    return O
if True:
  for m,a,l in(("ds","pol_nocon","t"),("ds","pol_nocon","c"),("gp","pol_nocon","t"),("gl","pol_nocon","t"),("gl","pol_nocon","c")):
    D=R[m,a,l]; BB=sum(x["bill"] for x in D.values()); X=[];y=[]; data=[]
    for t,x in D.items():
        O=results(x["tag"],t); L=[r for r in x["L"] if r["n_tools"]]
        for i,r in enumerate(L[:-1]):
            c=sum(len(q[1]) for q in O.get(i+1,[])); new=L[i+1]["prompt"]-r["prompt"]-(r["completion"]-(r["reasoning_tokens"] or 0) if m!="gp" else 0)
            data.append((t,i,len(L),c,O.get(i+1,[])))
            if c>200: X.append([1,c]); y.append(new)
    b=solve(X,y); by=collections.Counter(); tot=big=n=0
    for t,i,LL,c,O in data:
        w=1+.08*max(0,LL-i-2)
        for name,txt in O: v=len(txt)*b[1]*w; by[name]+=v; tot+=v; n+=1; big+=v if len(txt)>4000 else 0
    print(NAME[m],l,"tokens per result char %.2f"%b[1],"| tool results %.0f%% of the bill (first sent + re-sent cached)"%(100*tot/BB),"| from results over 4,000 chars %.0f%%"%(100*big/BB),"| results",n,"| top",[(k,"%.0f%%"%(100*v/BB)) for k,v in by.most_common(7)])

import ast
def J(t):
    for f in(json.loads,ast.literal_eval):
        try: return f(t)
        except Exception: pass
    return None
def table(o):   # lossless: a list of equal records becomes one header and rows
    if isinstance(o,list) and len(o)>1 and all(isinstance(v,dict) for v in o) and len({tuple(v) for v in o})==1:
        return json.dumps(list(o[0]),separators=(",",":"),ensure_ascii=False)+"\n"+"\n".join(json.dumps(list(v.values()),separators=(",",":"),ensure_ascii=False) for v in o)
    return json.dumps(o,separators=(",",":"),ensure_ascii=False)
def leaves(o,k=""):
    if isinstance(o,dict):
        for a,v in o.items(): yield from leaves(v,a)
    elif isinstance(o,list):
        for v in o: yield from leaves(v,k)
    else: yield k,o
TOK={"ds":.768,"gp":.514,"gl":.70}; RC={"ds":.37,"gp":.40,"gl":.41}
for m,a,l in(("ds","pol_nocon","t"),("ds","pol_nocon","c"),("gp","pol_nocon","t"),("gl","pol_nocon","t"),("gl","pol_nocon","c")):
    D=R[m,a,l]; BB=sum(x["bill"] for x in D.values()); sv=collections.Counter(); ch=collections.Counter(); turns=rem=0; dup=0
    for t,x in D.items():
        O=results(x["tag"],t); A=steps(x["tag"],t); L=[r for r in x["L"] if r["n_tools"]]; n=len(L); turns+=n; seen=set()
        args=[" ".join(open(f,errors="replace").read()) if 0 else "" for f in[]]
        f=glob.glob(str(RUNS/x["tag"]/f"experiments/outputs/*/tasks/{t}/logs/environment_io.md")); raw=open(f[0],errors="replace").read() if f else ""
        AR={int(q[1]):"" for q in re.finditer(r"(?m)^### Environment Interaction (\d+)",raw)}
        for q in re.finditer(r"(?m)^### Environment Interaction (\d+)\.?(\d*)\s*\n-+\n```python\nprint\((\w+__\w+)\(\*\*(\{.*?\})\)\)\s*\n```",raw,re.S): AR[int(q[1])]=AR.get(int(q[1]),"")+" "+re.sub(r"'access_token': '[^']*'","",q[4])
        ks=sorted(AR); later={}; acc=""
        for k in reversed(ks): later[k]=acc; acc+=AR[k]
        for i in range(n):
            w4=4+(i+1<n)+.08*max(0,n-i-2); w=(i+1<n)+.08*max(0,n-i-2)
            sv["login token"]+=sum(max(0,c[2]*TOK[m]-6) for c in A.get(i+1,[]) if c[2])*w4
            for name,txt in O.get(i+1,[]):
                o=J(txt); c=len(txt); ch["all"]+=c
                if (name,txt) in seen and c>200: dup+=c*RC[m]*w
                seen.add((name,txt))
                if o is None or not isinstance(o,(dict,list)): ch["unparsed"]+=c; continue
                tb=min(c,len(table(o))); ch["table"]+=c-tb; sv["compact form"]+=max(0,c-tb)*.45*RC[m]*w      # white space and repeated keys are cheap characters: 0.45 of the average token rate is assumed
                if c>1500:
                    lt=later.get(i+1,""); keep=sum(len(str(v))+4 for k,v in leaves(o) if (len(str(v))>3 and str(v) in lt)); sv["values never used in a later call"]+=max(0,c-keep)*RC[m]*w
        # runs of turns that only call one and the same tool
        T=[set(r["tool_calls"] or ["-"]) for r in L]; i=0
        while i<n:
            j=i
            while j+1<n and len(T[i])==1 and T[j+1]==T[i] and "-" not in T[i] and not any(q.startswith("tools__") for q in T[i]): j+=1
            for k in range(i+1,j+1): rem+=1; r=L[k]; sv["same-tool turns merged"]+=.08*r["prompt"]+4*(15+(r["reasoning_tokens"] or 0 if m!="gp" else 60))
            i=j+1
        sv["repeated identical results"]=dup
    print(NAME[m],l,{k:"%.1f%%"%(100*v/BB) for k,v in sv.items()},"| turns",turns,"mergeable %.0f%%"%(100*rem/turns),"| chars saved by the compact form %.0f%%"%(100*ch["table"]/ch["all"]),"unparsed %.0f%%"%(100*ch["unparsed"]/ch["all"]))

def r2(X,y):
    b=solve(X,y); my=S.mean(y); return 1-sum((q-sum(p*c for p,c in zip(u,b)))**2 for u,q in zip(X,y))/sum((q-my)**2 for q in y)
for m,l in(("ds","t"),("gp","t"),("gl","t")):
    D=list(R[m,"pol_nocon",l].values()); y=[math.log(x["bill"]) for x in D]; t=[math.log(x["req"]) for x in D]; o=[math.log(1+x["chars"]/max(1,x["calls"])) for x in D]; tot=[math.log(1+x["chars"]) for x in D]
    print(NAME[m],"share of the spread in log bill explained by: turns %.2f | average result size %.2f | total result text %.2f | turns + total result text %.2f"%(r2([[1,a] for a in t],y),r2([[1,a] for a in o],y),r2([[1,a] for a in tot],y),r2([[1,a,b] for a,b in zip(t,tot)],y)))
