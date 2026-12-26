"""1 does a hint work? after the stop message, which names tools__search, does the agent search in the next 3 steps; same for the harness error naming tools__call
 2 where did the incomplete list come from: memory of an earlier session or the predictor  3 which tools are missing"""
import json,collections,re
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; N=json.load(open(B+"ws15/live/need.json")); MEM={m:json.load(open(B+f"ws15/plans/mem-{n}-part1.json")) for m,n in(("ds","dsflash"),("gl","glmflash"),("gp","gptoss"))}
H=collections.defaultdict(collections.Counter); O=collections.defaultdict(collections.Counter); M=collections.Counter(); ST=json.load(open(B+"ws15/stored.json"))
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    S=r["steps"]
    for i,s in enumerate(S):
        if "tools__search finds more" in s.get("user",""):
            h=H[r["m"],r["arm"]]; h["hints"]+=1; h["searched before in the run"]+=any(c[1]=="tools__search" for z in S[:i+1] for c in z["calls"]); h["searches within 3 steps"]+=any(c[1]=="tools__search" for z in S[i+1:i+4] for c in z["calls"]); h["run solved"]+=r["ok"]
    if r["src"]=="held1" and r["arm"]=="v3" and r["t"] in N:
        m=set(N[r["t"]])-set(r["dec"]); e=MEM[r["m"]].get(r["t"]); src="predictor" if not e else "memory, session was right" if ST.get(f"{r['m']}/{e['source']}",{}).get("v0",{}).get("ok") else "memory, session was wrong"
        o=O[r["m"],src]; o["tasks"]+=1; o["list lacks a needed tool"]+=bool(m); o["tools missing"]+=len(m); o["solved"]+=r["ok"]
        if r["m"]=="gp": M.update((src.split(",")[-1].strip(),x) for x in m)
for k in sorted(H): print(k,dict(H[k]))
for k in sorted(O): print(k,dict(O[k]))
print(M.most_common(14))
