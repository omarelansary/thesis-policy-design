"""WS6 statistics: shared helpers (offline, standard library only; run with python3 -I).
Data: inputs/rq/ws6/data/taskpasses.jsonl (read-only). All contrasts are matched task-passes; numerator arm first.
Per-scenario sufficient statistics: a_s = sum bill(num), b_s = sum bill(den), d_s = sum(success_num - success_den), n_s = matched tasks,
sa_s / sb_s = successes of num / den."""
import json, math, os, random, collections

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))        # .../inputs
DATA = os.path.join(HERE, "..", "data", "taskpasses.jsonl")

CONTRASTS = {   # label: (model, numerator arm, denominator arm, scenario restriction)
    "DS pol/a1": ("deepseek", "pol", "a1"),
    "DS pol/H": ("deepseek", "pol", "pol_nocon"),
    "DS H/a1": ("deepseek", "pol_nocon", "a1"),
    "GP pol/a1": ("gptoss", "pol", "a1"),
    "GLM pol/a1": ("glm", "pol", "a1"),
}
FROZEN = {  # frozen results (HELDOUT-RESULTS-2026-12-18.md section 1), for the reproduction check
    "DS pol/a1": (0.919, [0.868, 0.975], 0.029, [-0.005, 0.063]),
    "DS pol/H": (0.973, [0.918, 1.037], 0.012, [-0.024, 0.047]),
    "DS H/a1": (0.947, [0.899, 0.995], 0.019, [-0.017, 0.056]),
    "GP pol/a1": (0.904, [0.817, 1.006], 0.077, [0.014, 0.139]),
    "GLM pol/a1": (0.709, [0.634, 0.792], 0.427, [0.357, 0.496]),
}


def load():
    rows = [json.loads(l) for l in open(DATA)]
    d = collections.defaultdict(dict)
    for r in rows:
        d[(r["model"], r["arm"])][r["task"]] = r
    return rows, d


def scen_stats(d, model, num, den, only_scen=None):
    """Per-scenario arrays for a contrast. Returns dict scen -> dict(a,b,d,n,sa,sb,tasks)."""
    A, B = d[(model, num)], d[(model, den)]
    out = {}
    for t in sorted(set(A) & set(B)):
        r1, r2 = A[t], B[t]
        s = r1["scen"]
        if only_scen is not None and s not in only_scen:
            continue
        o = out.setdefault(s, {"a": 0.0, "b": 0.0, "d": 0, "n": 0, "sa": 0, "sb": 0, "tasks": []})
        o["a"] += r1["bill"]; o["b"] += r2["bill"]
        o["sa"] += int(r1["success"]); o["sb"] += int(r2["success"])
        o["d"] += int(r1["success"]) - int(r2["success"]); o["n"] += 1
        o["tasks"].append((t, r1["bill"], r2["bill"], int(r1["success"]), int(r2["success"])))
    return out


def arrays(S):
    sc = sorted(S)
    return sc, [S[s]["a"] for s in sc], [S[s]["b"] for s in sc], [S[s]["d"] for s in sc], [S[s]["n"] for s in sc]


def pct(sorted_list, q):
    n = len(sorted_list)
    i = q * (n - 1)
    lo = int(math.floor(i)); hi = min(lo + 1, n - 1)
    return sorted_list[lo] + (sorted_list[hi] - sorted_list[lo]) * (i - lo)


def norm_cdf(z): return 0.5 * (1 + math.erf(z / math.sqrt(2)))


def norm_ppf(p):
    # Acklam's algorithm
    a = [-3.969683028665376e+01, 2.209460984245205e+02, -2.759285104469687e+02, 1.383577518672690e+02, -3.066479806614716e+01, 2.506628277459239e+00]
    b = [-5.447609879822406e+01, 1.615858368580409e+02, -1.556989798598866e+02, 6.680131188771972e+01, -1.328068155288572e+01]
    c = [-7.784894002430293e-03, -3.223964580411365e-01, -2.400758277161838e+00, -2.549732539343734e+00, 4.374664141464968e+00, 2.938163982698783e+00]
    dd = [7.784695709041462e-03, 3.224671290700398e-01, 2.445134137142996e+00, 3.754408661907416e+00]
    pl = 0.02425
    if p < pl:
        q = math.sqrt(-2 * math.log(p))
        return (((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((dd[0]*q+dd[1])*q+dd[2])*q+dd[3])*q+1)
    if p > 1 - pl:
        q = math.sqrt(-2 * math.log(1 - p))
        return -(((((c[0]*q+c[1])*q+c[2])*q+c[3])*q+c[4])*q+c[5]) / ((((dd[0]*q+dd[1])*q+dd[2])*q+dd[3])*q+1)
    q = p - 0.5; r = q * q
    return (((((a[0]*r+a[1])*r+a[2])*r+a[3])*r+a[4])*r+a[5])*q / (((((b[0]*r+b[1])*r+b[2])*r+b[3])*r+b[4])*r+1)


def t_ppf975(df):
    """two-sided 95% t quantile via Cornish-Fisher / Hill expansion (adequate for df >= 3)."""
    z = 1.959964
    g1 = (z**3 + z) / 4; g2 = (5*z**5 + 16*z**3 + 3*z) / 96; g3 = (3*z**7 + 19*z**5 + 17*z**3 - 15*z) / 384
    return z + g1/df + g2/df**2 + g3/df**3


def t_ppf(p, df):
    z = norm_ppf(p)
    g1 = (z**3 + z) / 4; g2 = (5*z**5 + 16*z**3 + 3*z) / 96; g3 = (3*z**7 + 19*z**5 + 17*z**3 - 15*z) / 384
    return z + g1/df + g2/df**2 + g3/df**3


def lin_se_ratio(a, b):
    """cluster-robust (scenario) linearised SE of R = sum a / sum b; returns R, se(R)."""
    G = len(a); R = sum(a) / sum(b); sb = sum(b)
    se = math.sqrt(G / (G - 1) * sum((ai - R * bi) ** 2 for ai, bi in zip(a, b))) / sb
    return R, se


def lin_se_diff(d, n):
    G = len(d); N = sum(n); est = sum(d) / N
    se = math.sqrt(G / (G - 1) * sum((di - est * ni) ** 2 for di, ni in zip(d, n))) / N
    return est, se
