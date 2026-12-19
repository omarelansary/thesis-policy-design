"""Q1: would 50 tasks have told us the same? Random scenario subsets (all 3 variants kept) of size G from the 139 held-out scenarios.
mode 'wor' = without replacement (what the human asked; for G close to 139 the subsets overlap, spread is understated by about sqrt(1-G/139));
mode 'wr'  = with replacement (the observed sample treated as the population; valid for any G, including G > 139).
Each subset gets the frozen procedure: scenario-clustered percentile bootstrap (B inner replicates, 2.5/97.5%). Output subsample.json.
python3 -I subsample.py [R subsets] [B inner]"""
import sys, os, json, random, math, operator, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

GS_WOR = [5, 10, 17, 25, 35, 50, 70, 100, 139]
GS_WR = [5, 10, 17, 25, 35, 50, 70, 100, 139, 200, 300]
R_SUB = int(sys.argv[1]) if len(sys.argv) > 1 else 600
B_IN = int(sys.argv[2]) if len(sys.argv) > 2 else 300


def one(job):
    label, mode, G, seed = job
    rows, d = L.load()
    m, n, dn = L.CONTRASTS[label]
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    N = len(sc)
    fullR = sum(a) / sum(b); fulld = sum(dd) / sum(nn)
    rnd = random.Random(seed)
    nsub = 1 if (mode == "wor" and G >= N) else R_SUB
    res = []
    for _ in range(nsub):
        idx = list(range(N)) if (mode == "wor" and G >= N) else (rnd.sample(range(N), G) if mode == "wor" else rnd.choices(range(N), k=G))
        ga = [a[i] for i in idx]; gb = [b[i] for i in idx]; gd = [dd[i] for i in idx]; gn = [nn[i] for i in idx]
        R = sum(ga) / sum(gb); est = sum(gd) / sum(gn)
        bs = []; bd = []
        rg = range(G)
        for _b in range(B_IN):
            ch = rnd.choices(rg, k=G)
            ig = operator.itemgetter(*ch) if G > 1 else (lambda x, c=ch: (x[c[0]],))
            sb_ = sum(ig(gb))
            if sb_ > 0: bs.append(sum(ig(ga)) / sb_)
            sn_ = sum(ig(gn))
            bd.append(sum(ig(gd)) / sn_)
        bs.sort(); bd.sort()
        res.append((R, bs[int(.025 * len(bs))], bs[min(len(bs) - 1, int(.975 * len(bs)))], est, bd[int(.025 * len(bd))], bd[min(len(bd) - 1, int(.975 * len(bd)))]))
    return (label, mode, G, fullR, fulld, res)


def summarise(label, mode, G, fullR, fulld, res):
    n = len(res)
    pts = sorted(r[0] for r in res)
    q = lambda xs, p: L.pct(sorted(xs), p)
    side = -1 if fullR < 1 else 1                      # side of 1 of the full-sample point estimate
    dside = 1 if fulld > 0 else -1
    chp = sum(1 for r in res if r[2] < 1) / n          # resolved cheaper
    dear = sum(1 for r in res if r[1] > 1) / n         # resolved dearer
    o = {"label": label, "mode": mode, "G": G, "tasks": 3 * G, "subsets": n,
         "ratio_point_p5_p50_p95": [round(L.pct(pts, .05), 3), round(L.pct(pts, .5), 3), round(L.pct(pts, .95), 3)],
         "ratio_ci_width_median": round(q([r[2] - r[1] for r in res], .5), 3),
         "ratio_ci_width_p10_p90": [round(q([r[2] - r[1] for r in res], .1), 3), round(q([r[2] - r[1] for r in res], .9), 3)],
         "ratio_ci_median": [round(q([r[1] for r in res], .5), 3), round(q([r[2] for r in res], .5), 3)],
         "P_resolved_cheaper": round(chp, 3), "P_resolved_dearer": round(dear, 3), "P_not_resolved": round(1 - chp - dear, 3),
         "P_ci_excludes_1": round(chp + dear, 3),
         "P_point_same_side_as_full": round(sum(1 for r in res if (r[0] < 1) == (side < 0)) / n, 3),
         "acc_point_p5_p50_p95": [round(q([r[3] for r in res], .05), 3), round(q([r[3] for r in res], .5), 3), round(q([r[3] for r in res], .95), 3)],
         "acc_ci_width_median": round(q([r[5] - r[4] for r in res], .5), 3),
         "P_acc_sign_matches_full": round(sum(1 for r in res if (r[3] > 0) == (dside > 0) and r[3] != 0) / n, 3),
         "P_acc_ci_excludes_0": round(sum(1 for r in res if r[4] > 0 or r[5] < 0) / n, 3),
         "P_acc_lower_above_-0.05": round(sum(1 for r in res if r[4] > -0.05) / n, 3),
         "P_acc_lower_above_-0.10": round(sum(1 for r in res if r[4] > -0.10) / n, 3),
         "P_cheaper_resolved_and_acc_lower_above_-0.10": round(sum(1 for r in res if r[2] < 1 and r[4] > -0.10) / n, 3)}
    return o


if __name__ == "__main__":
    jobs = []
    for i, label in enumerate(L.CONTRASTS):
        for mode, gs in (("wor", GS_WOR), ("wr", GS_WR)):
            for G in gs:
                jobs.append((label, mode, G, 20261219 + 1000 * i + G + (7 if mode == "wr" else 0)))
    jobs.sort(key=lambda j: -j[2])
    with mp.Pool(4) as p:
        out = p.map(one, jobs, chunksize=1)
    summ = [summarise(*o) for o in out]
    summ.sort(key=lambda s: (list(L.CONTRASTS).index(s["label"]), s["mode"], s["G"]))
    json.dump({"R_subsets": R_SUB, "B_inner": B_IN, "note": "post hoc exploratory; percentile bootstrap inside each subset with B_inner replicates", "rows": summ}, open(os.path.join(L.HERE, "subsample.json"), "w"), indent=1)
    print("done", len(summ))
