"""Shared loading and statistics for the WS6 heterogeneity workstream. Offline, standard library only (run with python3 -I)."""
import json, math, random, collections, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(os.path.dirname(HERE), "data", "taskpasses.jsonl")
SWITCH = "2026-12-18T08:41:00Z"          # network switch (brief): DeepSeek and gpt-oss tasks after this time
SEED = 20261213
MODELS = ["deepseek", "gptoss", "glm"]
NONAPP = {"supervisor", "tools", "api_docs"}


def load():
    rows = [json.loads(l) for l in open(DATA)]
    d = {}
    for r in rows: d[(r["model"], r["arm"], r["task"])] = r
    return rows, d


ROWS, D = load()
TASKS = sorted({r["task"] for r in ROWS})
SCENS = sorted({r["scen"] for r in ROWS})

# ---- task covariates (from ground truth in the rows) and apps
TASKCOV = {}
for r in ROWS:
    TASKCOV.setdefault(r["task"], {k: r[k] for k in ["scen", "variant", "gt_difficulty", "gt_num_apps", "gt_num_apis", "gt_num_api_calls", "gt_num_solution_code_lines", "instruction"]})
APPS = collections.defaultdict(set)
for r in ROWS:
    if r["arm"] == "a1":
        APPS[r["task"]] |= set(r["apps_called"] or []) - NONAPP


def pair(model, A, B):
    """matched task keys and rows: list of (task, rowA, rowB)"""
    out = []
    for t in TASKS:
        a = D.get((model, A, t)); b = D.get((model, B, t))
        if a and b and a["bill"] and b["bill"]: out.append((t, a, b))
    return out


PAIRS = {"deepseek:pol/a1": ("deepseek", "pol", "a1"), "deepseek:nocon/a1": ("deepseek", "pol_nocon", "a1"),
         "deepseek:pol/nocon": ("deepseek", "pol", "pol_nocon"), "gptoss:pol/a1": ("gptoss", "pol", "a1"), "glm:pol/a1": ("glm", "pol", "a1")}


def pr(name):
    m, A, B = PAIRS[name]
    return pair(m, A, B)


def after_switch(r): return (r["first_ts"] or "") > SWITCH


# ---- scenario-clustered bootstrap on per-scenario sufficient statistics
def scen_stats(P, sel=None):
    """per scenario: [sumA, sumB, sum(dsucc), n, sum(logratio)]"""
    S = collections.OrderedDict()
    for t, a, b in P:
        if sel and not sel(t, a, b): continue
        s = a["scen"]; v = S.setdefault(s, [0.0, 0.0, 0.0, 0, 0.0])
        v[0] += a["bill"]; v[1] += b["bill"]; v[2] += int(bool(a["success"])) - int(bool(b["success"])); v[3] += 1; v[4] += math.log(a["bill"] / b["bill"])
    return S


def boot_ci(S, stat, B=2000, seed=SEED):
    """S: dict scen -> vector; stat: function(sum-vector)->value; returns est, lo, hi, boot list"""
    keys = list(S); G = len(keys)
    if G == 0: return None
    L = len(next(iter(S.values())))
    tot = [sum(S[k][i] for k in keys) for i in range(L)]
    est = stat(tot); rnd = random.Random(seed); bs = []
    vecs = [S[k] for k in keys]
    for _ in range(B):
        acc = [0.0] * L
        for _ in range(G):
            v = vecs[rnd.randrange(G)]
            for i in range(L): acc[i] += v[i]
        try: x = stat(acc)
        except ZeroDivisionError: continue
        if x == x: bs.append(x)
    bs.sort(); n = len(bs)
    return est, bs[int(.025 * n)], bs[min(n - 1, int(.975 * n))], bs


ratio_stat = lambda v: v[0] / v[1]
logratio_stat = lambda v: math.log(v[0] / v[1])
acc_stat = lambda v: v[2] / v[3]
gm_stat = lambda v: math.exp(v[4] / v[3])      # geometric mean of per-task ratio


def fmt(x, d=3): return "NA" if x is None else f"{x:.{d}f}"
def ci_s(c, d=3): return "NA" if c is None else f"{c[0]:.{d}f} [{c[1]:.{d}f}, {c[2]:.{d}f}]"


# ---- small linear algebra
def solve(A, b):
    n = len(A); M = [row[:] + [b[i]] for i, row in enumerate(A)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(M[r][i]))
        if abs(M[p][i]) < 1e-12: raise ValueError("singular")
        M[i], M[p] = M[p], M[i]
        for r in range(n):
            if r != i:
                f = M[r][i] / M[i][i]
                for c in range(i, n + 1): M[r][c] -= f * M[i][c]
    return [M[i][n] / M[i][i] for i in range(n)]


def inv(A):
    n = len(A); cols = [solve(A, [1.0 if i == j else 0.0 for i in range(n)]) for j in range(n)]
    return [[cols[j][i] for j in range(n)] for i in range(n)]


def ols_cluster(X, y, cl):
    """OLS with CR1 cluster-robust covariance. X rows include intercept. returns beta, se, G"""
    n, k = len(X), len(X[0])
    XtX = [[sum(X[i][a] * X[i][b] for i in range(n)) for b in range(k)] for a in range(k)]
    Xty = [sum(X[i][a] * y[i] for i in range(n)) for a in range(k)]
    beta = solve(XtX, Xty); Ai = inv(XtX)
    res = [y[i] - sum(X[i][a] * beta[a] for a in range(k)) for i in range(n)]
    g = collections.defaultdict(lambda: [0.0] * k)
    for i in range(n):
        for a in range(k): g[cl[i]][a] += X[i][a] * res[i]
    G = len(g); M = [[sum(v[a] * v[b] for v in g.values()) for b in range(k)] for a in range(k)]
    V = [[sum(Ai[a][c] * M[c][d] * Ai[d][b] for c in range(k) for d in range(k)) for b in range(k)] for a in range(k)]
    f = G / (G - 1) * (n - 1) / (n - k)
    se = [math.sqrt(max(V[a][a] * f, 0)) for a in range(k)]
    return beta, se, G


def pearson(x, y):
    n = len(x); mx = sum(x) / n; my = sum(y) / n
    sxx = sum((a - mx) ** 2 for a in x); syy = sum((b - my) ** 2 for b in y)
    return sum((a - mx) * (b - my) for a, b in zip(x, y)) / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")


def ranks(x):
    o = sorted(range(len(x)), key=lambda i: x[i]); r = [0.0] * len(x); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and x[o[j + 1]] == x[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y): return pearson(ranks(x), ranks(y))
