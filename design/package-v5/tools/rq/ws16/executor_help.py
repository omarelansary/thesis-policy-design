"""What could the executor add to a failed call? 1 form error (wrong type, missing or unknown argument): the server already says which  2 an id that is wrong: does the registry have a reading tool for that id (same app, same word as the argument), was it in the list, was it known
   3 a word search answered with 10 short lines (name, arguments, first sentence) against 3 full definitions: size and hits"""
import json,collections,re,importlib.util
P="/home/omar/Documents/thesis-policy-design/design/package-v5/"; B=P+"inputs/rq/"
D={k:v for k,v in json.load(open(B+"ws16/live/defs.json")).items() if "__" in k and not k.startswith("tools__")}; N=json.load(open(B+"ws15/live/need.json"))
def sup(tool,arg):
    a=tool.split("__")[0]; w=arg[:-3]; return [n for n in D if n.startswith(a+"__") and re.fullmatch(rf"(show|search)_(\w+_)?{w}(s|es)?(_\w+)?",n.split("__")[1]) and arg not in D[n]["function"]["parameters"].get("required",[])]
print("suppliers",{x:sup("amazon__place_order",x) for x in("payment_card_id","address_id")})
C=collections.defaultdict(collections.Counter); ex=[]
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    k=(r["m"],"default" if r["arm"]=="a1" else r["arm"]); c=C[k]; c["runs"]+=1; known=set(r["dec"]); hit=False; ran=set()
    for s in r["steps"]:
        res={q["id"]:q["t"] for q in s["res"]}
        for i,n,a in s["calls"]:
            t=res.get(i,"")
            try: j=json.loads(a)
            except Exception: j={}
            if n=="tools__call": n=j.get("name") or "?"; j=j.get("arguments") or {}
            if isinstance(j,str):
                try: j=json.loads(j)
                except Exception: j={}
            if not(t.startswith("Execution failed") or "Traceback" in t[:200]): ran.add(n); continue
            c["failed calls"]+=1
            if "Validation error" in t or "unexpected keyword" in t or "missing" in t and "argument" in t: c["form error"]+=1
            elif re.search(r"(does not (exist|belong)|do not (exist|belong)|not found|doesn't exist|no such|invalid)",t,re.I):
                ids=[x for x in (j if isinstance(j,dict) else {}) if x.endswith("_id")]
                if ids:
                    c["wrong id"]+=1; S={z for x in ids for z in sup(n,x)} if n in D else set()
                    if S: c["  registry has a tool that lists it"]+=1; c["  none of them run before"]+=not S&ran; c["  none in the list or shown"]+=not S&known; hit|=not S&ran
                    if len(ex)<5 and k==("gp","v3") and S and not S&known: ex.append((r["t"],n,{x:j[x] for x in ids},sorted(S)[:4]))
        for q in s["res"]: known.update(q.get("shown") or [])
    c["runs with a wrong id and no such tool run"]+=hit; c["  of these solved"]+=hit and r["ok"]
for k in sorted(C): print(k,dict(C[k]))
for e in ex: print(e)
def line(n): f=D[n]["function"]; q=f["parameters"].get("required",[]); return f"{n}({', '.join(x+('' if x in q else '?') for x in f['parameters'].get('properties',{}) if x!='access_token')}): "+f.get("description","").split(". ")[0]
z=[len(line(n))/4 for n in D]; print("one short line, mean tokens",round(sum(z)/len(z)),"ten lines",round(10*sum(z)/len(z)),"| three full definitions",round(3*sum(len(json.dumps(v)) for v in D.values())/4/len(D)))
