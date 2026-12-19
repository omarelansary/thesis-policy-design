"""Audit recomputation 1: corrected accuracy, cost per success, any-route place_order, GLM wrapper split, request ratios.
Run from design/package-v5: python3 -I inputs/rq/ws6/audit/recompute1.py"""
import json, random, collections, math
D = "inputs/rq/ws6/data/"
resc = {(o["folder"], t): v["success"] for o in json.load(open(D + "rescore.json")) for t, v in o["graded"].items()}
rows = [json.loads(l) for l in open(D + "taskpasses.jsonl")]
R = collections.defaultdict(dict)
for r in rows:
    r["succ_frozen"] = bool(r["success"]); r["succ"] = resc.get((r["folder"], r["task"]), r["succ_frozen"])
    R[(r["model"], r["arm"])][r["task"]] = r
def scen(t): return t.split("_")[0]
def boot(fn, keys, B=2000, seed=777):
    sc = collections.defaultdict(list)
    for k in keys: sc[scen(k)].append(k)
    cl = sorted(sc); rnd = random.Random(seed); out = []
    for _ in range(B):
        ks = [k for c in (rnd.choice(cl) for _ in cl) for k in sc[c]]
        out.append(fn(ks))
    out.sort(); return out[int(0.025 * B)], out[int(0.975 * B) - 1]
def pair(m, a, b): A, B = R[(m, a)], R[(m, b)]; return A, B, sorted(set(A) & set(B))
contr = [("deepseek","pol","a1"),("deepseek","pol","pol_nocon"),("deepseek","pol_nocon","a1"),("gptoss","pol","a1"),("glm","pol","a1")]
print("== corrected vs frozen accuracy (own bootstrap, seed 777)")
res = {}
for m,a,b in contr:
    A,B,ks = pair(m,a,b); n=len(ks)
    for lab,key in (("frozen","succ_frozen"),("corrected","succ")):
        acc = lambda ks_: sum(A[k][key]-B[k][key] for k in ks_)/len(ks_)
        d = acc(ks); lo,hi = boot(acc, ks)
        sa = sum(A[k][key] for k in ks); sb = sum(B[k][key] for k in ks)
        print(f"{m} {a}/{b} {lab}: n={n} A={sa/n:.4f} B={sb/n:.4f} diff={d:+.4f} [{lo:+.3f},{hi:+.3f}] succ {sa} {sb}")
    bill = lambda ks_: sum(A[k]["bill"] for k in ks_)/sum(B[k]["bill"] for k in ks_)
    print("   bill ratio", round(bill(ks),4), [round(x,3) for x in boot(bill, ks)])
    # cps
    def cps(ks_):
        sa=sum(A[k]["succ"] for k in ks_); sb=sum(B[k]["succ"] for k in ks_)
        return (sum(A[k]["bill"] for k in ks_)/sa)/(sum(B[k]["bill"] for k in ks_)/sb)
    print("   cps", round(cps(ks),4), [round(x,3) for x in boot(cps, ks)])
    def cps_f(ks_):
        sa=sum(A[k]["succ_frozen"] for k in ks_); sb=sum(B[k]["succ_frozen"] for k in ks_)
        return (sum(A[k]["bill"] for k in ks_)/sa)/(sum(B[k]["bill"] for k in ks_)/sb)
    print("   cps frozen grading", round(cps_f(ks),4))
# --- any route place_order
print("== place_order any route (events.jsonl)")
folders = {r["folder"] for r in rows}
po = collections.defaultdict(bool); po_n = collections.Counter()
for f in folders:
    try: fh = open(f + "/events.jsonl")
    except Exception as e: print("no events", f); continue
    for l in fh:
        e = json.loads(l)
        if e.get("type")=="call" and ("place_order" in str(e.get("name")) or "place_order" in str(e.get("inner"))):
            po[(f, e["task"])] = True
cnt = collections.Counter(); tot = collections.Counter()
for r in rows:
    k=(r["model"], r["arm"]); tot[k]+=1; cnt[k]+= po[(r["folder"], r["task"])]
for k in sorted(tot): print(k, cnt[k], "/", tot[k])
# E7 splits
print("== E7 splits")
for m,a,b in [("deepseek","pol","a1"),("gptoss","pol","a1"),("glm","pol","a1")]:
    A,B,ks = pair(m,a,b)
    P = [k for k in ks if po[(A[k]["folder"],k)] or po[(B[k]["folder"],k)]]
    N = [k for k in ks if k not in set(P)]
    bill = lambda ks_: sum(A[k]["bill"] for k in ks_)/sum(B[k]["bill"] for k in ks_)
    acc = lambda ks_: sum(A[k]["succ"]-B[k]["succ"] for k in ks_)/len(ks_)
    print(m, "excl:", len(N), round(bill(N),4), [round(x,3) for x in boot(bill,N)], "acc", round(acc(N),4), "| attempt-set:", len(P), round(bill(P),4), [round(x,3) for x in boot(bill,P)], "acc", round(acc(P),4))
