"""Q2: variance structure. Between-scenario vs within-scenario (across the 3 variants) variance, ICC, design effect, effective sample size, and what the
3 variants per scenario added relative to more scenarios (actual cluster-robust SEs for 1, 2, 3 variants per scenario and for 46 scenarios x 3 variants).
Outputs variance.json. python3 -I variance.py"""
import sys, os, json, math, random, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()


def anova(groups):
    """unbalanced one-way ANOVA on list of lists. returns dict."""
    k = len(groups); N = sum(len(g) for g in groups)
    gm = sum(sum(g) for g in groups) / N
    ssb = sum(len(g) * (sum(g) / len(g) - gm) ** 2 for g in groups)
    ssw = sum(sum((x - sum(g) / len(g)) ** 2 for x in g) for g in groups)
    msb = ssb / (k - 1); msw = ssw / (N - k)
    n0 = (N - sum(len(g) ** 2 for g in groups) / N) / (k - 1)
    sb = max(0.0, (msb - msw) / n0); sw = msw
    rho = sb / (sb + sw) if sb + sw > 0 else float("nan")
    mbar = N / k
    de = 1 + (mbar - 1) * rho
    return {"k": k, "N": N, "var_between": sb, "var_within": sw, "icc": rho, "design_effect": de, "n_eff": N / de, "m_bar": mbar}


def icc_boot(groups, B=1000, seed=3):
    rnd = random.Random(seed); out = []
    for _ in range(B):
        g = [groups[rnd.randrange(len(groups))] for _ in groups]
        out.append(anova(g)["icc"])
    out.sort()
    return [round(out[int(.025 * B)], 3), round(out[int(.975 * B) - 1], 3)]


def lin_se_from_tasks(tasks, vsel=None):
    """tasks: list of (scen, a, b, sa, sb). returns se_log_ratio, se_acc_diff (cluster-robust linearised)."""
    by = {}
    for s, a, b, x, y in tasks:
        o = by.setdefault(s, [0.0, 0.0, 0, 0]); o[0] += a; o[1] += b; o[2] += x - y; o[3] += 1
    A = [v[0] for v in by.values()]; B = [v[1] for v in by.values()]; D = [v[2] for v in by.values()]; Nn = [v[3] for v in by.values()]
    R, se = L.lin_se_ratio(A, B); est, sed = L.lin_se_diff(D, Nn)
    return se / R, sed


out = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    S = L.scen_stats(d, m, n, dn)
    sc = sorted(S)
    tasks = []   # (scen, a, b, sa, sb, variant)
    for s in sc:
        for (t, a, b, x, y) in S[s]["tasks"]:
            tasks.append((s, a, b, x, y, int(t.rsplit("_", 1)[1])))
    R = sum(t[1] for t in tasks) / sum(t[2] for t in tasks)
    mb = sum(t[2] for t in tasks) / len(tasks)
    byS = lambda f: [[f(t) for t in tasks if t[0] == s] for s in sc]
    lg = byS(lambda t: math.log(t[1] / t[2]))
    lin = byS(lambda t: (t[1] - R * t[2]) / mb)
    dif = byS(lambda t: t[3] - t[4])
    la = byS(lambda t: math.log(t[1])); lb = byS(lambda t: math.log(t[2]))
    sa_ = byS(lambda t: t[3]); sb_ = byS(lambda t: t[4])
    o = {"scenarios": len(sc), "tasks": len(tasks)}
    for nm, g in (("log_bill_ratio_per_task", lg), ("linearised_bill_residual", lin), ("success_difference", dif),
                  ("log_bill_numerator_arm", la), ("log_bill_denominator_arm", lb), ("success_numerator_arm", sa_), ("success_denominator_arm", sb_)):
        a_ = anova(g); a_["icc_ci95_boot"] = icc_boot(g)
        o[nm] = {k: (round(v, 4) if isinstance(v, float) else v) for k, v in a_.items()}
    # share of total variance of the paired quantity that is stable within scenario
    # designs
    rnd = random.Random(11)
    full = lin_se_from_tasks([t[:5] for t in tasks])
    designs = {"139 scenarios x 3 variants (observed)": full}
    for v in (1, 2):
        ses = []
        for _ in range(300):
            sel = []
            for s in sc:
                ts = [t for t in tasks if t[0] == s]
                sel += rnd.sample(ts, min(v, len(ts)))
            ses.append(lin_se_from_tasks([t[:5] for t in sel]))
        designs[f"139 scenarios x {v} random variant(s)"] = (statistics.mean(x[0] for x in ses), statistics.mean(x[1] for x in ses))
    ses = []
    for _ in range(300):
        sub = set(rnd.sample(sc, 46))
        ses.append(lin_se_from_tasks([t[:5] for t in tasks if t[0] in sub]))
    designs["46 scenarios x 3 variants (~139 tasks)"] = (statistics.mean(x[0] for x in ses), statistics.mean(x[1] for x in ses))
    ses = []
    for _ in range(300):
        sub = set(rnd.sample(sc, 17))
        ses.append(lin_se_from_tasks([t[:5] for t in tasks if t[0] in sub]))
    designs["17 scenarios x 3 variants (~51 tasks)"] = (statistics.mean(x[0] for x in ses), statistics.mean(x[1] for x in ses))
    ses = []
    for _ in range(300):
        sub = set(rnd.sample(sc, 51)); sel = []
        for s in sub:
            ts = [t for t in tasks if t[0] == s]; sel += rnd.sample(ts, 1)
        ses.append(lin_se_from_tasks([t[:5] for t in sel]))
    designs["51 scenarios x 1 variant (~51 tasks)"] = (statistics.mean(x[0] for x in ses), statistics.mean(x[1] for x in ses))
    o["design_se"] = {k: {"se_log_ratio": round(v[0], 4), "se_acc_diff": round(v[1], 4)} for k, v in designs.items()}
    s1 = designs["139 scenarios x 1 random variant(s)"]; s3 = designs["139 scenarios x 3 variants (observed)"]; s46 = designs["46 scenarios x 3 variants (~139 tasks)"]
    o["information_ratios"] = {
        "info(3 variants)/info(1 variant), bill": round((s1[0] / s3[0]) ** 2, 2), "info(3 variants)/info(1 variant), accuracy": round((s1[1] / s3[1]) ** 2, 2),
        "info(139 scen x 1 variant)/info(46 scen x 3 variants) (same 139 tasks), bill": round((s46[0] / s1[0]) ** 2, 2),
        "same, accuracy": round((s46[1] / s1[1]) ** 2, 2),
        "if tasks were independent the first ratio would be": 3.0}
    out[label] = o
json.dump(out, open(os.path.join(L.HERE, "variance.json"), "w"), indent=1)
for k, v in out.items():
    print(k)
    for nm in ("log_bill_ratio_per_task", "linearised_bill_residual", "success_difference", "log_bill_numerator_arm", "success_numerator_arm"):
        x = v[nm]; print("  ", nm, "icc", x["icc"], x["icc_ci95_boot"], "DE", x["design_effect"], "neff", x["n_eff"])
    print("  ", v["design_se"]); print("  ", v["information_ratios"])
