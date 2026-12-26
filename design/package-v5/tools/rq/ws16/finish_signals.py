"""G: facts the harness has at the moment of 'done', no grade, no needed-tool list. Rate among solved (false alarm) and among silent failures (hit).
 s1 an action tool (not show/search/login) was tried, and its last answer was an error (never succeeded later)
 s2 the request asks to change something (verb list) but no action tool succeeded
 s3 a tool named in reasoning/text, existing, not in the list, never run
 s4 a reading tool's last answer was an error"""
import json,collections,re
R=[json.loads(l) for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl")]
ALL=set()
for r in R:
    ALL.update(r["dec"] or [])
    for s in r["steps"]:
        for q in s["res"]: ALL.update(q.get("shown") or [])
VERB=re.compile(r"\b(place|order|buy|send|add|remove|delete|update|create|move|like|follow|unfollow|rate|review|post|reply|forward|return|pay|request|download|mark|star|archive|label|invite|record|book|set|change|reset|cancel|approve|reject|accept|comment|terminate|compress|rename|copy|split|settle|remind|make)\b",re.I)
C=collections.defaultdict(collections.Counter); ex=collections.defaultdict(list)
for r in R:
    if r["dec"] is None or r["arm"] not in("v0","v2","v3"): continue
    last={}; good=set(); named=set(); ran=set(); done=False
    for s in r["steps"]:
        res={q["id"]:q["t"] for q in s["res"]}
        named|={n for n in re.findall(r"\b([a-z_]+__[a-z_]+)\b",s["why"]+" "+s["text"]) if n in ALL and n not in r["dec"]}
        for i,n,a in s["calls"]:
            if n=="tools__call":
                q=re.search(r'"name":\s*"([^"]+)"',a); n=q[1] if q else "?"
            if n=="supervisor__complete_task": done=True; continue
            if n.startswith(("supervisor__","tools__")) or n.endswith("__login"): continue
            ran.add(n); t=res.get(i,""); bad=t.startswith(("Execution failed","error","Error")) or "Traceback" in t[:200]; last[n]=bad
            if not bad: good.add(n)
    if not done: continue
    act=lambda n: not re.search(r"__(show|search|get)_",n)
    q=r["task"].split("Disclaimer")[0]; f=[]
    if any(b and act(n) and n not in good for n,b in last.items()): f.append("s1")
    if VERB.search(q) and not re.search(r"^\W*(# Real Task Instruction)?\s*(what|how|who|when|which|give|tell|is|are|do|did)\b",q,re.I) and not any(act(n) for n in good): f.append("s2")
    if named-ran: f.append("s3")
    if any(b and not act(n) and n not in good for n,b in last.items()): f.append("s4")
    k=(r["src"],r["m"],"solved" if r["ok"] else "wrong"); C[k]["n"]+=1
    for z in f: C[k][z]+=1
    C[k]["s1|s2"]+=bool({"s1","s2"}&set(f)); C[k]["any"]+=bool(f)
    if r["ok"] and {"s1","s2"}&set(f): ex[r["m"]].append((r["t"],r["arm"],f,q[24:140]))
for k in sorted(C): n=C[k]["n"]; print(k,n,{z:f"{C[k][z]} ({C[k][z]/n:.0%})" for z in("s1","s2","s3","s4","s1|s2","any")})
for m in ex: print(m,ex[m][:5])
