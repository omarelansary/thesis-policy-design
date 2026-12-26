"""Repair 9: is the rule "same app, show_/search_ tool, word of the id in its name, does not itself need the id" right? For every tool that needs an id: how many suppliers; and do stored successful results of these suppliers really contain that id field? (results are cut at 600 characters: a miss is not proof)"""
import json,re,collections
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; D={k:v for k,v in json.load(open(B+"ws16/live/defs.json")).items() if "__" in k and not k.startswith("tools__")}
def sup(tool,arg):
    a=tool.split("__")[0]; w=arg[:-3]; return [n for n in D if n.startswith(a+"__") and re.fullmatch(rf"(show|search)_(\w+_)?{w}(s|es)?(_\w+)?",n.split("__")[1]) and arg not in D[n]["function"]["parameters"].get("required",[])]
P={(t.split("__")[0],x):sup(t,x) for t in D for x in D[t]["function"]["parameters"].get("required",[]) if x.endswith("_id")}; need=collections.Counter((t.split("__")[0],x) for t in D for x in D[t]["function"]["parameters"].get("required",[]) if x.endswith("_id"))
seen=collections.defaultdict(lambda:[0,0])
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    for s in r["steps"]:
        res={q["id"]:q["t"] for q in s["res"]}
        for i,n,a in s["calls"]:
            if n=="tools__call":
                m=re.search(r'"name":\s*"([^"]+)"',a); n=m[1] if m else ""
            t=res.get(i,"")
            if n in D and t[:1] in "[{" and len(t)>20:
                for (ap,x),S in P.items():
                    if n in S: seen[ap,x,n][0]+=1; seen[ap,x,n][1]+=f'"{x}"' in t
print("id kinds",len(P),"| no supplier found:",[k for k in P if not P[k]])
z=collections.Counter(min(len(v),5) for v in P.values()); print("suppliers per id kind (5 = 5 or more)",sorted(z.items()))
g=[k for k in seen if seen[k][0]>=3]; good=[k for k in g if seen[k][1]/seen[k][0]>=.5]; print("suppliers with 3+ stored results:",len(g),"| result contains the id:",len(good)); print("not:",[(k[1],k[2],seen[k]) for k in g if k not in good])
for k in P: print(k,need[k],[x.split("__")[1] for x in P[k]][:6])
