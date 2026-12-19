"""Audit recomputation 2: GLM wrapper split (corrected grading), gpt-oss purchase split, discordance, requests ratios, search counts.
python3 -I inputs/rq/ws6/audit/recompute2.py   (from design/package-v5)"""
import json, random, collections
D = "inputs/rq/ws6/data/"; W="inputs/rq/ws6/accuracy-anatomy/"
resc = {(o["folder"], t): v["success"] for o in json.load(open(D + "rescore.json")) for t, v in o["graded"].items()}
rows = [json.loads(l) for l in open(D + "taskpasses.jsonl")]
R = collections.defaultdict(dict)
for r in rows:
    r["sf"] = bool(r["success"]); r["sc"] = resc.get((r["folder"], r["task"]), r["sf"]); R[(r["model"], r["arm"])][r["task"]] = r
feat = {}
for l in open(W + "features.jsonl"):
    f = json.loads(l); feat[(f["model"], f["arm"], f["task"])] = f
meta = json.load(open(W + "task_meta.json"))
def scen(t): return t.split("_")[0]
def boot(fn, keys, B=2000, seed=777):
    sc = collections.defaultdict(list)
    for k in keys: sc[scen(k)].append(k)
    cl = sorted(sc); rnd = random.Random(seed); out = []
    for _ in range(B):
        out.append(fn([k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]))
    out.sort(); return round(out[int(0.025*B)],3), round(out[int(0.975*B)-1],3)
# --- GLM wrapper split
A, P = R[("glm","a1")], R[("glm","pol")]; ks = sorted(set(A)&set(P))
# definition 1: tools__call never used in A1 (features wrapper_calls==0), def 2: 'tools__call' not in called_names
nv1 = [k for k in ks if feat[("glm","a1",k)]["wrapper_calls"]==0]
nv2 = [k for k in ks if "tools__call" not in str(A[k]["called_names"])]
print("GLM never-wrapper def1 (features.wrapper_calls==0):", len(nv1), " def2 (called_names):", len(nv2), " same set:", set(nv1)==set(nv2))
for lab, key in (("frozen","sf"),("corrected","sc")):
    for name, S in (("never",nv1),("used",[k for k in ks if k not in set(nv1)])):
        a = sum(A[k][key] for k in S)/len(S); p = sum(P[k][key] for k in S)/len(S)
        d = lambda ks_: sum(P[k][key]-A[k][key] for k in ks_)/len(ks_)
        print(f"  {lab} {name}: n={len(S)} A1 {a:.3f} pol {p:.3f} diff {p-a:+.3f} {boot(d,S)}; contribution to total = {(p-a)*len(S)/len(ks):+.4f}")
    tot = sum(P[k][key]-A[k][key] for k in ks)/len(ks); print(f"  {lab} total diff {tot:+.4f}")
print(" A1 capped among never:", collections.Counter(A[k]["klass"] for k in nv1))
print(" A1 never & success (corrected):", sum(A[k]["sc"] for k in nv1), "frozen", sum(A[k]["sf"] for k in nv1))
# share of pol tasks avoiding wrapper / no search
print(" pol never wrapper:", sum(feat[("glm","pol",k)]["wrapper_calls"]==0 for k in ks), "/", len(ks), " pol no-search:", sum(feat[("glm","pol",k)]["n_search_calls"]==0 for k in ks))
print(" pol capped (klass) :", collections.Counter(P[k]["klass"] for k in ks))
# --- gpt-oss purchase split (oracle requires_purchase)
for m in ("gptoss","deepseek"):
    A, P = R[(m,"a1")], R[(m,"pol")]; ks = sorted(set(A)&set(P))
    req = [k for k in ks if meta[k]["requires_purchase"]]; non = [k for k in ks if not meta[k]["requires_purchase"]]
    for lab,key in (("frozen","sf"),("corrected","sc")):
        d = lambda ks_: sum(P[k][key]-A[k][key] for k in ks_)/len(ks_)
        print(m, lab, "req n", len(req), f"{d(req):+.3f}", boot(d,req), "| non n", len(non), f"{d(non):+.3f}", boot(d,non))
# --- gpt-oss discordance and repeat rates
A, P = R[("gptoss","a1")], R[("gptoss","pol")]; ks = sorted(set(A)&set(P))
for lab,key in (("frozen","sf"),("corrected","sc")):
    onlyP = sum(P[k][key] and not A[k][key] for k in ks); onlyA = sum(A[k][key] and not P[k][key] for k in ks)
    both = sum(P[k][key] and A[k][key] for k in ks); sa=sum(A[k][key] for k in ks); sp=sum(P[k][key] for k in ks)
    print("gptoss", lab, "only pol", onlyP, "only A1", onlyA, "both", both, "A1 succ repeated by pol", round(both/sa,3), f"({both}/{sa})", "pol succ repeated by A1", round(both/sp,3))
# --- requests per task
print("== requests")
for m,a,b in [("deepseek","pol","a1"),("gptoss","pol","a1"),("glm","pol","a1"),("deepseek","pol_nocon","a1")]:
    Aa,Bb = R[(m,a)],R[(m,b)]; ks = sorted(set(Aa)&set(Bb))
    # n_ok includes predictor call? predictor = request with n_tools==0
    tot = lambda ks_: sum(Aa[k]["n_ok"] for k in ks_)/sum(Bb[k]["n_ok"] for k in ks_)
    agent = lambda ks_: sum(Aa[k]["n_ok"]-(1 if Aa[k]["pred_n"] and Aa[k]["pred_n"]>0 else 0) for k in ks_)/sum(Bb[k]["n_ok"]-(1 if Bb[k]["pred_n"] and Bb[k]["pred_n"]>0 else 0) for k in ks_)
    print(m,a,b,"all ok requests ratio", round(tot(ks),3), boot(tot,ks), "agent-only", round(agent(ks),3), boot(agent,ks), "mean n_ok", round(sum(Aa[k]["n_ok"] for k in ks)/len(ks),1), round(sum(Bb[k]["n_ok"] for k in ks)/len(ks),1), "pred_n sample", Aa[ks[0]]["pred_n"])
# searches per task
for m in ("deepseek","gptoss","glm"):
    for arm in ("a1","pol"):
        S = R[(m,arm)]; print(m,arm,"searches/task", round(sum(r["searches"] for r in S.values())/len(S),2))
# A1 declared tools
