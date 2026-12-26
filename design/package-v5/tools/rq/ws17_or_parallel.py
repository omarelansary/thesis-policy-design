"""Phase 3.5 (AUTH-098), number 6: gpt-oss sends one call per step on the university's server. Same three requests as ws17_parallel.py on 9 other servers, plus the university again.
Prediction written before: at most 1 of 9 servers returns three calls (then the model with its published stop sign is the cause, not the university)."""
import json,sys,concurrent.futures as cf
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_or as X
D=json.load(open(X.B+"rq/ws16/live/defs.json")); T=[D[x] for x in("spotify__login","venmo__login","amazon__login")]
U=["Log in to spotify, venmo and amazon. Username a@b.com, password x for all three.","Log in to spotify, venmo and amazon. Username a@b.com, password x for all three. The three logins do not depend on each other: send all three function calls together in this one reply.","Send exactly three function calls now, in one reply: spotify__login, venmo__login, amazon__login, each with username a@b.com and password x."]
P=["scads","deepinfra/bf16","crusoe/bf16","cerebras/fp16","groq","baseten/fp4","amazon-bedrock","parasail/fp4","coreweave/fp4","sambanova"]
with cf.ThreadPoolExecutor(10) as p: O=list(p.map(lambda j:(*j,X.post("gp",j[0],[{"role":"user","content":U[j[1]]}],T)),[(a,i) for a in P for i in range(3)]))
json.dump(O,open(X.B+"rq/ws17/live-or-parallel.json","w"),indent=1)
for a in P: print(f"{a:16}",[len(o[2]["calls"]) if "calls" in o[2] else o[2]["err"][:60] for o in O if o[0]==a],{o[2].get("finish") for o in O if o[0]==a})
print("spent so far USD",round(X.spent(),4))
