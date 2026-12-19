"""Typical-task (never-capped) and cap-prone strata for the five contrasts, using eval_analyze's definition (a task is cap-prone if either arm of the contrast did not complete: capped or policy-stopped).
Reproduces the frozen DS pol/a1 360 tasks 0.903 [0.858, 0.951]. Output strata.json. python3 -I strata.py"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L
rows, d = L.load()
out = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    A, B = d[(m, n)], d[(m, dn)]
    keys = sorted(set(A) & set(B))
    rt = {k for k in keys if A[k]["klass"] != "completed" or B[k]["klass"] != "completed"}
    res = {}
    for nm, ks in (("never_capped", [k for k in keys if k not in rt]), ("cap_prone", sorted(rt))):
        by = {}
        for k in ks:
            o = by.setdefault(A[k]["scen"], [0.0, 0.0, 0, 0]); o[0] += A[k]["bill"]; o[1] += B[k]["bill"]; o[2] += int(A[k]["success"]) - int(B[k]["success"]); o[3] += 1
        sc = sorted(by); G = len(sc); R = sum(by[s][0] for s in sc) / sum(by[s][1] for s in sc)
        rnd = random.Random(20261213); bs = []; bd = []
        for _ in range(2000):
            idx = [sc[rnd.randrange(G)] for _ in range(G)]
            bs.append(sum(by[s][0] for s in idx) / sum(by[s][1] for s in idx)); bd.append(sum(by[s][2] for s in idx) / sum(by[s][3] for s in idx))
        bs.sort(); bd.sort()
        res[nm] = {"tasks": len(ks), "scenarios": G, "ratio": round(R, 3), "ci": [round(bs[50], 3), round(bs[1949], 3)], "acc": round(sum(by[s][2] for s in sc) / len(ks), 3), "acc_ci": [round(bd[50], 3), round(bd[1949], 3)]}
    out[label] = res
    print(label, res)
json.dump(out, open(os.path.join(L.HERE, "strata.json"), "w"), indent=1)
