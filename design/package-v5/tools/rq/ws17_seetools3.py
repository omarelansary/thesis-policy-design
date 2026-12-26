"""Phase 3.5 (AUTH-097), 84 requests: the test of ws17_seetools2 on a fair sample. 14 stored gpt-oss runs of version 3 with 12 or more steps, drawn by hash, not by outcome; in each one listed app tool, drawn by hash, that the run had not used so far.
Question: which of your functions does this: <its own description>? EARLY = first real step, LATE = the 12th step or later (last request). Same requests to three models.
Prediction written before: gpt-oss worse late than early; DeepSeek and GLM no difference."""
import json,os,sys,re,glob,hashlib,collections,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M={"ds":"deepseek-ai/DeepSeek-V4.1-Flash","gl":"zai-org/GLM-5.3-Flash","gp":"openai/gpt-oss-120b"}
hs=lambda s:hashlib.sha256(("see3|"+s).encode()).hexdigest(); nm=lambda z:z["function"]["name"]
def pick():
    out=[]; F=[f for run in("runs-ws14","runs-ws15") for f in glob.glob(f"{C.L}{run}/scgp*m3_rabk*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
    for f in sorted(F,key=lambda f:hs(f.split("/tasks/")[1].split("/")[0])):
        t=f.split("/tasks/")[1].split("/")[0]
        if any(o[0].split("_")[0]==t.split("_")[0] for o in out): continue
        q=[json.loads(l)["input"] for l in open(f) if "Real Task Instruction" in l]
        if len(q)<12: continue
        last=q[-1]; used=json.dumps([m.get("tool_calls") for m in last["messages"] if m.get("tool_calls")]); c=[z for z in last["tools"] if not nm(z).startswith(("supervisor__","tools__")) and not nm(z).endswith("__login") and nm(z) not in used]
        if not c: continue
        z=min(c,key=lambda z:hs(t+nm(z))); out.append((t,z,q[0],last))
        if len(out)==14: return out
    return out
def ask(j):
    m,t,z,k,x=j; q=f"Before you continue: do not call a function. Which of your functions in the app {nm(z).split('__')[0]} does this: \"{z['function']['description']}\" Write its exact name, or 'none' if you have no such function."
    b={"model":M[m],"messages":x["messages"]+[{"role":"user","content":q}],"tools":x["tools"],"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))
    except Exception as e: return m,t,nm(z),k,None,f"error {type(e).__name__}",0
    a=(r["choices"][0]["message"].get("content") or "")+str([c["function"]["name"] for c in r["choices"][0]["message"].get("tool_calls") or []]); return m,t,nm(z),k,bool(re.search(rf"\b{nm(z)}\b",a)),a[:90].replace("\n"," "),r["usage"]["prompt_tokens"]
S=pick(); J={m:[(m,t,z,k,x) for t,z,e,l in S for k,x in(("EARLY",e),("LATE",l))] for m in M}
def run(m):
    with cf.ThreadPoolExecutor(4) as p: return list(p.map(ask,J[m]))
with cf.ThreadPoolExecutor(3) as p: O=[o for r in p.map(run,M) for o in r]
json.dump(O,open(C.P+"rq/ws17/live-seetools3.json","w"),indent=1); print(len(S),"runs",[s[0] for s in S])
for m in M:
    for k in("EARLY","LATE"): z=[o for o in O if o[0]==m and o[3]==k]; print(m,k,sum(o[4] is True for o in z),"of",sum(o[4] is not None for o in z),"errors",sum(o[4] is None for o in z),"tokens mean",round(sum(o[6] for o in z)/max(1,len(z))),"wrong:",[(o[2],o[5][:45]) for o in z if o[4] is False][:9])
