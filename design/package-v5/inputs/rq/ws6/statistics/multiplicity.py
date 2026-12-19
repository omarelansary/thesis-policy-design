"""Multiplicity of the primary family. Two-sided z-based p-values from the cluster-robust linearised SE (log ratio; accuracy difference), Holm and Bonferroni
adjustment over (F3) the 3 primary bill contrasts, (F4) + GLM generality, (F8) + the 4 accuracy differences; Bonferroni-widened percentile intervals for F3.
python3 -I multiplicity.py  -> multiplicity.json"""
import sys, os, json, math, random, operator
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()
items = {}
bootd = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    R, se = L.lin_se_ratio(a, b); est, sed = L.lin_se_diff(dd, nn)
    items[label + " bill"] = (math.log(R) / (se / R), R, se / R)
    items[label + " accuracy"] = (est / sed, est, sed)
    rnd = random.Random(1); G = len(sc); bs = []
    for _ in range(40000):
        ig = operator.itemgetter(*rnd.choices(range(G), k=G)); bs.append(sum(ig(a)) / sum(ig(b)))
    bs.sort(); bootd[label] = bs
p2 = lambda z: 2 * (1 - L.norm_cdf(abs(z)))


def holm(ps):
    order = sorted(range(len(ps)), key=lambda i: ps[i]); adj = [0] * len(ps); run = 0
    for rank, i in enumerate(order):
        run = max(run, (len(ps) - rank) * ps[i]); adj[i] = min(1, run)
    return adj


out = {}
fam = {"F3 primary bill (DS pol/a1, DS pol/H, GP pol/a1)": ["DS pol/a1 bill", "DS pol/H bill", "GP pol/a1 bill"],
       "F4 + GLM generality bill": ["DS pol/a1 bill", "DS pol/H bill", "GP pol/a1 bill", "GLM pol/a1 bill"],
       "F8 + the four accuracy differences": [k for k in items if k.split()[0] + " " + k.split()[1] in ("DS pol/a1", "DS pol/H", "GP pol/a1", "GLM pol/a1")]}
for fn, keys in fam.items():
    ps = [p2(items[k][0]) for k in keys]; h = holm(ps)
    out[fn] = [{"test": k, "estimate": round(items[k][1], 4), "z": round(items[k][0], 3), "p_raw": round(p, 4), "p_bonferroni": round(min(1, p * len(keys)), 4), "p_holm": round(hh, 4)} for k, p, hh in zip(keys, ps, h)]
bon = {}
for label in ("DS pol/a1", "DS pol/H", "GP pol/a1"):
    bs = bootd[label]
    for k, alpha in (("95% (as frozen)", 0.05), ("Bonferroni k=3 (98.33%)", 0.05 / 3), ("Bonferroni k=4 (98.75%)", 0.05 / 4)):
        bon.setdefault(label, {})[k] = [round(L.pct(bs, alpha / 2), 4), round(L.pct(bs, 1 - alpha / 2), 4)]
out["bonferroni_percentile_intervals_bill_ratio"] = bon
json.dump(out, open(os.path.join(L.HERE, "multiplicity.json"), "w"), indent=1)
for fn, rs in out.items(): print(fn, json.dumps(rs, indent=0)[:1500])
