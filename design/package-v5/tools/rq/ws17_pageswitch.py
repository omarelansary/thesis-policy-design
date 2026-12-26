"""Phase 3.5: the page size changes between two pages of the same list, so rows are skipped without a word (page 0 with 5 rows, then page 1 with 20 rows: rows 6 to 20 never seen). Never repaired = the missing range was not read by any other call with the same filter. All stored runs, solved runs of the same task as control."""
import json,collections,sys,re
sys.path.insert(0,"/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C
D={k:v["function"]["parameters"].get("properties",{}) for k,v in json.load(open(C.P+"rq/ws16/live/defs.json")).items()}
N=collections.Counter(); G=collections.defaultdict(lambda:[[],[]]); T=collections.Counter(); ex=[]
for l in open(C.P+"rq/ws16/live/steps.jsonl"):
    r=json.loads(l)
    if r["dec"] is None: continue
    S=collections.defaultdict(list)
    for i,n,a,t,b in C.calls(r):
        if b or "page_limit" not in D.get(n,{}): continue
        try: j=json.loads(a)
        except Exception: continue
        if not isinstance(j,dict): continue
        try: p=int(j.get("page_index") or 0); z=int(j.get("page_limit") or D[n]["page_limit"].get("default") or 5)
        except Exception: continue
        S[n,json.dumps({k:v for k,v in j.items() if k not in("page_index","page_limit","access_token")},sort_keys=True)].append((p,z,t.strip()[:2]!="[]"))
    gap=False
    for (n,q),L in S.items():
        cov=set()
        for p,z,_ in L: cov|=set(range(p*z,(p+1)*z))
        m=max(p*z for p,z,_ in L); hole=[x for x in range(m) if x not in cov]
        full=any(p*z<=min(hole) if hole else False for p,z,ne in L if ne)
        if hole and full and 0 in cov and len({z for _,z,_ in L})>1: gap=True; T[n]+=1; ex.append((r["m"],r["arm"],r["t"],r["ok"],n.split("__")[1],[(p,z) for p,z,_ in L],len(hole)))
    k=(r["m"],r["arm"]); N[k,"runs"]+=1; N[k,"skipped"]+=gap; N[k,"skipped, solved"]+=gap and r["ok"]; G[r["t"]][0 if gap else 1].append(r["ok"])
for k in sorted({k for k,_ in N}): print(k,N[k,"runs"],"runs | rows skipped",N[k,"skipped"],"| of these solved",N[k,"skipped, solved"])
for h in("discovery","check"):
    Q=[(a,b) for t,(a,b) in G.items() if a and b and C.half(t)==h]; print(h,"tasks",len(Q),"solved with skipped rows",f"{sum(sum(a) for a,_ in Q)} of {sum(len(a) for a,_ in Q)}","without",f"{sum(sum(b) for _,b in Q)} of {sum(len(b) for _,b in Q)}","mean share",round(sum(sum(a)/len(a) for a,_ in Q)/max(1,len(Q)),2),round(sum(sum(b)/len(b) for _,b in Q)/max(1,len(Q)),2))
print(T.most_common(8)); [print("  ",e) for e in ex if e[1]=="v3"][:12]
