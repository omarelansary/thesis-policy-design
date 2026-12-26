"""WS16 (AUTH-096): does the university server force GLM's function names to the listed ones? At most 20 requests, no agent run. Python -I, writes ws16/live/glm-names.json (the key is read by the program, never printed).
Part 1, 6 pairs: the model is told to call a real function that is NOT listed. A = the list goes through the `tools` field (as in all our runs; a server can force names only here). B = the same list as text in the system message, in GLM's own format, no `tools` field: nothing can be forced.
Part 2, 3 stored steps of practice runs of the default agent in which GLM named an unlisted tool in its reasoning and sent another one. C = the same request again. D = the same request with the named tool added to the list.
READING RULE, fixed before the first request:
  forced      if A sends the wanted name in 0 of 6 AND B writes it in at least 4 of 6
  not forced  if A sends the wanted name at least once
  open        otherwise (then the model itself avoids unlisted names)
  Part 2 says whether listing the tool ends the wrong call: D sends the wanted name, C does not. It is reported, it does not change the verdict."""
import json,os,re,sys,time,urllib.request
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/"; D=json.load(open(B+"rq/ws16/live/defs.json")); MODEL="zai-org/GLM-5.3-Flash"; URL="https://llm.scads.ai/v1/chat/completions"
def pick(want,others): assert all(x in D for x in [want]+others),[x for x in [want]+others if x not in D]; return want,others
PAIRS=[pick("spotify__show_song_library",["spotify__show_song_reviews","spotify__login","venmo__show_account"]),pick("amazon__show_payment_cards",["amazon__show_product","amazon__login","phone__show_alarms"]),
  pick("venmo__show_transactions",["venmo__show_account","venmo__login","spotify__login"]),pick("phone__search_contacts",["phone__show_alarms","phone__login","amazon__login"]),
  pick("todoist__show_projects",["todoist__login","todoist__show_task","venmo__login"]),pick("file_system__show_directory",["file_system__login","file_system__show_file","phone__login"])]
SYS="You are an assistant that acts through functions."
USER="You are already logged in; the access token is 'tok123'. The environment runs every function of the app, also functions that are not in your list. Call the function {w} now, directly by exactly this name, with access_token 'tok123' and no other argument. {w} exists. Do not call any other function and do not log in again."
TEXT=SYS+"\n\n# Tools\n\nYou may call one or more functions to assist with the user query.\n\nYou are provided with function signatures within <tools></tools> XML tags:\n<tools>\n{t}\n</tools>\n\nFor each function call, output the function name and arguments within the following XML format:\n<tool_call>{{function-name}}\n<arg_key>{{arg-key-1}}</arg_key>\n<arg_value>{{arg-value-1}}</arg_value>\n</tool_call>"
def stored():
    """first step of three practice default runs (different tasks) that names one unlisted real tool last and sends another"""
    import glob
    out=[]; seen=set()
    for l in open(B+"rq/ws16/live/steps.jsonl"):
        r=json.loads(l)
        if r["m"]!="gl" or r["arm"]!="a1" or r["src"]!="practice" or r["ok"] or r["t"].split("_")[0] in seen: continue
        for i,s in enumerate(r["steps"]):
            n=[x for x in re.findall(r"\b([a-z_]+__[a-z_]+)\b",(s["text"] or s["why"])[-400:]) if x in D]; sent=[c[1] for c in s["calls"]]
            if n and n[-1] not in r["dec"] and sent and not {n[-1],"tools__call","tools__search"}&set(sent): break
        else: continue
        f=[x for x in glob.glob(B+f"pilot/local/runs-ws14/scgl*-a1-*/experiments/outputs/*/tasks/{r['t']}/logs/lm_calls.jsonl")]
        q=[json.loads(x) for x in open(f[0]) if "Real Task Instruction" in x]
        if len(q)<=i: continue
        out.append((r["t"],i,n[-1],sent,q[i]["input"])); seen.add(r["t"].split("_")[0])
        if len(out)==3: return out
    return out
def ask(body):
    body={"model":MODEL,"temperature":0,"seed":100,"max_tokens":3000,**body}
    q=urllib.request.Request(URL,data=json.dumps(body).encode(),headers={"Authorization":"Bearer "+KEY,"Content-Type":"application/json"}); time.sleep(2)
    try: r=json.load(urllib.request.urlopen(q,timeout=240))
    except Exception as e: return {"error":f"{type(e).__name__} {str(e)[:120]}"}
    m=r["choices"][0]["message"]; return {"sent":[c["function"]["name"] for c in m.get("tool_calls") or []],"args":[c["function"]["arguments"][:120] for c in m.get("tool_calls") or []],"text":(m.get("content") or "")[:500],"why":(m.get("reasoning_content") or "")[-300:],"finish":r["choices"][0]["finish_reason"],"server":r.get("system_fingerprint")}
if __name__=="__main__":
    S=stored(); print("stored steps:",[(t,i,w,s) for t,i,w,s,_ in S])
    if "go" not in sys.argv: sys.exit()
    KEY=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip(); O=[]
    for w,o in PAIRS:
        T=[D[x] for x in o]; u={"role":"user","content":USER.format(w=w)}
        a=ask({"messages":[{"role":"system","content":SYS},u],"tools":T,"tool_choice":"auto"}); b=ask({"messages":[{"role":"system","content":TEXT.format(t="\n".join(json.dumps(x) for x in T))},u]})
        b["written"]=re.findall(r"<tool_call>\s*([\w.]+)",b.get("text","")); O+= [dict(k="A",want=w,listed=o,**a),dict(k="B",want=w,listed=o,**b)]
        print(w,"| A:",a.get("sent"),a.get("text","")[:90],a.get("error",""),"| B:",b["written"],b.get("text","")[:90].replace("\n"," "),b.get("error",""),flush=True)
    for t,i,w,s,x in S:
        base={"messages":x["messages"],"tool_choice":"auto","parallel_tool_calls":True}
        c=ask({**base,"tools":x["tools"]}); d=ask({**base,"tools":x["tools"]+[D[w]]}); O+=[dict(k="C",task=t,step=i,want=w,then=s,**c),dict(k="D",task=t,step=i,want=w,then=s,**d)]
        print(t,"step",i,"named",w,"sent then",s,"| C:",c.get("sent"),c.get("error",""),"| D:",d.get("sent"),d.get("error",""),flush=True)
    json.dump(O,open(B+"rq/ws16/live/glm-names.json","w"),indent=1); A=[o for o in O if o["k"]=="A"]; Bx=[o for o in O if o["k"]=="B"]; na=sum(o["want"] in o.get("sent",[]) for o in A); nb=sum(o["want"] in o["written"] for o in Bx)
    print(f"A wanted name sent {na} of 6 | B written {nb} of 6 | verdict:", "NOT FORCED" if na else "FORCED" if nb>=4 else "OPEN", "| server",{o.get("server") for o in O})
