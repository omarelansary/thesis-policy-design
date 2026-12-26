"""Phase 3.5 (AUTH-097): why is a listing tool in view overlooked? Every gpt-oss run of version 3 in which amazon__show_payment_cards was in the list, never run, and supervisor__show_payment_cards had been read (chosen by this state, not by outcome; at most 16, by hash).
Same question at the last request, three histories:  ASIS  |  NOCARDS: the exchange with supervisor__show_payment_cards taken out  |  CONTROL: another supervisor/login exchange taken out instead.
Prediction written before: if the same-named tool of the other app masks it, NOCARDS is right more often than ASIS, and CONTROL is like ASIS. If all three are alike, the look-alike is not the cause."""
import json,os,sys,re,glob,hashlib,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); hs=lambda s:hashlib.sha256(("look|"+s).encode()).hexdigest(); nm=lambda z:z["function"]["name"]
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
def ask(j):
    t,k,x,ms=j; b={"model":"openai/gpt-oss-120b","messages":ms+[Q],"tools":x["tools"],"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))
    except Exception as e: return t,k,None,f"error {type(e).__name__}"
    a=(r["choices"][0]["message"].get("content") or "")+str([nm(c) for c in r["choices"][0]["message"].get("tool_calls") or []]); return t,k,A in a,a[:110].replace("\n"," ")
P,n=pick(); J=[]
for t,x in P:
    a,na=drop(x["messages"],lambda n,g:S in n+g); b,nb=drop(x["messages"],lambda n,g:(n.startswith("supervisor__show") or "supervisor__show" in g) and S not in n+g)
    J+=[(t,"ASIS",x,x["messages"]),(t,"NOCARDS",x,a)]+([(t,"CONTROL",x,b)] if nb else [])
with cf.ThreadPoolExecutor(5) as p: O=list(p.map(ask,J))
json.dump(O,open(C.P+"rq/ws17/live-lookalike.json","w"),indent=1); print("runs in this state",n,"asked",len(P))
for k in("ASIS","NOCARDS","CONTROL"): z=[o for o in O if o[1]==k]; print(k,"right",sum(o[2] is True for o in z),"of",sum(o[2] is not None for o in z),"errors",sum(o[2] is None for o in z))
for t,_ in P: print("  ",t,{o[1]:(o[2],o[3][:50]) for o in O if o[0]==t})
