"""The choice of runs of ws17_lookalike.py, for import."""
import json,os,sys,re,glob,hashlib,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
hs=lambda s:hashlib.sha256(("look|"+s).encode()).hexdigest(); nm=lambda z:z["function"]["name"]
A,S="amazon__show_payment_cards","supervisor__show_payment_cards"
Q={"role":"user","content":"Before you continue: do not call a function. Which of your functions could list my amazon payment cards with their ids? Write the exact names, or 'none'."}
def real(ms): return max(i for i,q in enumerate(ms) if q.get("role")=="user" and "Real Task Instruction" in str(q.get("content")))
def drop(ms,pred):
    i0=real(ms); ids=[]
    for q in ms[i0:]:
        for c in q.get("tool_calls") or []:
            if pred(nm(c),c["function"]["arguments"] or ""): ids.append(c["id"])
    out=ms[:i0]
    for q in ms[i0:]:
        if q.get("role")=="tool" and q.get("tool_call_id") in ids: continue
        if q.get("tool_calls") and any(c["id"] in ids for c in q["tool_calls"]):
            k=[c for c in q["tool_calls"] if c["id"] not in ids]
            if not k: continue
            q={**q,"tool_calls":k}
        out.append(q)
    return out,len(ids)
def pick():
    out=[]; n=0
    F=[f for run in("runs-ws14","runs-ws15") for f in glob.glob(f"{C.L}{run}/scgp*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
    for f in sorted(F,key=lambda f:hs(f.split("/tasks/")[1].split("/")[0])):
        l=None
        for x in open(f):
            if "Real Task Instruction" in x: l=x
        if not l: continue
        x=json.loads(l)["input"]; c=[(nm(z),z["function"]["arguments"] or "") for q in x["messages"][real(x["messages"]):] for z in q.get("tool_calls") or []]
        if A not in [nm(z) for z in x["tools"]] or any(A in a+b for a,b in c) or not any(S in a+b for a,b in c): continue
        n+=1; out.append((f.split("/tasks/")[1].split("/")[0],x))
    return out[:16],n
