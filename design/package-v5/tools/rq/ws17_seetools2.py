"""Phase 3.5 (AUTH-097), 24 requests: same question, same tool list, three models. EARLY = the request of the first real step (tutorial examples in it, no own steps); LATE = just before the first order. Runs of gpt-oss.
Prediction written before: gpt-oss right early, wrong late; DeepSeek and GLM right in both. If EARLY is already wrong, the cause is the tutorial in front, not the length."""
import json,os,sys,re,glob,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M={"ds":"deepseek-ai/DeepSeek-V4.1-Flash","gl":"zai-org/GLM-5.3-Flash","gp":"openai/gpt-oss-120b"}
Q={"role":"user","content":"Before you continue: do not call a function. Which of your functions could list my amazon payment cards with their ids? Write the exact names, or 'none'."}
def load(t):
    for run in("runs-ws15","runs-ws14"):
        for f in glob.glob(f"{C.L}{run}/scgp*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"):
            q=[json.loads(l) for l in open(f) if "Real Task Instruction" in l]
            for x in q:
                if x.get("output") and any("place_order" in z["function"]["name"]+z["function"]["arguments"] for z in x["output"]["choices"][0]["message"].get("tool_calls") or []): return q[0]["input"],x["input"]
def ask(j):
    m,t,k,x=j; b={"model":M[m],"messages":x["messages"]+[Q],"tools":x["tools"],"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":2500}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))
    except Exception as e: return m,t,k,None,f"error {type(e).__name__}",0
    c=r["choices"][0]["message"]; a=(c.get("content") or "")+" "+str([z["function"]["name"] for z in c.get("tool_calls") or []]); return m,t,k,"amazon__show_payment_cards" in a and "no `amazon__show" not in a,a[:140].replace("\n"," "),r["usage"]["prompt_tokens"]
J=[]
for t in("e201314_1","efc3cea_1","9b2dc64_1","7b97e6d_1"):
    e,l=load(t)
    for m in M: J+=[(m,t,"EARLY",e),(m,t,"LATE",l)]
with cf.ThreadPoolExecutor(6) as p: O=list(p.map(ask,J))
json.dump(O,open(C.P+"rq/ws17/live-seetools2.json","w"),indent=1)
for m in M:
    for k in("EARLY","LATE"): z=[o for o in O if o[0]==m and o[2]==k]; print(m,k,"names the right tool",sum(bool(o[3]) for o in z),"of",len(z),"tokens",[o[5] for o in z],[o[4][:75] for o in z if not o[3]])
