"""Phase 3.5 (AUTH-098): the same model on other servers (OpenRouter, provider pinned, no fallback). Shared helper; the key is read from the environment file by name and never printed; own stop at 2 US dollars over all probes (ws17/live-or-cost.json)."""
import json,os,re,urllib.request,threading,sys
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/"; LOCK=threading.Lock(); CF=B+"rq/ws17/live-or-cost.json"; CAP=2.0
def _k(n):
    for l in open(os.path.expanduser("~/r3-work/.env")):
        m=re.match(rf"\s*(?:export\s+)?{n}\s*=\s*['\"]?([^'\"\s]+)",l)
        if m: return m[1]
KEY=_k("OPENROUTER_API_KEY"); SK=open(os.path.expanduser("~/.e-probe/scads.key")).read().strip()
OR={"gp":"openai/gpt-oss-120b","gl":"z-ai/glm-5.3-flash","ds":"deepseek/deepseek-v4.1-flash"}; SC={"gp":"openai/gpt-oss-120b","gl":"zai-org/GLM-5.3-Flash","ds":"deepseek-ai/DeepSeek-V4.1-Flash"}
def spent():
    try: return json.load(open(CF))["usd"]
    except Exception: return 0.0
def post(m,prov,messages,tools=None,max_tokens=2500,timeout=80,**kw):
    b={"messages":messages,"temperature":0,"seed":100,"max_tokens":max_tokens,**kw}
    if tools: b.update(tools=tools,tool_choice="auto")
    if prov=="scads": u,k,b["model"]="https://llm.scads.ai/v1/chat/completions",SK,SC[m]
    else:
        if not KEY: return {"err":"no key"}
        if spent()>=CAP: return {"err":"cap"}
        u,k,b["model"]="https://openrouter.ai/api/v1/chat/completions",KEY,OR[m]; b["provider"]={"only":[prov],"allow_fallbacks":False}; b["usage"]={"include":True}
    try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,data=json.dumps(b).encode(),headers={"Authorization":"Bearer "+k,"Content-Type":"application/json"}),timeout=timeout))
    except urllib.error.HTTPError as e: return {"err":f"{e.code} "+re.sub(r"\s+"," ",e.read()[:160].decode(errors="replace"))}
    except Exception as e: return {"err":type(e).__name__}
    if "choices" not in r: return {"err":str(r.get("error"))[:160]}
    if prov!="scads":
        with LOCK: json.dump({"usd":spent()+float((r.get("usage") or {}).get("cost") or 0)},open(CF,"w"))
    c=r["choices"][0]["message"]; return {"calls":[(z["function"]["name"],z["function"]["arguments"] or "") for z in c.get("tool_calls") or []],"text":(c.get("content") or "")[:400],"why":(c.get("reasoning") or c.get("reasoning_content") or "")[-400:],"finish":r["choices"][0].get("finish_reason"),"by":r.get("provider")}
