"""size (characters/4) of ways to list the unlisted tools: names; + required arguments; + all argument names; + 60 characters of description; full"""
import json,collections
B="/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/"; A=json.load(open(B+"ws16/live/defs.json")); D={k:v["function"] for k,v in A.items() if "__" in k and not k.startswith(("tools__","supervisor__")) and not k.endswith("__login")}
def p(d,req): 
    P=d["parameters"]; return [x for x in (P.get("required",[]) if req else P.get("properties",{})) if x!="access_token"]
F={"names":lambda n,d:n,"names + required arguments":lambda n,d:f"{n}({','.join(p(d,1))})","names + all arguments":lambda n,d:f"{n}({','.join(p(d,0))})","names + 60 characters of description":lambda n,d:n+": "+d.get("description","")[:60],"names + required arguments + 60 characters":lambda n,d:f"{n}({','.join(p(d,1))}): "+d.get("description","")[:60],"full":lambda n,d:json.dumps(d)}
L=[json.loads(l) for l in open(B+"ws16/live/steps.jsonl")]; L=[set(r["dec"]) for r in L if r["arm"]=="v3" and r["src"]=="held1" and r["dec"]]
for k,f in F.items():
    z={n:(len(f(n,d))+1)/4 for n,d in D.items()}; per=[sum(v for n,v in z.items() if n not in s and n.split("__")[0] in {x.split("__")[0] for x in s if not x.endswith("__login") and not x.startswith(("supervisor","tools"))}) for s in L]
    print(f"{k:45} all {sum(z.values()):7.0f} | amazon {sum(v for n,v in z.items() if n.startswith('amazon')):6.0f} | version 3, apps in the list, mean {sum(per)/len(per):6.0f}")
print("tools without any required argument except the token:",sum(not p(d,1) for d in D.values()),"of",len(D)); print([F["names + required arguments"](n,D[n]) for n in ("amazon__place_order","amazon__show_addresses","phone__search_contacts","venmo__create_payment_request")])
