"""Why is a needed tool that is not in the list never searched for? Held-out part 1, needed = used in every successful run.
 1 by how many other (non-login) tools of the same app the list already holds  2 does the reasoning of never-searching runs mention the search helper at all
 3 what the agent wrote about the gap: concluded 'does not exist', used a stand-in, assumed done"""
import json,collections,re
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; N=json.load(open(B+"ws15/live/need.json")); R=[json.loads(l) for l in open(B+"ws16/live/steps.jsonl")]
G=collections.defaultdict(collections.Counter); H=collections.defaultdict(collections.Counter); ex=[]
for r in R:
    if r["src"]!="held1" or r["dec"] is None: continue
    q=[re.search(r'"query":\s*"([^"]*)',a.replace('\\"','"')) for s in r["steps"] for _,n,a in s["calls"] if n=="tools__search"]; ns=sum(n=="tools__search" for s in r["steps"] for _,n,a in s["calls"]); Q=" | ".join(z[1].lower() for z in q if z)
    why=" ".join(s["why"]+" "+s["text"] for s in r["steps"]); men=bool(re.search(r"tools__search|search (?:for )?(?:the )?(?:a )?(?:tool|catalog|api)|catalogue?",why,re.I))
    h=H[r["m"],r["arm"],"searched" if ns else "never searched"]; h["runs"]+=1; h["mentions the search helper"]+=men
    if r["t"] not in N: continue
    dec=set(r["dec"])
    for x in set(N[r["t"]])-dec:
        app=x.split("__")[0]; k=sum(d.startswith(app+"__") and not d.endswith("__login") for d in dec); g=G[r["m"],r["arm"],"0 other tools of the app" if k==0 else "1-3" if k<4 else "4 or more"]; g["needed tools missing"]+=1
        g["searched, naming the app"]+=app.replace("_"," ") in Q.replace("_"," "); g["any search"]+=ns>0
        if r["m"]=="gp" and r["arm"] in("v0","v3") and not ns and men: ex.append((r["t"],x,[z[:260] for z in re.findall(r"[^.\n]*(?:tools__search|catalogue?)[^.\n]*",why)][:2]))
for k in sorted(G): c=G[k]; print(k,dict(c),f"searched for that app: {c['searched, naming the app']/c['needed tools missing']:.0%}")
for k in sorted(H): print(k,dict(H[k]))
for e in ex[:8]: print(e)
