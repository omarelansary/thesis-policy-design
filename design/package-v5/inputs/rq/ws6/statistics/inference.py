"""Q3: alternative inference for the five contrasts. Percentile (frozen), bootstrap-t (studentised, log scale), BCa (scenario jackknife acceleration),
linearised t, delete-one jackknife, naive task-level bootstrap, geometric-mean paired ratio, Bayesian bootstrap over scenarios (Dirichlet(1,..,1)),
scenario-level arm-swap randomisation test, cost-per-success ratio. Output inference.json. python3 -I inference.py"""
import sys, os, json, math, random, operator, statistics
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

B_MAIN = 20000
rows, d = L.load()


def boot_idx(rnd, G):
    return rnd.choices(range(G), k=G)


def ratio_stats(a, b, ch):
    ig = operator.itemgetter(*ch)
    return sum(ig(a)) / sum(ig(b))


def bca(est, boots, jack, alpha=0.05):
    boots = sorted(boots); B = len(boots)
    p0 = sum(1 for x in boots if x < est) / B
    z0 = L.norm_ppf(min(max(p0, 1 / B), 1 - 1 / B))
    jm = sum(jack) / len(jack)
    num = sum((jm - j) ** 3 for j in jack); den = 6 * (sum((jm - j) ** 2 for j in jack)) ** 1.5
    acc = num / den if den else 0.0
    out = []
    for q in (alpha / 2, 1 - alpha / 2):
        z = L.norm_ppf(q)
        adj = L.norm_cdf(z0 + (z0 + z) / (1 - acc * (z0 + z)))
        out.append(L.pct(boots, adj))
    return out, z0, acc


def dirichlet(rnd, G):
    e = [rnd.expovariate(1.0) for _ in range(G)]
    s = sum(e)
    return [x / s for x in e]


res = {}
for label, (m, n, dn) in L.CONTRASTS.items():
    S = L.scen_stats(d, m, n, dn); sc, a, b, dd, nn = L.arrays(S)
    G = len(sc); R = sum(a) / sum(b); acc = sum(dd) / sum(nn)
    o = {"G": G, "tasks": sum(nn), "ratio": round(R, 4), "acc_diff": round(acc, 4)}
    # --- main bootstrap (B_MAIN), keeps draws for percentile, bootstrap-t, BCa; seed fixed
    rnd = random.Random(20261219)
    bs = []; tt = []; bd = []; td = []
    for _ in range(B_MAIN):
        ch = boot_idx(rnd, G); ig = operator.itemgetter(*ch)
        A_ = ig(a); B_ = ig(b); D_ = ig(dd); N_ = ig(nn)
        r = sum(A_) / sum(B_); bs.append(r)
        sB = sum(B_)
        se = math.sqrt(G / (G - 1) * sum((x - r * y) ** 2 for x, y in zip(A_, B_))) / sB
        tt.append((math.log(r) - math.log(R)) / (se / r))
        e = sum(D_) / sum(N_); bd.append(e)
        sN = sum(N_)
        sed = math.sqrt(G / (G - 1) * sum((x - e * y) ** 2 for x, y in zip(D_, N_))) / sN
        td.append((e - acc) / sed if sed > 0 else 0.0)
    bss = sorted(bs); bds = sorted(bd)
    se_lin = None
    Rr, se = L.lin_se_ratio(a, b); se_log = se / Rr
    estd, sed = L.lin_se_diff(dd, nn)
    # jackknife
    jr = [sum(a[:i] + a[i + 1:]) / sum(b[:i] + b[i + 1:]) for i in range(G)]
    jd = [sum(dd[:i] + dd[i + 1:]) / sum(nn[:i] + nn[i + 1:]) for i in range(G)]
    tts = sorted(tt); tds = sorted(td)
    ci = {}
    ci["percentile B=20000"] = [L.pct(bss, .025), L.pct(bss, .975)]
    ci["bootstrap-t (log scale)"] = [math.exp(math.log(R) - L.pct(tts, .975) * se_log), math.exp(math.log(R) - L.pct(tts, .025) * se_log)]
    bc, z0, ac = bca(R, bs, jr)
    ci["BCa (scenario jackknife)"] = bc
    ci["linearised t on log scale (df=138)"] = [math.exp(math.log(R) - L.t_ppf975(G - 1) * se_log), math.exp(math.log(R) + L.t_ppf975(G - 1) * se_log)]
    ci["linearised normal on ratio"] = [R - 1.96 * se, R + 1.96 * se]
    ci["bayesian bootstrap 95% credible"] = None
    # naive task-level bootstrap (ignores clustering), for contrast
    tasks = [(t[1], t[2]) for s in sc for t in S[s]["tasks"]]
    rn = random.Random(5); nb = []
    for _ in range(2000):
        ch = rn.choices(range(len(tasks)), k=len(tasks)); ig = operator.itemgetter(*ch)
        ta = sum(x[0] for x in ig(tasks)); tb = sum(x[1] for x in ig(tasks)); nb.append(ta / tb)
    nb.sort(); ci["naive task-level percentile (ignores clustering)"] = [L.pct(nb, .025), L.pct(nb, .975)]
    # seeds / B variation for the percentile upper limit
    ups = []
    for sd in range(12):
        r2 = random.Random(1000 + sd); x = sorted(ratio_stats(a, b, boot_idx(r2, G)) for _ in range(2000)); ups.append(L.pct(x, .975))
    o["percentile_upper_limit_over_12_seeds_B2000"] = [round(min(ups), 4), round(statistics.median(ups), 4), round(max(ups), 4)]
    o["one_sided_boot_P(ratio>=1)"] = round(sum(1 for x in bs if x >= 1) / B_MAIN, 4)
    o["jackknife_delete_one_ratio_min_max"] = [round(min(jr), 4), round(max(jr), 4)]
    o["jackknife_upper_limit_ge_1_count"] = sum(1 for x in jr if x >= 1)
    o["bca_z0_accel"] = [round(z0, 4), round(ac, 5)]
    # --- Bayesian bootstrap
    rb = random.Random(77); K = 20000
    pr = []; pa = []
    for _ in range(K):
        w = dirichlet(rb, G)
        pr.append(sum(x * y for x, y in zip(w, a)) / sum(x * y for x, y in zip(w, b)))
        pa.append(sum(x * y for x, y in zip(w, dd)) / sum(x * y for x, y in zip(w, nn)))
    prs = sorted(pr)
    ci["bayesian bootstrap 95% credible"] = [L.pct(prs, .025), L.pct(prs, .975)]
    pas = sorted(pa)
    bb = {"ratio_median": round(L.pct(prs, .5), 4), "ratio_credible95": [round(L.pct(prs, .025), 4), round(L.pct(prs, .975), 4)],
          "acc_median": round(L.pct(pas, .5), 4), "acc_credible95": [round(L.pct(pas, .025), 4), round(L.pct(pas, .975), 4)]}
    f = lambda c: round(sum(1 for i in range(K) if c(pr[i], pa[i])) / K, 4)
    bb["P(ratio<1)"] = f(lambda r, e: r < 1); bb["P(ratio<0.95)"] = f(lambda r, e: r < 0.95); bb["P(ratio<0.90)"] = f(lambda r, e: r < 0.90)
    bb["P(acc>0)"] = f(lambda r, e: e > 0); bb["P(acc>-0.05)"] = f(lambda r, e: e > -0.05); bb["P(acc>-0.075)"] = f(lambda r, e: e > -0.075); bb["P(acc>-0.10)"] = f(lambda r, e: e > -0.10)
    bb["P(ratio<1 and acc>-0.05)"] = f(lambda r, e: r < 1 and e > -0.05)
    bb["P(ratio<1 and acc>-0.10)"] = f(lambda r, e: r < 1 and e > -0.10)
    bb["P(ratio<1 and acc>0)"] = f(lambda r, e: r < 1 and e > 0)
    bb["P(ratio<0.95 and acc>-0.05)"] = f(lambda r, e: r < 0.95 and e > -0.05)
    o["bayesian_bootstrap"] = bb
    # --- accuracy intervals
    acc_ci = {"percentile B=20000": [L.pct(bds, .025), L.pct(bds, .975)],
              "bootstrap-t": [acc - L.pct(tds, .975) * sed, acc - L.pct(tds, .025) * sed],
              "linearised t (df=138)": [acc - L.t_ppf975(G - 1) * sed, acc + L.t_ppf975(G - 1) * sed]}
    bcd, z0d, acd = bca(acc, bd, jd); acc_ci["BCa"] = bcd
    o["acc_ci95"] = {k: [round(x, 4) for x in v] for k, v in acc_ci.items()}
    # --- geometric mean paired ratio (per task) and per scenario; cluster bootstrap
    lt = [[math.log(t[1] / t[2]) for t in S[s]["tasks"]] for s in sc]
    gm_t = math.exp(sum(sum(x) for x in lt) / sum(len(x) for x in lt))
    ls = [math.log(a[i] / b[i]) for i in range(G)]
    gm_s = math.exp(sum(ls) / G)
    rg = random.Random(31); gb = []; gs = []; mb = []
    sums_lt = [sum(x) for x in lt]; lens_lt = [len(x) for x in lt]
    for _ in range(5000):
        ch = boot_idx(rg, G); ig = operator.itemgetter(*ch)
        gb.append(math.exp(sum(ig(sums_lt)) / sum(ig(lens_lt)))); gs.append(math.exp(sum(ig(ls)) / G))
    gb.sort(); gs.sort()
    med_task = statistics.median([t[1] / t[2] for s in sc for t in S[s]["tasks"]])
    o["geometric_mean_paired_ratio"] = {"per_task": round(gm_t, 4), "per_task_ci95": [round(L.pct(gb, .025), 4), round(L.pct(gb, .975), 4)],
                                        "per_scenario": round(gm_s, 4), "per_scenario_ci95": [round(L.pct(gs, .025), 4), round(L.pct(gs, .975), 4)],
                                        "median_task_ratio": round(med_task, 4), "share_of_tasks_cheaper": round(sum(1 for s in sc for t in S[s]["tasks"] if t[1] < t[2]) / sum(nn), 4)}
    # --- arm-swap randomisation test at scenario level
    rs = random.Random(99); cnt = 0; K2 = 40000; obs = abs(math.log(R)); cnt1 = 0
    for _ in range(K2):
        sa = sb = 0.0
        for i in range(G):
            if rs.random() < 0.5: sa += a[i]; sb += b[i]
            else: sa += b[i]; sb += a[i]
        v = math.log(sa / sb)
        if abs(v) >= obs: cnt += 1
        if v <= math.log(R): cnt1 += 1
    o["randomisation_test_scenario_swap"] = {"p_two_sided": round((cnt + 1) / (K2 + 1), 4), "p_one_sided_cheaper": round((cnt1 + 1) / (K2 + 1), 4)}
    # --- cost per success
    sa_ = [S[s]["sa"] for s in sc]; sb2 = [S[s]["sb"] for s in sc]
    cps = lambda ia, ib, ja, jb: (sum(ia) / sum(ja)) / (sum(ib) / sum(jb))
    est_c = cps(a, b, sa_, sb2)
    rc = random.Random(55); cb = []
    for _ in range(5000):
        ch = boot_idx(rc, G); ig = operator.itemgetter(*ch)
        cb.append((sum(ig(a)) / sum(ig(sa_))) / (sum(ig(b)) / sum(ig(sb2))))
    cb.sort()
    o["cost_per_success"] = {"numerator_arm_per_success": round(sum(a) / sum(sa_), 0), "denominator_arm_per_success": round(sum(b) / sum(sb2), 0), "ratio": round(est_c, 4),
                             "ci95": [round(L.pct(cb, .025), 4), round(L.pct(cb, .975), 4)], "successes": [sum(sa_), sum(sb2)]}
    pcs = []
    rb2 = random.Random(8)
    for _ in range(10000):
        w = dirichlet(rb2, G); pcs.append((sum(x * y for x, y in zip(w, a)) / sum(x * y for x, y in zip(w, sa_))) / (sum(x * y for x, y in zip(w, b)) / sum(x * y for x, y in zip(w, sb2))))
    o["cost_per_success"]["P(ratio<1) bayes boot"] = round(sum(1 for x in pcs if x < 1) / len(pcs), 4)
    o["cost_per_success"]["P(ratio<0.9) bayes boot"] = round(sum(1 for x in pcs if x < 0.9) / len(pcs), 4)
    o["ci95_ratio"] = {k: [round(x, 4) for x in v] for k, v in ci.items()}
    o["se_log_linearised"] = round(se_log, 4); o["se_acc_linearised"] = round(sed, 4)
    res[label] = o
    print(label, {k: [round(x, 3) for x in v] for k, v in ci.items()})
json.dump(res, open(os.path.join(L.HERE, "inference.json"), "w"), indent=1)
