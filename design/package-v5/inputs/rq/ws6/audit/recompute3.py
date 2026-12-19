"""Audit recomputation 3: subsample table at G=17 (500 scenario subsets without replacement, all variants kept, inner percentile bootstrap B=200).
Own seed; spot check of statistics/subsample.json. python3 -I inputs/rq/ws6/audit/recompute3.py (from design/package-v5)"""
import json, random, collections
D = "inputs/rq/ws6/data/"
rows = [json.loads(l) for l in open(D + "taskpasses.jsonl")]
R = collections.defaultdict(dict)
for r in rows: R[(r["model"], r["arm"])][r["task"]] = r
def stats(m,a,b):
    A,B = R[(m,a)],R[(m,b)]; per = collections.defaultdict(lambda:[0.0,0.0])
    for k in set(A)&set(B):
        s=k.split("_")[0]; per[s][0]+=A[k]["bill"]; per[s][1]+=B[k]["bill"]
    return per
G=17; NSUB=500; BIN=200
out={}
for m,a,b in [("deepseek","pol","a1"),("gptoss","pol","a1"),("deepseek","pol","pol_nocon"),("glm","pol","a1")]:
    per = stats(m,a,b); sc = sorted(per); full = sum(per[s][0] for s in sc)/sum(per[s][1] for s in sc)
    rnd = random.Random(4242); pts=[]; res=0; res_dear=0; same=0
    for _ in range(NSUB):
        sub = rnd.sample(sc, G); pt = sum(per[s][0] for s in sub)/sum(per[s][1] for s in sub)
        bs=[]
        for _ in range(BIN):
            ch=[rnd.choice(sub) for _ in range(G)]; bs.append(sum(per[s][0] for s in ch)/sum(per[s][1] for s in ch))
        bs.sort(); lo, hi = bs[int(0.025*BIN)], bs[int(0.975*BIN)-1]
        pts.append(pt); res += hi<1; res_dear += lo>1; same += (pt<1)==(full<1)
    pts.sort()
    print(f"{m} {a}/{b} full {full:.3f}: p5 {pts[int(.05*NSUB)]:.3f} p50 {pts[NSUB//2]:.3f} p95 {pts[int(.95*NSUB)-1]:.3f}  P(resolved cheaper) {res/NSUB:.2f} P(resolved dearer) {res_dear/NSUB:.3f} P(same side) {same/NSUB:.2f}")
