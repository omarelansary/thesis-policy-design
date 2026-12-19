"""Q5: operating characteristics of the frozen rule (addendum section 4) and multiplicity of the primary family.
Rule for margin m: SUPPORTED iff (a_DS) pol/a1 on DeepSeek resolved cheaper (95% percentile CI upper < 1) and accuracy lower > -m,
 and (a_GP) the same on gpt-oss, and ((b) DS pol/H resolved cheaper with accuracy lower > -m  OR  (c) forced control on gpt-oss (first 20 scenarios) shown dearer
 (bill CI lower > 1) or to lose accuracy (accuracy CI upper < 0)).  (c) is one reading of 'shows the rejected component to be dearer or to lose accuracy'.
'World' = the observed 139 scenarios resampled with replacement (the observed effects are the truth, so 'every effect is real at its observed size');
the 20 ablation scenarios are resampled separately. Also an analytic table over assumed true effects. Output decision.json. python3 -I decision.py [nsim]"""
import sys, os, json, math, random, operator, multiprocessing as mp
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

NSIM = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
B = 200
MS = (0.05, 0.075, 0.10)


def ci_of(a, b, dd, nn, ch, rnd):
    G = len(ch); rg = range(G)
    ga = [a[i] for i in ch]; gb = [b[i] for i in ch]; gd = [dd[i] for i in ch]; gn = [nn[i] for i in ch]
    bs = []; bd = []
    for _ in range(B):
        c = rnd.choices(rg, k=G); ig = operator.itemgetter(*c)
        bs.append(sum(ig(ga)) / sum(ig(gb))); bd.append(sum(ig(gd)) / sum(ig(gn)))
    bs.sort(); bd.sort()
    return (bs[int(.025 * B)], bs[int(.975 * B)], bd[int(.025 * B)], bd[int(.975 * B)])


def sim(seed):
    rows, d = L.load()
    arr = {}
    for k, (m, n, dn) in (("ds_a1", L.CONTRASTS["DS pol/a1"]), ("ds_H", L.CONTRASTS["DS pol/H"]), ("gp_a1", L.CONTRASTS["GP pol/a1"])):
        S = L.scen_stats(d, m, n, dn); arr[k] = (sorted(S),) + L.arrays(S)[1:]
    # align scenario index across contrasts (ds_a1, ds_H miss a few tasks but all 139 scenarios exist in each)
    sc = arr["ds_a1"][0]
    for k in arr: assert arr[k][0] == sc
    Sf = L.scen_stats(d, "gptoss", "pol_forcectl", "pol"); fa = L.arrays(Sf)[1:]
    rnd = random.Random(seed); G = len(sc); G2 = len(fa[0])
    out = {"a_ds": 0, "a_gp": 0, "b": 0, "c": 0, "joint_b": 0, "joint_c": 0}
    cnt = {m: {"a_ds": 0, "a_gp": 0, "b": 0, "supp": 0, "supp_b_only": 0} for m in MS}
    c_hit = 0
    res = []
    for _ in range(NSIM):
        ch = rnd.choices(range(G), k=G)
        r1 = ci_of(*arr["ds_a1"][1:], ch, rnd); r2 = ci_of(*arr["gp_a1"][1:], ch, rnd); r3 = ci_of(*arr["ds_H"][1:], ch, rnd)
        ch2 = rnd.choices(range(G2), k=G2); r4 = ci_of(*fa, ch2, rnd)
        c = (r4[0] > 1) or (r4[3] < 0)
        c_hit += c
        row = {"c": c}
        for m in MS:
            a1 = r1[1] < 1 and r1[2] > -m; a2 = r2[1] < 1 and r2[2] > -m; bb = r3[1] < 1 and r3[2] > -m
            row[m] = (a1, a2, bb)
        res.append(row)
    return res


if __name__ == "__main__":
    with mp.Pool(4) as p:
        parts = p.map(sim, [101, 202, 303, 404])
    res = [r for pt in parts for r in pt]
    N = len(res); out = {"nsim": N, "B_inner": B, "P_c": round(sum(r["c"] for r in res) / N, 4), "by_margin": {}}
    for m in MS:
        a1 = sum(r[m][0] for r in res) / N; a2 = sum(r[m][1] for r in res) / N; bb = sum(r[m][2] for r in res) / N
        sup = sum(1 for r in res if r[m][0] and r[m][1] and (r[m][2] or r["c"])) / N
        sup_b = sum(1 for r in res if r[m][0] and r[m][1] and r[m][2]) / N
        both_a = sum(1 for r in res if r[m][0] and r[m][1]) / N
        out["by_margin"][str(m)] = {"P_a_DS": round(a1, 3), "P_a_GP": round(a2, 3), "P_a_DS_and_a_GP": round(both_a, 3), "P_b": round(bb, 3),
                                    "P_b_or_c": round(sum(1 for r in res if r[m][2] or r["c"]) / N, 3),
                                    "P_supported": round(sup, 3), "P_supported_if_only_b_counted": round(sup_b, 3)}
    # analytic table: truth theta (true ratio) with observed SEs
    se = {"DS pol/a1": 0.0301, "GP pol/a1": 0.0531, "DS pol/H": 0.0318}
    obs = {"DS pol/a1": 0.9194, "GP pol/a1": 0.9041, "DS pol/H": 0.9727}
    pw = lambda theta, s: L.norm_cdf(-math.log(theta) / s - 1.959964)
    an = {}
    for k in se:
        an[k] = {str(t): round(pw(t, se[k]), 3) for t in (1.0, 0.98, 0.95, 0.92, 0.904, 0.90, 0.85, 0.80)}
    out["analytic_P_resolved_cheaper_at_true_ratio_with_observed_SE"] = an
    # required G for 80% / 90% power at observed effect
    need = {}
    for k in se:
        s1 = se[k] * math.sqrt(139)       # SE(log) per sqrt(G)
        e = abs(math.log(obs[k]))
        need[k] = {"true_ratio": obs[k], "G_80": math.ceil(((1.959964 + 0.841621) * s1 / e) ** 2), "G_90": math.ceil(((1.959964 + 1.281552) * s1 / e) ** 2), "tasks_80": 3 * math.ceil(((1.959964 + 0.841621) * s1 / e) ** 2)}
    out["G_needed_at_observed_effect"] = need
    # joint power under assumed truths (independent approximation; b_or_c approximated by b)
    tab = []
    for (t1, t2, t3) in ((0.919, 0.904, 0.973), (0.90, 0.90, 0.95), (0.90, 0.90, 0.90), (0.85, 0.85, 0.90), (0.80, 0.80, 0.90)):
        p = pw(t1, se["DS pol/a1"]) * pw(t2, se["GP pol/a1"]) * pw(t3, se["DS pol/H"])
        tab.append({"true_DS_pol/a1": t1, "true_GP_pol/a1": t2, "true_DS_pol/H": t3, "P_joint_approx_ignoring_accuracy_and_c": round(p, 3), "components": [round(pw(t1, se["DS pol/a1"]), 3), round(pw(t2, se["GP pol/a1"]), 3), round(pw(t3, se["DS pol/H"]), 3)]})
    out["analytic_joint_power_table"] = tab
    json.dump(out, open(os.path.join(L.HERE, "decision.json"), "w"), indent=1)
    print(json.dumps(out, indent=1)[:3000])
