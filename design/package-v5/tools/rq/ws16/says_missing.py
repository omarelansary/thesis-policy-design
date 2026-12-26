"""I: gpt-oss etc.: somewhere in the run the reasoning says 'no function/API/tool ...': how often, in runs where a needed tool was never shown, and in solved runs"""
import json,collections,re
N=json.load(open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws15/live/need.json"))
GAP=re.compile(r"[^.?!\n]*(?:\bno (?:direct |specific |such |other )?(?:function|api|tool|endpoint)s?\b|(?:don't|do not|doesn't) (?:have|see|exist)[^.\n]{0,40}(?:function|api|tool)|(?:function|api|tool)s?[^.\n]{0,40}(?:not (?:available|listed|provided|given|present|in (?:the |our )?list)|isn't (?:available|listed)|missing))[^.?!\n]*",re.I)
C=collections.defaultdict(collections.Counter); ex=[]
for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["src"]!="held1" or r["t"] not in N or r["dec"] is None or r["arm"]=="a1": continue
    shown=set(); g=[]; sr=0
    for i,s in enumerate(r["steps"]):
        for q in s["res"]: shown.update(q.get("shown") or [])
        h=[z.strip() for z in GAP.findall(s["why"]+" "+s["text"]) if "No function calls available" not in z and "no answer" not in z.lower()]
        if h: g.append((i+1,h[0][:200]))
    lost=set(N[r["t"]])-set(r["dec"])-shown; k=(r["m"],r["arm"],"needed tool never shown" if lost else "nothing missing or found","solved" if r["ok"] else "wrong"); C[k]["n"]+=1; C[k]["says so"]+=bool(g); C[k]["times"]+=len(g)
    if lost and g and r["arm"]=="v3" and r["m"]=="gp": ex.append((r["t"],sorted(lost),g[:2]))
for k in sorted(C): print(k,dict(C[k]))
for e in ex[:14]: print(e)
