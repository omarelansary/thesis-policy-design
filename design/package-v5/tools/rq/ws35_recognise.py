#!/usr/bin/env python3
"""WS35: could reuse find the similar earlier task by the words of the request alone? Practice tasks (train and dev), offline, no model. In all runs so far the kind was given by the benchmark's task number.
Realistic order, as in our tests: first tasks of all kinds, one after another, then the later ones. A task may reuse the most similar earlier FIRST task if the similarity (Sim of ws8_memory.py, written on 22 December) reaches the threshold. The threshold for a kind is chosen on the other kinds only."""
import json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws8_memory as M
F = [t for s in ("train", "dev") for t in M.ids(s) if t.endswith("_1")]; L = [t for s in ("train", "dev") for t in M.ids(s) if not t.endswith("_1")]; random.Random(1).shuffle(F)
first = [(0, None)] + [M.Sim(F[:i]).rank(F[i])[0] for i in range(1, len(F))]; S = M.Sim(F); later = [S.rank(t)[0] for t in L]; TH = [x / 100 for x in range(20, 96, 5)]
def score(th, f, l): return sum(v >= th for v, s in f), sum(v >= th and M.scen(s) == M.scen(t) for t, (v, s) in l), sum(v >= th and M.scen(s) != M.scen(t) for t, (v, s) in l)
Fz, Lz = list(zip(F, first)), list(zip(L, later)); out = {"first tasks": len(F), "later tasks": len(L), "by threshold: first tasks given a wrong list, later tasks right, later tasks wrong": {th: score(th, [x for _, x in Fz], Lz) for th in TH}}
fw = lr = lw = 0; used = []
for k in sorted({M.scen(t) for t in F}):
    best = max(TH, key=lambda th: (lambda a: a[1] - 3 * (a[0] + a[2]))(score(th, [x for t, x in Fz if M.scen(t) != k], [x for x in Lz if M.scen(x[0]) != k]))); used.append(best)
    a = score(best, [x for t, x in Fz if M.scen(t) == k], [x for x in Lz if M.scen(x[0]) == k]); fw += a[0]; lr += a[1]; lw += a[2]
out["threshold chosen on the other kinds"] = {"first tasks given a wrong list": fw, "later tasks right": lr, "later tasks given a wrong list": lw, "later tasks not recognised": len(L) - lr - lw, "thresholds used": sorted(set(used))}
json.dump(out, open(M.PK / "inputs/rq/ws35/recognise.json", "w"), indent=1); print(json.dumps(out, indent=1))
