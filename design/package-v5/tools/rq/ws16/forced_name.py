"""D: GLM names exactly one real tool that is not in its list and calls something else. If the server forces declared names, the sent name should be the declared one sharing the longest beginning with the wanted name.
Compare with chance: the share of the declared tools that would reach the same common beginning, and with gpt-oss/DeepSeek."""
import json,collections,re,os,random
R=[json.loads(l) for l in open("/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws16/live/steps.jsonl")]
ALL=set()
for r in R:
    ALL.update(r["dec"] or [])
    for s in r["steps"]:
        for q in s["res"]: ALL.update(q.get("shown") or [])
cp=lambda a,b: len(os.path.commonprefix([a,b]))
G=collections.defaultdict(lambda:[0,0,0.0,0,0]); ex=collections.defaultdict(collections.Counter)
for r in R:
    if r["dec"] is None: continue
    dec=[d for d in r["dec"]]; seen=set()
    for s in r["steps"]:
        tail=(s["text"] or s["why"])[-400:]
        named=[n for n in re.findall(r"\b([a-z_]+__[a-z_]+)\b",tail) if n in ALL]
        if not named: continue
        w=named[-1]
        if w in dec or not s["calls"]: continue
        inner=[re.search(r'"name":\s*"([^"]+)"',a) for _,n,a in s["calls"] if n=="tools__call"]
        sent=[n for _,n,a in s["calls"]]
        if w in sent or any(i and i[1]==w for i in inner) or "tools__search" in sent or "tools__call" in sent: continue
        k=(r["m"],r["arm"]); key=(r["t"],w,tuple(sent))
        if key in seen: continue
        seen.add(key); best=max(cp(w,d) for d in dec); g=G[k]; g[0]+=1; g[1]+=any(cp(w,x)==best for x in sent); g[2]+=1-(1-sum(cp(w,d)==best for d in dec)/len(dec))**len(sent); g[3]+=any(x.split("__")[0]==w.split("__")[0] for x in sent)
        ex[k][(w,tuple(sorted(set(sent)))[:3])]+=1
print("(model, version): cases | sent the declared name with the longest common beginning | expected by chance | same app")
for k in sorted(G): g=G[k]; print(k,g[0],g[1],round(g[2],1),g[3])
for k in (("gl","v3"),("gl","v0"),("gl","a1")): print(k); [print("    ",a) for a in ex[k].most_common(9)]
