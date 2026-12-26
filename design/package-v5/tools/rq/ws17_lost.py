"""Phase 3.5, number 14: text sent before but billed as new. When does it happen: cached 0, or a cut at some point; after how long a pause; which runs. Trace files of default, v0 (December) and v3 (now), held-out part 1, and all arms of the practice runs of version 3 (same days)."""
import json,glob,collections,os,sys,statistics as st
import ws10_analyze as Z, ws15_analyze as W
from multiprocessing import Pool
def one(d):
    g=collections.defaultdict(list); b=os.path.basename(d)
    try:
        for l in open(d+"/trace/calls.jsonl"):
            r=json.loads(l)
            if r["status"]=="ok": g[r["task"]].append(r)
    except Exception: return None
    o=collections.Counter(); ex=[]
    for t,q in g.items():
        o["runs"]+=1
        for i in range(1,len(q)):
            p,c,pp=q[i]["prompt"],q[i]["cached"] or 0,q[i-1]["prompt"]; lost=max(0,min(p,pp)-c); o["steps"]+=1; o["sent before"]+=pp; o["lost"]+=lost
            if lost>600:
                k="zero" if c==0 else "same as first request or less" if c<=q[0]["prompt"]+64 else "cut later"; o["big "+k]+=1; o["lost "+k]+=lost; ex.append((t,i,p,c,pp))
    return b,o,ex[:3]
if __name__=="__main__":
    r=next(open(glob.glob(str(W.RUNS/"scgp*"))[0]+"/trace/calls.jsonl")); print("fields",{k:(v if len(str(v))<60 else "…") for k,v in json.loads(r).items()})
    D=[(n,d) for n,b in(("Dec",W.OLD),("now h1",W.RUNS),("now practice",W.RUNS.parent/"runs-ws14")) for d in glob.glob(str(b/"sc*"))]
    with Pool(4) as p: R=p.map(one,[d for _,d in D],chunksize=4)
    S=collections.defaultdict(collections.Counter); E=collections.defaultdict(list)
    for (n,_),x in zip(D,R):
        if not x: continue
        b=x[0].split("-"); k=(b[0],n,[z for z in b if z.startswith(("a1","pol","m2","m3"))][0] if any(z.startswith(("a1","pol","m2","m3")) for z in b) else x[0]); S[k]+=x[1]; E[k]+=x[2]
    for k in sorted(S): o=S[k]; print(*k,"runs",o["runs"],"lost % of text sent before",round(100*o["lost"]/max(1,o["sent before"]),1),"| big losses per 100 steps",{z[4:]:round(100*v/o["steps"],1) for z,v in o.items() if z.startswith("big ")},E[k][:2])
