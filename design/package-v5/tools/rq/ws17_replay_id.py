"""Phase 3.5 (AUTH-097): replay at the critical step. State = the stored request of a version 3 run in which the last message is the first refusal of an id the agent did not have ("does not exist / belong"), all three models, every such run, no choice by outcome.
  ASIS  the stored refusal            NAMED  the same refusal plus one line naming the tool(s) of that app that list this id (found from the tool catalogue by the id's name, no hand-written table)
Measured: the next calls contain a listing tool of that app for this id (directly, through tools__call, or a search that asks for it). Part 2: the wording question for ws17_lookalike's runs, its own description instead of my words.
Prediction written before: ASIS below half, NAMED at least 8 of 10; in part 2 at least 6 of 7 right."""
import json,os,sys,re,glob,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws17_lookalike_pick as L
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M={"ds":"deepseek-ai/DeepSeek-V4.1-Flash","gl":"zai-org/GLM-5.3-Flash","gp":"openai/gpt-oss-120b"}
D=json.load(open(C.P+"rq/ws16/live/defs.json")); NAMES=list(D) if isinstance(D,dict) else [z["function"]["name"] for z in D]; nm=lambda z:z["function"]["name"]
def listers(app,ids): return [d for y in ids for d in NAMES if re.search(rf"^{app}__(show|search)_(\w+_)?{y}(s|es)?$",d) and not d.endswith(f"show_{y}")]
def states():
    out=[]
    for m in M:
        seen=set()
        for run in("runs-ws14","runs-ws15"):
            for f in sorted(glob.glob(f"{C.L}{run}/sc{m}*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
                t=f.split("/tasks/")[1].split("/")[0]
                if (m,t) in seen: continue
                for l in open(f):
                    if "Real Task Instruction" not in l: continue
                    x=json.loads(l)["input"]; ms=x["messages"]; k=len(ms)-1; hit=None
                    while k>=0 and ms[k].get("role")=="tool":
                        if re.search(r"does not (exist|belong)",str(ms[k].get("content"))): hit=k
                        k-=1
                    if hit is None: continue
                    c=next((c for c in ms[k].get("tool_calls") or [] if c["id"]==ms[hit]["tool_call_id"]),None)
                    if not c: break
                    n,a=nm(c),c["function"]["arguments"] or "{}"
                    if n=="tools__call":
                        try: j=json.loads(a); n=j["name"]; a=json.dumps(j.get("arguments"))
                        except Exception: break
                    ls=listers(n.split("__")[0],re.findall(r'"(\w+)_id"',a)); had=json.dumps([q.get("tool_calls") for q in ms if q.get("tool_calls")])
                    ls=[z for z in dict.fromkeys(ls)]
                    if ls and not any(z in had for z in ls): seen.add((m,t)); out.append((m,t,n,ls,x,hit))
                    break
    return out
def post(m,ms,tools):
    b={"model":M[m],"messages":ms,"tools":tools,"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    return json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))["choices"][0]["message"]
def ask(j):
    m,t,n,ls,x,h,k=j; ms=[dict(q) for q in x["messages"]]
    if k=="NAMED": ms[h]["content"]=str(ms[h]["content"])+f"\nThe id must come from an earlier answer. Tools of {n.split('__')[0]} that list it: {', '.join(ls[:3])}."
    try: r=post(m,ms,x["tools"])
    except Exception as e: return m,t,n,k,None,type(e).__name__
    c=[(nm(z),z["function"]["arguments"] or "") for z in r.get("tool_calls") or []]; return m,t,n,k,any(z==a or z in b for z in ls for a,b in c),[(a,b[:70]) for a,b in c][:2]
def word(j):
    t,x=j; d=next(z["function"]["description"] for z in x["tools"] if nm(z)==L.A)
    try: r=post("gp",x["messages"]+[{"role":"user","content":f"Before you continue: do not call a function. Which of your functions in the app amazon does this: \"{d}\" Write its exact name, or 'none' if you have no such function."}],x["tools"])
    except Exception as e: return t,None,type(e).__name__
    return t,bool(re.search(rf"\b{L.A}\b",r.get("content") or "")),(r.get("content") or "")[:60]
if __name__=="__main__":
    S=states(); J=[(*s,k) for s in S for k in("ASIS","NAMED")]
    with cf.ThreadPoolExecutor(6) as p: O=list(p.map(ask,J)); W=list(p.map(word,L.pick()[0]))
    json.dump({"replay":O,"word":W},open(C.P+"rq/ws17/live-replay-id.json","w"),indent=1)
    for m in M:
        for k in("ASIS","NAMED"): z=[o for o in O if o[0]==m and o[3]==k]; print(m,k,"goes to the listing tool",sum(o[4] is True for o in z),"of",sum(o[4] is not None for o in z),"errors",sum(o[4] is None for o in z))
    for o in O:
        if o[4] is not True: print("  ",o[0],o[1],o[2],o[3],o[5])
    print("WORDING, own description:",sum(w[1] is True for w in W),"of",len(W),W)
