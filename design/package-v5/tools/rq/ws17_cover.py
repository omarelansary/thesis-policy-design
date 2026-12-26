"""Phase 3.5: which of the 194 failed runs of version 3 do the four recommended repairs touch at all? Touch = the run shows the cause; not = solved by it. Offline."""
import json,sys,re,collections
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
X=json.load(open(C.P+"rq/ws17/live-census.json")); T=collections.defaultdict(collections.Counter); out=[]
for x in X:
    r=C.S[[k for k in C.S if k[1]==x["m"] and k[2]==x["t"]][0]]; F={f.split(" ")[0] for f in x["fam"]}
    wid=any(re.search(r"does not (exist|belong)",q["t"]) for s in r["steps"] for q in s["res"])
    a=("1" in F or "3" in F); oth=F-{"1","3","2","7"}
    g="touched, no other counted cause" if (a or wid) and not oth else "touched, but another cause as well" if (a or wid) else "cart only seen here (not ready)" if "4" in F else "file left behind (not ready)" if "5" in F else "step limit" if F&{"6","6b"} else "own reading or partial list, no counted cause" if not F-{"7","2"} else "other"
    T[x["m"]][g]+=1; out.append([x["m"],x["t"],g,x["nsolved"]])
json.dump(out,open(C.P+"rq/ws17/cover.json","w")); K=sorted({g for c in T.values() for g in c})
print(f"{'':48}  ds  gl  gp  all"); [print(f"{g:48}",*[f"{T[m][g]:3}" for m in("ds","gl","gp")],f"{sum(T[m][g] for m in T):4}") for g in K]
print("touched, but solved by no run of any version:",sum(o[2].startswith("touched") and o[3]==0 for o in out))
