"""Phase 3.5 (AUTH-097), 9 requests: can the model send several calls in one step when asked? Three independent logins, three wordings, three models. Python -I; the key is never printed."""
import json,os,sys,time,urllib.request,concurrent.futures as cf
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/"; D=json.load(open(B+"rq/ws16/live/defs.json")); T=[D[x] for x in("spotify__login","venmo__login","amazon__login")]
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); M=["deepseek-ai/DeepSeek-V4.1-Flash","zai-org/GLM-5.3-Flash","openai/gpt-oss-120b"]
U=["Log in to spotify, venmo and amazon. Username a@b.com, password x for all three.",
   "Log in to spotify, venmo and amazon. Username a@b.com, password x for all three. The three logins do not depend on each other: send all three function calls together in this one reply.",
   "Send exactly three function calls now, in one reply: spotify__login, venmo__login, amazon__login, each with username a@b.com and password x."]
def ask(j):
    m,i=j; time.sleep(i*2); q=urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps({"model":m,"messages":[{"role":"user","content":U[i]}],"tools":T,"tool_choice":"auto","parallel_tool_calls":True,"temperature":0,"seed":100,"max_tokens":2000}).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"})
    try: r=json.load(urllib.request.urlopen(q,timeout=100))
    except Exception as e: return m,i,f"error {type(e).__name__} {str(e)[:80]}","",""
    c=r["choices"][0]["message"]; return m,i,[x["function"]["name"] for x in c.get("tool_calls") or []],(c.get("reasoning_content") or "")[-260:].replace("\n"," "),r.get("system_fingerprint")
with cf.ThreadPoolExecutor(3) as p: O=list(p.map(ask,[(m,i) for m in M for i in range(3)]))
json.dump(O,open(B+"rq/ws17/live-parallel.json","w"),indent=1); [print(*o) for o in O]
