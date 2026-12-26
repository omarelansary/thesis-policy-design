"""Phase 3.5 (AUTH-098), number 7: how does a loop start? The 7 looping GLM runs, request before the FIRST repeat (and before the second), university's server.
  ASIS  stored request | ALLTOOLS  the same with every tool of the apps in use in the `tools` field
Prediction written before: if GLM can only send listed names, ALLTOOLS sends something else in most runs whose thought names a tool that was not listed, and changes little where the wanted tool was listed."""
import json,sys,re,collections,concurrent.futures as cf,glob
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X, ws17_census as C, ws17_or_names as N
D=json.load(open(X.B+"rq/ws16/live/defs.json"))
def st():
    out=[]
    for t in("4ac4a8d_1","5238afc_1","66b7899_2","7238049_2","988af8e_1","76f2c72_1","76f2c72_2"):
        F=[f for r in("runs-ws15","runs-ws14") for f in glob.glob(f"{C.L}{r}/scgl*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")][0]
        q=[json.loads(l) for l in open(F) if "Real Task Instruction" in l]; q=[x for x in q if x.get("output")]; M=[x["output"]["choices"][0]["message"] for x in q]
        ks=[N.key([(z["function"]["name"],z["function"]["arguments"] or "") for z in m.get("tool_calls") or []]) for m in M]; k=collections.Counter(k for k in ks if k!="[]").most_common(1)[0][0]; ii=[i for i,z in enumerate(ks) if z==k]
        for n in(1,2): out.append((t,n,q[ii[n]]["input"],k,(M[ii[n]].get("reasoning_content") or M[ii[n]].get("content") or "")[-330:].replace("\n"," "),ii))
    return out
def ask(j):
    s,k=j; t,n,x,key,_,_=s; tl=x["tools"]
    if k=="ALLTOOLS": h={z["function"]["name"] for z in tl}; ap={a.split("__")[0] for a in h}-{"supervisor","tools"}; tl=tl+[D[d] for d in D if d.split("__")[0] in ap and d not in h]
    r=X.post("gl","scads",x["messages"],tl); new=[a for a,_ in r.get("calls",[]) if a not in {z["function"]["name"] for z in x["tools"]}]
    return t,n,k,r.get("err") or("same step" if N.key(r["calls"])==key else "no call" if not r["calls"] else "newly listed tool" if new else "other step"),[a for a,_ in r.get("calls",[])][:3]
S=st()
for t,n,x,k,w,ii in S:
    if n==1: print("##",t,"repeats at",ii[:5],"of tools",len(x["tools"]),"| THOUGHT:",w)
with cf.ThreadPoolExecutor(7) as p: O=list(p.map(ask,[(s,k) for s in S for k in("ASIS","ALLTOOLS")]))
json.dump(O,open(X.B+"rq/ws17/live-loopstart.json","w"),indent=1)
for k in("ASIS","ALLTOOLS"): print(k,dict(collections.Counter(o[3] for o in O if o[2]==k)))
[print("  ",*o) for o in O]
