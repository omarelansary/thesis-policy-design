"""Audit recomputation 4: miscellaneous spot checks (declared tools, purchase on non-required, 28:7 vs 21:6, stops twins, predictor share, first-request cache share, trimmed ratio, 74%/28%).
python3 -I inputs/rq/ws6/audit/recompute4.py (from design/package-v5)"""
import json, collections, math
D = "inputs/rq/ws6/data/"; W = "inputs/rq/ws6/accuracy-anatomy/"
resc = {(o["folder"], t): v["success"] for o in json.load(open(D + "rescore.json")) for t, v in o["graded"].items()}
rows = [json.loads(l) for l in open(D + "taskpasses.jsonl")]
R = collections.defaultdict(dict)
for r in rows: r["sf"] = bool(r["success"]); r["sc"] = resc.get((r["folder"], r["task"]), r["sf"]); R[(r["model"], r["arm"])][r["task"]] = r
meta = json.load(open(W + "task_meta.json"))
# calls: n_tools per arm, first agent request cached share
calls = collections.defaultdict(list)
for l in open(D + "calls.jsonl"):
    c = json.loads(l); calls[(c["model"], c["arm"], c["task"])].append(c)
print("== A1 n_tools values (ok rows):")
for m in ("deepseek","gptoss","glm"):
    cnt = collections.Counter(c["n_tools"] for (mm,a,t),cs in calls.items() if mm==m and a=="a1" for c in cs if c["status"]=="ok")
    print(m, dict(cnt))
print("== pol mean declared (agent requests, n_tools>0) distribution per task: min/p10/median/p90/max and IQR")
for m in ("deepseek","gptoss","glm"):
    v=[]
    for (mm,a,t),cs in calls.items():
        if mm==m and a=="pol":
            ag=[c["n_tools"] for c in sorted(cs,key=lambda c:c["i"]) if c["status"]=="ok" and c["n_tools"]]
            if ag: v.append(max(ag))
    v.sort(); n=len(v); print(m, n, v[0], v[n//10], v[n//2], v[9*n//10], v[-1], "q25/q75", v[n//4], v[3*n//4])
print("== place_order on non-required tasks (any arm):")
po = collections.defaultdict(bool)
for f in {r["folder"] for r in rows}:
    for l in open(f+"/events.jsonl"):
        e=json.loads(l)
        if e.get("type")=="call" and ("place_order" in str(e.get("name")) or "place_order" in str(e.get("inner"))): po[(f,e["task"])]=True
bad=collections.Counter(); req=collections.Counter()
for r in rows:
    if po[(r["folder"],r["task"])]:
        if meta[r["task"]]["requires_purchase"]: req[(r["model"],r["arm"])]+=1
        else: bad[(r["model"],r["arm"])]+=1
print("attempts on non-required:", dict(bad)); print("attempts on required:", dict(req))
print("required task count:", sum(m["requires_purchase"] for m in meta.values()), "of", len(meta))
# pol vs H discordance
P, H, A = R[("deepseek","pol")], R[("deepseek","pol_nocon")], R[("deepseek","a1")]
ks = sorted(set(P)&set(H))
def disc(S,key="sc"): 
    op=sum(P[k][key] and not H[k][key] for k in S); oh=sum(H[k][key] and not P[k][key] for k in S); return op,oh,len(S),(op-oh)/len(S)
stopped=[k for k in ks if P[k]["klass"]=="policy_stop"]
nonstop=[k for k in ks if P[k]["klass"]!="policy_stop"]
print("pol/H all", disc(ks), "frozen", disc(ks,"sf")); print("pol not stopped", len(nonstop), disc(nonstop), "frozen", disc(nonstop,"sf")); print("stopped", len(stopped), disc(stopped))
# quiet: neither touched: need H replay; approximate H never reaching step 44/ capped? use pol not stopped and H not capped
quiet=[k for k in nonstop if H[k]["klass"]=="completed"]
print("pol not stopped & H completed", len(quiet), disc(quiet), "frozen", disc(quiet,"sf"))
# stops twins
s2=[k for k in stopped if k in A and k in H]
print("stopped matched to both twins", len(s2), "A1 succ", sum(A[k]["sc"] for k in s2), "H succ", sum(H[k]["sc"] for k in s2), "pol succ", sum(P[k]["sc"] for k in s2))
s1=[k for k in stopped if k in set(set(P)&set(A))]
print("stopped matched to A1", len(s1), "A1 succ frozen", sum(A[k]["sf"] for k in s1), "corrected", sum(A[k]["sc"] for k in s1))
print("stopped matched to H", len([k for k in stopped if k in H]), "H succ frozen", sum(H[k]["sf"] for k in stopped if k in H), "corr", sum(H[k]["sc"] for k in stopped if k in H))
print("stopped count total in pol:", len([k for k in P if P[k]["klass"]=="policy_stop"]), collections.Counter(str(P[k]["policy_stop"])[:40] for k in P if P[k]["klass"]=="policy_stop").most_common(6))
# predictor share
for m in ("deepseek","gptoss","glm"):
    S=R[(m,"pol")]; print(m, "predictor share of pol bill", round(sum(r["pred_bill"] for r in S.values())/sum(r["bill"] for r in S.values()),4))
# first agent request cached share
for m in ("deepseek","gptoss","glm"):
    for arm in ("a1","pol"):
        sp=0;sc=0
        for (mm,a,t),cs in calls.items():
            if mm==m and a==arm:
                ag=[c for c in sorted(cs,key=lambda c:c["i"]) if c["status"]=="ok" and c["n_tools"]]
                if ag: sp+=ag[0]["prompt"]; sc+=ag[0]["cached"]
        print(m,arm,"first agent request cached share (ratio of sums)", round(sc/sp,3))
# bill per agent request ratio
for m in ("deepseek","gptoss","glm"):
    A_,P_=R[(m,"a1")],R[(m,"pol")]; ks_=sorted(set(A_)&set(P_))
    def agent_bill(r): return r["bill"]-r["pred_bill"]
    def agent_req(r): return r["n_ok"]-(1 if r["pred_n"] else 0)
    bpr=lambda S,ks_: sum(agent_bill(S[k]) for k in ks_)/sum(agent_req(S[k]) for k in ks_)
    print(m,"agent bill per agent request pol/a1", round(bpr(P_,ks_)/bpr(A_,ks_),3))
# 74% / 28% pairs
bills=[(P[k]["bill"],H[k]["bill"]) for k in nonstop]
print("pol vs H nonstopped pairs differing >10% in bill:", round(sum(abs(a/b-1)>0.10 for a,b in bills)/len(bills),3), len(bills), "all pairs:", round(sum(abs(P[k]["bill"]/H[k]["bill"]-1)>0.10 for k in ks)/len(ks),3))
same=0;n=0
for k in ks:
    a,b=P[k]["declared_names"],H[k]["declared_names"]
    if a is None or b is None: continue
    n+=1; same+= set(a)==set(b)
print("identical declared sets pol vs H:", same, "/", n, round(same/n,3))
