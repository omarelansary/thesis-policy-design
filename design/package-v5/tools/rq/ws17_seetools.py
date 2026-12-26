"""Phase 3.5 (AUTH-097), 8 requests to gpt-oss: does it see the tools of its own list? Stored requests of runs in which it wrote that the listing tool is not defined although it was in the list.
  L  the list of that run, a fresh question: name every function that starts with amazon__ (no long history)
  H  the stored request just before the guessed order, with one more user line: which functions could list the payment cards? (full history)
Prediction written before: if the server drops tools, L misses names; if the model overlooks them in a long history, L is complete and H is not."""
import json,os,sys,re,glob,urllib.request,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); nm=lambda z:(z.get("function") or z)["name"]
def load(t):
    for run in("runs-ws15","runs-ws14"):
        for f in glob.glob(f"{C.L}{run}/scgp*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"):
            q=[json.loads(l) for l in open(f) if "Real Task Instruction" in l]
            for x in q:
                c=(x["output"]["choices"][0]["message"].get("tool_calls") or []) if x.get("output") else []
                if any("place_order" in z["function"]["name"]+z["function"]["arguments"] for z in c): return x["input"]
def ask(j):
    t,k,m,tools=j; b={"model":"openai/gpt-oss-120b","messages":m,"tools":tools,"tool_choice":"auto","temperature":0,"seed":100,"max_tokens":3000}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request("https://llm.scads.ai/v1/chat/completions",data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}),timeout=100))
    except Exception as e: return t,k,f"error {type(e).__name__}"
    c=r["choices"][0]["message"]; return t,k,(c.get("content") or "")[:900],[z["function"]["name"] for z in c.get("tool_calls") or []],(c.get("reasoning_content") or "")[-500:],r["usage"]["prompt_tokens"]
J=[]; T={}
for t in("e201314_1","efc3cea_1","9b2dc64_1","7b97e6d_1"):
    x=load(t); a=sorted(nm(z) for z in x["tools"] if nm(z).startswith("amazon__")); T[t]=a; print(t,"tools",len(x["tools"]),"amazon",len(a),"position of show_payment_cards",[nm(z) for z in x["tools"]].index("amazon__show_payment_cards"),"messages",len(x["messages"]))
    J+= [(t,"L",[{"role":"user","content":"Do not call a function. Write the exact names of all functions you can call that start with amazon__, one per line."}],x["tools"]),(t,"H",x["messages"]+[{"role":"user","content":"Before you continue: do not call a function. Which of your functions could list my amazon payment cards with their ids? Write the exact names, or 'none'."}],x["tools"])]
with cf.ThreadPoolExecutor(2) as p: O=list(p.map(ask,J))
json.dump(O,open(C.P+"rq/ws17/live-seetools.json","w"),indent=1)
for o in O:
    if len(o)<4: print(o); continue
    if o[1]=="L": g=set(re.findall(r"amazon__\w+",o[2])); print(o[0],"L named",len(g&set(T[o[0]])),"of",len(T[o[0]]),"missing",sorted(set(T[o[0]])-g),"| tokens",o[5])
    else: print(o[0],"H:",o[2][:200].replace("\n"," "),o[3],"|",o[4][-260:].replace("\n"," "))
