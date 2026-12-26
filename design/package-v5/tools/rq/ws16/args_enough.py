"""successful calls of unlisted tools through tools__call, held-out part 1 and practice: did they use only required arguments? would a listing with required arguments have allowed the call without loading the definition"""
import json,collections,re
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; D={k:v["function"]["parameters"] for k,v in json.load(open(B+"ws16/live/defs.json")).items()}; C=collections.defaultdict(collections.Counter); O=collections.Counter()
for l in open(B+"ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    dec=set(r["dec"]); seen=set()
    for s in r["steps"]:
        res={q["id"]:q["t"] for q in s["res"]}
        for i,n,a in s["calls"]:
            if n!="tools__call": continue
            try: j=json.loads(a); x=j["name"]; g=j.get("arguments") or {}; g=json.loads(g) if isinstance(g,str) else g
            except Exception: continue
            t=res.get(i,"")
            if x in dec or x not in D or x in seen or not isinstance(g,dict) or t.startswith(("Execution failed","error")) or "Traceback" in t[:200]: continue
            seen.add(x); req=set(D[x].get("required",[]))|{"access_token"}; ex=set(g)-req; c=C[r["m"],"default" if r["arm"]=="a1" else "policy"]; c["first successful calls"]+=1; c["required arguments only"]+=not ex; c["only page or sort extras"]+=bool(ex) and ex<={"page_limit","page_index","sort_by"}; c["other optional arguments"]+=bool(ex-{"page_limit","page_index","sort_by"})
            O.update(ex)
for k in sorted(C): c=C[k]; print(k,dict(c),f"{c['required arguments only']/c['first successful calls']:.0%} / {c['only page or sort extras']/c['first successful calls']:.0%} / {c['other optional arguments']/c['first successful calls']:.0%}")
print(O.most_common(14))
