"""Self-checks for the statistics workstream: (1) delete the k most favourable / least favourable scenarios; (2) split matched pairs by the 2026-12-18 08:41Z network switch
(a pair is 'late' if either arm started after the switch); (3) which side of 1 the percentile upper limit falls for gpt-oss under each deletion.
Output sensitivity.json. python3 -I sensitivity.py"""
import sys, os, json, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()
SW = "2026-12-18T08:41:00Z"


def ci(a, b, dd, nn, B=2000, seed=20261213):
    G = len(a); rnd = random.Random(seed); bs = []; bd = []
    for _ in range(B):
        idx = [rnd.randrange(G) for _ in range(G)]
        bs.append(sum(a[i] for i in idx) / sum(b[i] for i in idx)); bd.append(sum(dd[i] for i in idx) / sum(nn[i] for i in idx))
    bs.sort(); bd.sort()
    return {"G": G, "ratio": round(sum(a) / sum(b), 4), "ci": [round(bs[int(.025 * B)], 4), round(bs[int(.975 * B) - 1], 4)], "acc": round(sum(dd) / sum(nn), 4), "acc_ci": [round(bd[int(.025 * B)], 4), round(bd[int(.975 * B) - 1], 4)]}


out = {}
for label in ("DS pol/a1", "GP pol/a1", "DS pol/H"):
    m, n, dn = L.CONTRASTS[label]
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    R = sum(a) / sum(b)
    infl = sorted(range(len(sc)), key=lambda i: (a[i] - R * b[i]))       # most favourable (policy cheaper than R-scaled A1) first
    o = {"all": ci(a, b, dd, nn)}
    for k in (3, 5, 10):
        keep = [i for i in range(len(sc)) if i not in set(infl[:k])]
        o[f"drop {k} most favourable scenarios"] = ci([a[i] for i in keep], [b[i] for i in keep], [dd[i] for i in keep], [nn[i] for i in keep])
        keep = [i for i in range(len(sc)) if i not in set(infl[-k:])]
        o[f"drop {k} least favourable scenarios"] = ci([a[i] for i in keep], [b[i] for i in keep], [dd[i] for i in keep], [nn[i] for i in keep])
    A, Bm = d[(m, n)], d[(m, dn)]
    for nm, pred in (("pairs started before the switch", lambda ta, tb: ta < SW and tb < SW), ("pairs with an arm after the switch", lambda ta, tb: not (ta < SW and tb < SW))):
        by = {}
        for t in set(A) & set(Bm):
            if pred(A[t]["first_ts"] or "", Bm[t]["first_ts"] or ""):
                x = by.setdefault(A[t]["scen"], [0.0, 0.0, 0, 0]); x[0] += A[t]["bill"]; x[1] += Bm[t]["bill"]; x[2] += int(A[t]["success"]) - int(Bm[t]["success"]); x[3] += 1
        ks = sorted(by)
        if len(ks) > 5:
            r = ci([by[k][0] for k in ks], [by[k][1] for k in ks], [by[k][2] for k in ks], [by[k][3] for k in ks]); r["tasks"] = sum(by[k][3] for k in ks); o[nm] = r
    out[label] = o
    print(label)
    for k, v in o.items(): print("  ", k, v)
json.dump(out, open(os.path.join(L.HERE, "sensitivity.json"), "w"), indent=1)
