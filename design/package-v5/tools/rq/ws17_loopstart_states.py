"""The states of ws17_loopstart.py, for import."""
import json,sys,collections,glob
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_or_names as N
def st(ns=(1,2)):
    out=[]
    for t in("4ac4a8d_1","5238afc_1","66b7899_2","7238049_2","988af8e_1","76f2c72_1","76f2c72_2"):
        F=[f for r in("runs-ws15","runs-ws14") for f in glob.glob(f"{C.L}{r}/scgl*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")][0]
        q=[json.loads(l) for l in open(F) if "Real Task Instruction" in l]; q=[x for x in q if x.get("output")]; M=[x["output"]["choices"][0]["message"] for x in q]
        ks=[N.key([(z["function"]["name"],z["function"]["arguments"] or "") for z in m.get("tool_calls") or []]) for m in M]; k=collections.Counter(k for k in ks if k!="[]").most_common(1)[0][0]; ii=[i for i,z in enumerate(ks) if z==k]
        for n in ns: out.append((t,n,q[ii[n]]["input"],k))
    return out
