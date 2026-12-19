"""Analytic sample-size needs at the observed effect (log-ratio normal approximation, observed cluster-robust SE scaled as 1/sqrt(G)), the same for accuracy,
and a check of how often subsets of 19 held-out scenarios (the size of the development set) give a point estimate as low as the development estimate.
Output gneed.json. python3 -I gneed.py"""
import sys, os, json, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()
Z80 = 1.959964 + 0.841621
Z90 = 1.959964 + 1.281552
out = {"bill": {}, "accuracy": {}, "dev_point_check": {}}
sub = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    G = len(sc); R, se = L.lin_se_ratio(a, b); est, sed = L.lin_se_diff(dd, nn)
    s1 = (se / R) * math.sqrt(G); e = abs(math.log(R))
    out["bill"][label] = {"ratio": round(R, 4), "se_log_at_139": round(se / R, 4), "G_for_80pct_power": math.ceil((Z80 * s1 / e) ** 2), "G_for_90pct_power": math.ceil((Z90 * s1 / e) ** 2),
                          "tasks_for_80pct": 3 * math.ceil((Z80 * s1 / e) ** 2), "G_to_have_95CI_half_width_5pct": math.ceil((1.959964 * s1 / math.log(1.05)) ** 2),
                          "min_detectable_saving_pct_80_at_G139": round(100 * (1 - math.exp(-Z80 * se / R)), 1), "min_detectable_saving_pct_80_at_G17": round(100 * (1 - math.exp(-Z80 * s1 / math.sqrt(17))), 1),
                          "min_detectable_saving_pct_80_at_G500": round(100 * (1 - math.exp(-Z80 * s1 / math.sqrt(500))), 1)}
    s1a = sed * math.sqrt(G)
    out["accuracy"][label] = {"diff": round(est, 4), "se_at_139": round(sed, 4), "G_for_80pct_power_to_exclude_0": math.ceil((Z80 * s1a / abs(est)) ** 2) if abs(est) > 1e-9 else None,
                              "G_for_95CI_half_width_0.05": math.ceil((1.959964 * s1a / 0.05) ** 2), "G_for_95CI_half_width_0.075": math.ceil((1.959964 * s1a / 0.075) ** 2), "G_for_95CI_half_width_0.10": math.ceil((1.959964 * s1a / 0.10) ** 2),
                          "expected_95_half_width_at_G17": round(1.959964 * s1a / math.sqrt(17), 3)}
    sub[label] = (a, b)
rnd = random.Random(5)
for label, dev in (("DS H/a1", 0.677), ("DS H/a1 ", 0.82), ("GP pol/a1", 0.950), ("DS pol/a1", 0.879)):
    key = label.strip()
    a, b = sub[key]; G = len(a); cnt = 0; N = 20000; vals = []
    for _ in range(N):
        idx = rnd.sample(range(G), 19); r = sum(a[i] for i in idx) / sum(b[i] for i in idx); vals.append(r)
    vals.sort()
    out["dev_point_check"][f"{key} dev point {dev}"] = {"P(subset-of-19 ratio <= dev)": round(sum(1 for v in vals if v <= dev) / N, 4) if dev < 1 else None,
                                                       "P(subset-of-19 ratio >= dev)": round(sum(1 for v in vals if v >= dev) / N, 4), "subset19_p1_p5_p50_p95_p99": [round(L.pct(vals, q), 3) for q in (.01, .05, .5, .95, .99)]}
json.dump(out, open(os.path.join(L.HERE, "gneed.json"), "w"), indent=1)
print(json.dumps(out, indent=1))
