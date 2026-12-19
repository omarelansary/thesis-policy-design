"""WS6 bill anatomy, parts 1, 2, 3, 5: additive and multiplicative decomposition, turn profile, schema cost, tails, robust estimators,
strata and cost per solved task, secondary resources. Writes anatomy-*.json. Run: python3 -I anatomy.py"""
import collections, math, statistics, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws6/bill-anatomy")
from common import *

tp, calls, feat = load()
CONTR = [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1"), ("deepseek", "pol_nocon", "a1"),
         ("deepseek", "pol", "pol_nocon"), ("deepseek", "pol_noexp", "a1"), ("gptoss", "pol_forcectl", "pol"), ("glm", "pol_forcectl", "pol")]
C = {}
for m, a, b in CONTR:
    C[(m, a, b)] = Contrast(tp, feat, m, a, b)
    c = C[(m, a, b)]
    print(m, a, b, len(c.tasks), "tasks", len(c.scen), "scen", "ratio %.4f" % (bill_vec(c.point()[0]) / bill_vec(c.point()[1])), flush=True)


def name(k): return f"{k[0]}:{k[1]}/{k[2]}"


# ------------------------------------------------------------------ part 1a: additive decomposition (in points of B's bill; sums to ratio - 1)
def additive(c):
    def comp(name_):
        def f(a, b):
            def v(x):
                mf = x[FI["fresh"]] - x[FI["pfresh"]]; mc = x[FI["cached"]] - x[FI["pcached"]]
                mo = x[FI["comp"]] - x[FI["pcomp"]]; mr = x[FI["reas"]] - x[FI["preas"]]
                return {"fresh": mf, "cached": R_REF * mc, "reason": W_REF * mr, "visible": W_REF * (mo - mr),
                        "pred_fresh": x[FI["pfresh"]], "pred_cached": R_REF * x[FI["pcached"]], "pred_out": W_REF * x[FI["pcomp"]]}[name_]
            return (v(a) - v(b)) / bill_vec(b)
        return f
    out = {}
    for nm in ["fresh", "cached", "reason", "visible", "pred_fresh", "pred_cached", "pred_out"]:
        out[nm] = c.stat(comp(nm))
    out["total_minus_1"] = c.stat(lambda a, b: bill_vec(a) / bill_vec(b) - 1)
    return out


# ------------------------------------------------------------------ part 1b: multiplicative decomposition
def shap3(P0, h0, O0, P1, h1, O1, r=R_REF, w=W_REF):
    """Shapley split of log b1 - log b0 over the three factors P (prompt/request), h (cache-hit share), O (output/request); b = P(1-h(1-r)) + wO."""
    import itertools
    b = lambda P, h, O: P * (1 - h * (1 - r)) + w * O
    f0 = (P0, h0, O0); f1 = (P1, h1, O1); tot = [0.0, 0.0, 0.0]
    for perm in itertools.permutations(range(3)):
        cur = list(f0)
        for i in perm:
            before = math.log(b(*cur)); cur[i] = f1[i]; tot[i] += math.log(b(*cur)) - before
    return [t / 6 for t in tot]


def mult_parts(a, b):
    """returns dict of log-factors; arm A over arm B. Main = non-predictor requests."""
    def side(x):
        nmain = x[FI["n"]] - x[FI["pn"]]
        fresh = x[FI["fresh"]] - x[FI["pfresh"]]; cached = x[FI["cached"]] - x[FI["pcached"]]; comp = x[FI["comp"]] - x[FI["pcomp"]]
        prompt = fresh + cached
        main_bill = fresh + R_REF * cached + W_REF * comp
        return nmain, prompt / nmain, cached / prompt, comp / nmain, main_bill, bill_vec(x)
    nA, PA, hA, OA, mbA, tA = side(a); nB, PB, hB, OB, mbB, tB = side(b)
    sP, sh, sO = shap3(PB, hB, OB, PA, hA, OA)
    return {"requests": math.log(nA / nB), "prompt": sP, "cache": sh, "output": sO,
            "predictor_overhead": math.log((tA / mbA) / (tB / mbB)), "total": math.log(tA / tB)}


def mult(c):
    out = {}
    for k in ["requests", "prompt", "cache", "output", "predictor_overhead", "total"]:
        e, lo, hi = c.stat(lambda a, b, k=k: math.exp(mult_parts(a, b)[k]))
        out[k] = (e, lo, hi)
    # per-arm descriptives (matched sets)
    pa, pb = c.point()
    desc = {}
    for nm, x in (("A", pa), ("B", pb)):
        n = len(c.tasks)
        nmain = x[FI["n"]] - x[FI["pn"]]; prompt = x[FI["fresh"]] + x[FI["cached"]]
        desc[nm] = {"requests_per_task": x[FI["n"]] / n, "main_requests_per_task": nmain / n, "prompt_per_request": x[FI["prompt"]] / x[FI["n"]],
                    "cached_share": x[FI["cached"]] / prompt, "output_per_request": x[FI["comp"]] / x[FI["n"]],
                    "reasoning_share_of_output": x[FI["reas"]] / x[FI["comp"]], "bill_per_task": bill_vec(x) / n,
                    "pred_bill_per_task": (x[FI["pfresh"]] + R_REF * x[FI["pcached"]] + W_REF * x[FI["pcomp"]]) / n,
                    "pred_share_of_bill": (x[FI["pfresh"]] + R_REF * x[FI["pcached"]] + W_REF * x[FI["pcomp"]]) / bill_vec(x),
                    "share_fresh": x[FI["fresh"]] / bill_vec(x), "share_cached": R_REF * x[FI["cached"]] / bill_vec(x), "share_output": W_REF * x[FI["comp"]] / bill_vec(x),
                    "pred_out_tokens_per_pred": (x[FI["pcomp"]] / x[FI["pn"]]) if x[FI["pn"]] else None,
                    "pred_prompt_fresh_per_pred": (x[FI["pfresh"]] / x[FI["pn"]]) if x[FI["pn"]] else None,
                    "pred_cached_per_pred": (x[FI["pcached"]] / x[FI["pn"]]) if x[FI["pn"]] else None}
    return out, desc


# ------------------------------------------------------------------ part 1c: turn profile (bill by request index) and first-request cold start
BUCK = [(0, 0), (1, 4), (5, 9), (10, 19), (20, 29), (30, 39), (40, 999)]


def profile(c):
    """bill per task by request-index bucket for each arm; contribution to (1 - ratio) per bucket with CI. Request index counts the predictor as i = 0."""
    def per(arm, tasks):
        arr = []
        for t in tasks:
            row = [0.0] * len(BUCK)
            for q in calls[(c.model, arm, t)]:
                bl = (q["prompt"] - q["cached"]) + R_REF * q["cached"] + W_REF * q["completion"]
                pos = q["i"]
                for bi, (lo, hi) in enumerate(BUCK):
                    if lo <= pos <= hi: row[bi] += bl; break
            arr.append(row)
        return arr
    PA = per(c.A, c.tasks); PB = per(c.B, c.tasks)
    totB = lambda idx: sum(bill_vec(c.fB[j]) for j in idx)
    out = []
    for bi, (lo, hi) in enumerate(BUCK):
        contrib = c.task_stat(lambda idx, bi=bi: (sum(PB[j][bi] for j in idx) - sum(PA[j][bi] for j in idx)) / totB(idx))
        sB = sum(PB[j][bi] for j in range(len(c.tasks))); sA = sum(PA[j][bi] for j in range(len(c.tasks)))
        nA = sum(1 for t in c.tasks for q in calls[(c.model, c.A, t)] if lo <= q["i"] <= hi)
        nB = sum(1 for t in c.tasks for q in calls[(c.model, c.B, t)] if lo <= q["i"] <= hi)
        out.append({"bucket": f"{lo}-{hi}" if hi < 999 else f"{lo}+", "bill_A_per_task": sA / len(c.tasks), "bill_B_per_task": sB / len(c.tasks),
                    "requests_A_per_task": nA / len(c.tasks), "requests_B_per_task": nB / len(c.tasks), "saving_in_points_of_B_bill": contrib})
    return out


def first_main(arm, model, tasks):
    """first request with n_tools > 0 (the first agent request; for a1 this is request 0)."""
    rows = []
    for t in tasks:
        mv = [q for q in calls[(model, arm, t)] if q["n_tools"] > 0]
        if mv:
            q = mv[0]; rows.append((t, q["n_tools"], q["prompt"], q["cached"], q["completion"], q["i"]))
    return rows


def ols(X, y):
    """normal equations, small."""
    n = len(X[0]); A = [[sum(r[i] * r[j] for r in X) for j in range(n)] for i in range(n)]; bb = [sum(r[i] * yy for r, yy in zip(X, y)) for i in range(n)]
    for i in range(n):
        p = max(range(i, n), key=lambda r: abs(A[r][i])); A[i], A[p] = A[p], A[i]; bb[i], bb[p] = bb[p], bb[i]
        for r in range(i + 1, n):
            f = A[r][i] / A[i][i]
            for cc in range(i, n): A[r][cc] -= f * A[i][cc]
            bb[r] -= f * bb[i]
    x = [0.0] * n
    for i in reversed(range(n)):
        x[i] = (bb[i] - sum(A[i][j] * x[j] for j in range(i + 1, n))) / A[i][i]
    return x


def schema(model):
    """prompt of the first agent request vs declared tool count; cold-start fresh tokens; per arm."""
    res = {}
    for arm in ["a1", "pol", "pol_nocon"]:
        tasks = sorted(t for (m, a, t) in tp if m == model and a == arm)
        rows = first_main(arm, model, tasks)
        if not rows: continue
        n = len(rows)
        d = {"n": n, "mean_n_tools": sum(r[1] for r in rows) / n, "mean_prompt_first": sum(r[2] for r in rows) / n,
             "mean_cached_first": sum(r[3] for r in rows) / n, "mean_fresh_first": sum(r[2] - r[3] for r in rows) / n,
             "cached_share_first": sum(r[3] for r in rows) / sum(r[2] for r in rows)}
        ntset = {r[1] for r in rows}
        if len(ntset) > 3:
            X = [[1.0, r[1], len(tp[(model, arm, r[0])]["instruction"]) / 4.0] for r in rows]; y = [r[2] for r in rows]
            b0, b1, b2 = ols(X, y)
            d.update({"ols_intercept": b0, "tokens_per_declared_tool": b1, "tokens_per_instruction_char_quarter": b2,
                      "tool_array_tokens_est_mean": b1 * d["mean_n_tools"], "tool_count_range": [min(ntset), max(ntset)]})
            # same-task comparison against a1's first request: a1 declares a constant 17
        res[arm] = d
    return res


def first_request_cost(c):
    """bill of the first agent request and share; cold-start fresh tokens (prompt - cached) of the first agent request per task."""
    def per(arm):
        out = []
        for t in c.tasks:
            mv = [q for q in calls[(c.model, arm, t)] if q["n_tools"] > 0]
            q = mv[0]
            out.append((q["prompt"] - q["cached"], (q["prompt"] - q["cached"]) + R_REF * q["cached"] + W_REF * q["completion"]))
        return out
    A, B = per(c.A), per(c.B)
    return {"fresh_first_agent_request_A_per_task": sum(x[0] for x in A) / len(A), "fresh_first_agent_request_B_per_task": sum(x[0] for x in B) / len(B),
            "bill_first_agent_request_A_per_task": sum(x[1] for x in A) / len(A), "bill_first_agent_request_B_per_task": sum(x[1] for x in B) / len(B),
            "share_of_fresh_tokens_A": sum(x[0] for x in A) / sum(v[FI["fresh"]] for v in c.fA), "share_of_fresh_tokens_B": sum(x[0] for x in B) / sum(v[FI["fresh"]] for v in c.fB),
            "saving_of_fresh_main_vs_first": None}


def steady_state(c):
    """per-request prompt and cached share for request index 5..15 (agent requests only) and the growth of prompt per request."""
    out = {}
    for nm, arm in (("A", c.A), ("B", c.B)):
        P = collections.defaultdict(list)
        for t in c.tasks:
            for q in calls[(c.model, arm, t)]:
                if q["n_tools"] > 0:
                    P[min(q["i"], 40) // 5 * 5].append((q["prompt"], q["cached"]))
        out[nm] = {str(k): {"n": len(v), "mean_prompt": sum(x[0] for x in v) / len(v), "cached_share": sum(x[1] for x in v) / sum(x[0] for x in v)} for k, v in sorted(P.items())}
    return out


# ------------------------------------------------------------------ part 2: tails and robust estimators
def quant(sorted_vals, q):
    return sorted_vals[min(len(sorted_vals) - 1, max(0, int(q * len(sorted_vals))))]


def est_gm(a, b, idx): return math.exp(sum(math.log(a[j] / b[j]) for j in idx) / len(idx))
def est_med(a, b, idx): return statistics.median([a[j] / b[j] for j in idx])
def est_ros(a, b, idx): return sum(a[j] for j in idx) / sum(b[j] for j in idx)


def est_trim_abs(a, b, idx, q):
    """drop the q fraction of pairs with the largest |a - b|, then ratio of sums."""
    s = sorted(idx, key=lambda j: abs(a[j] - b[j])); keep = s[:len(s) - int(round(q * len(s)))]
    return sum(a[j] for j in keep) / sum(b[j] for j in keep)


def est_trim_max(a, b, idx, q):
    """drop the q fraction of pairs with the largest max(a, b) (the runaway-prone tasks), then ratio of sums."""
    s = sorted(idx, key=lambda j: max(a[j], b[j])); keep = s[:len(s) - int(round(q * len(s)))]
    return sum(a[j] for j in keep) / sum(b[j] for j in keep)


def est_wins(a, b, idx, q):
    pooled = sorted([a[j] for j in idx] + [b[j] for j in idx]); cap = quant(pooled, q)
    return sum(min(a[j], cap) for j in idx) / sum(min(b[j], cap) for j in idx)


def tail_share(a, b, idx, q, by):
    """share of the total saving sum(b - a) contributed by the top q fraction of pairs ranked by `by` ('saving' = b - a, 'bmax' = max(a,b))."""
    tot = sum(b[j] - a[j] for j in idx)
    key = (lambda j: -(b[j] - a[j])) if by == "saving" else (lambda j: -max(a[j], b[j]))
    s = sorted(idx, key=key); k = max(1, int(round(q * len(s))))
    return sum(b[j] - a[j] for j in s[:k]) / tot if tot else float("nan")


def robust(c):
    a, b = c.bills()
    res = {"ratio_of_sums": c.task_stat(lambda idx: est_ros(a, b, idx)), "geometric_mean_ratio": c.task_stat(lambda idx: est_gm(a, b, idx)),
           "median_paired_ratio": c.task_stat(lambda idx: est_med(a, b, idx))}
    for q in (0.01, 0.05, 0.10):
        res[f"trim_{int(q*100)}pct_largest_abs_diff"] = c.task_stat(lambda idx, q=q: est_trim_abs(a, b, idx, q))
        res[f"trim_{int(q*100)}pct_largest_bill"] = c.task_stat(lambda idx, q=q: est_trim_max(a, b, idx, q))
    for q in (0.95, 0.99):
        res[f"winsorise_{int(q*100)}th_pctile"] = c.task_stat(lambda idx, q=q: est_wins(a, b, idx, q))
    return res


def tails(c):
    a, b = c.bills()
    n = len(a)
    out = {"n": n, "mean_bill_A": sum(a) / n, "mean_bill_B": sum(b) / n, "median_bill_A": statistics.median(a), "median_bill_B": statistics.median(b),
           "p90_A": quant(sorted(a), .9), "p90_B": quant(sorted(b), .9), "p99_A": quant(sorted(a), .99), "p99_B": quant(sorted(b), .99), "max_A": max(a), "max_B": max(b)}
    out["share_of_total_bill_top_1_5_10pct_tasks_A"] = [sum(sorted(a, reverse=True)[:max(1, int(q * n))]) / sum(a) for q in (.01, .05, .10)]
    out["share_of_total_bill_top_1_5_10pct_tasks_B"] = [sum(sorted(b, reverse=True)[:max(1, int(q * n))]) / sum(b) for q in (.01, .05, .10)]
    sh = {}
    for by in ("saving", "bmax"):
        for q in (0.01, 0.05, 0.10):
            sh[f"top{int(q*100)}pct_by_{by}"] = c.task_stat(lambda idx, q=q, by=by: tail_share(a, b, idx, q, by))
    out["share_of_total_saving"] = sh
    d = sorted(b[j] - a[j] for j in range(n))
    out["paired_saving_quantiles"] = {str(q): quant(d, q) for q in (0.01, 0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99)}
    out["share_tasks_A_cheaper"] = sum(1 for j in range(n) if a[j] < b[j]) / n
    # leave-top-k-out: drop the k tasks with the largest |a-b| (k = 1, 3, 5, 10) and the k with the largest max bill
    out["drop_k_largest_abs_diff"] = {str(k): c.task_stat(lambda idx, k=k: est_ros([a[j] for j in range(n)], b, [j for j in sorted(idx, key=lambda j: abs(a[j] - b[j]))[:-k]])) for k in (1, 3, 5, 10)}
    out["drop_k_largest_saving_only"] = {str(k): c.task_stat(lambda idx, k=k: est_ros(a, b, sorted(idx, key=lambda j: b[j] - a[j])[:-k])) for k in (1, 3, 5, 10)}
    out["drop_k_largest_dearer_only"] = {str(k): c.task_stat(lambda idx, k=k: est_ros(a, b, sorted(idx, key=lambda j: b[j] - a[j])[k:])) for k in (1, 3, 5, 10)}
    # klass pairs
    kl = lambda t: t["klass"]
    groups = collections.defaultdict(list)
    for j in range(n): groups[(kl(c.tA[j]), kl(c.tB[j]))].append(j)
    kout = []
    for g, js in sorted(groups.items(), key=lambda kv: -len(kv[1])):
        tb = lambda idx: sum(b[j] for j in idx)
        jj = set(js)
        contrib = c.task_stat(lambda idx, jj=jj: sum(b[j] - a[j] for j in idx if j in jj) / tb(idx))
        kout.append({"klass_A": g[0], "klass_B": g[1], "n": len(js), "mean_bill_A": sum(a[j] for j in js) / len(js), "mean_bill_B": sum(b[j] for j in js) / len(js),
                     "ratio": sum(a[j] for j in js) / sum(b[j] for j in js), "points_of_B_total": sum(b[j] - a[j] for j in js) / sum(b), "points_ci": contrib,
                     "acc_A": sum(c.tA[j]["success"] for j in js) / len(js), "acc_B": sum(c.tB[j]["success"] for j in js) / len(js)})
    out["klass_pairs"] = kout
    # klass of A / of B marginal
    return out




# ------------------------------------------------------------------ part 3: strata and cost per solved task
def strata(c):
    a, b = c.bills()
    n = len(a)
    sa = [c.tA[j]["success"] for j in range(n)]; sb = [c.tB[j]["success"] for j in range(n)]
    groups = {"both succeed": [j for j in range(n) if sa[j] and sb[j]], "both fail": [j for j in range(n) if not sa[j] and not sb[j]],
              "only A succeeds": [j for j in range(n) if sa[j] and not sb[j]], "only B succeeds": [j for j in range(n) if sb[j] and not sa[j]]}
    out = {}
    tot_b = sum(b)
    for g, js in groups.items():
        if not js: out[g] = {"n": 0}; continue
        jj = set(js)
        r = c.task_stat(lambda idx, jj=jj: sum(a[j] for j in idx if j in jj) / sum(b[j] for j in idx if j in jj), subset=js)
        pts = c.task_stat(lambda idx, jj=jj: sum(b[j] - a[j] for j in idx if j in jj) / sum(b[j] for j in idx))
        out[g] = {"n": len(js), "share_of_tasks": len(js) / n, "mean_bill_A": sum(a[j] for j in js) / len(js), "mean_bill_B": sum(b[j] for j in js) / len(js), "ratio": r, "points_of_B_total": pts}
    # cost per solved task
    def cps(idx):
        sA = sum(sa[j] for j in idx); sB = sum(sb[j] for j in idx)
        return (sum(a[j] for j in idx) / sA) / (sum(b[j] for j in idx) / sB)
    out["cost_per_solved_ratio"] = c.task_stat(cps)
    out["cost_per_solved_A"] = sum(a) / max(1, sum(sa)); out["cost_per_solved_B"] = sum(b) / max(1, sum(sb))
    out["successes_A"] = sum(sa); out["successes_B"] = sum(sb)
    out["incremental_bill_per_extra_success"] = ((sum(a) - sum(b)) / (sum(sa) - sum(sb))) if sum(sa) != sum(sb) else None
    out["share_of_bill_on_failed_tasks_A"] = sum(a[j] for j in range(n) if not sa[j]) / sum(a)
    out["share_of_bill_on_failed_tasks_B"] = sum(b[j] for j in range(n) if not sb[j]) / sum(b)
    out["mean_bill_of_successes_A"] = sum(a[j] for j in range(n) if sa[j]) / max(1, sum(sa))
    out["mean_bill_of_successes_B"] = sum(b[j] for j in range(n) if sb[j]) / max(1, sum(sb))
    out["mean_bill_of_failures_A"] = sum(a[j] for j in range(n) if not sa[j]) / max(1, n - sum(sa))
    out["mean_bill_of_failures_B"] = sum(b[j] for j in range(n) if not sb[j]) / max(1, n - sum(sb))
    # same, per solved at a cheap-cache price r=0.02 and expensive r=0.5
    for r in (0.02, 0.5):
        a2, b2 = c.bills(r=r)
        out[f"cost_per_solved_ratio_r{r}"] = c.task_stat(lambda idx, a2=a2, b2=b2: (sum(a2[j] for j in idx) / sum(sa[j] for j in idx)) / (sum(b2[j] for j in idx) / sum(sb[j] for j in idx)))
    return out


# ------------------------------------------------------------------ part 5: secondary resources
def resources(c):
    out = {}
    for nm, i in (("seconds", "seconds"), ("latency_sum", "lat"), ("requests", "n"), ("steps", "steps"), ("fresh_tokens", "fresh"), ("cached_tokens", "cached"), ("output_tokens", "comp"), ("prompt_tokens", "prompt")):
        out[nm + "_ratio"] = c.stat(lambda a, b, i=FI[i]: a[i] / b[i])
    out["latency_per_request_ratio"] = c.stat(lambda a, b: (a[FI["lat"]] / a[FI["n"]]) / (b[FI["lat"]] / b[FI["n"]]))
    out["seconds_per_request_ratio"] = c.stat(lambda a, b: (a[FI["seconds"]] / a[FI["n"]]) / (b[FI["seconds"]] / b[FI["n"]]))
    out["output_tokens_per_request_ratio"] = c.stat(lambda a, b: (a[FI["comp"]] / a[FI["n"]]) / (b[FI["comp"]] / b[FI["n"]]))
    pa, pb = c.point(); n = len(c.tasks)
    out["per_task"] = {"seconds_A": pa[FI["seconds"]] / n, "seconds_B": pb[FI["seconds"]] / n, "latency_A": pa[FI["lat"]] / n, "latency_B": pb[FI["lat"]] / n,
                       "requests_A": pa[FI["n"]] / n, "requests_B": pb[FI["n"]] / n, "latency_share_of_seconds_A": pa[FI["lat"]] / pa[FI["seconds"]], "latency_share_of_seconds_B": pb[FI["lat"]] / pb[FI["seconds"]],
                       "seconds_per_request_A": pa[FI["seconds"]] / pa[FI["n"]], "seconds_per_request_B": pb[FI["seconds"]] / pb[FI["n"]],
                       "output_tokens_per_latency_s_A": pa[FI["comp"]] / pa[FI["lat"]], "output_tokens_per_latency_s_B": pb[FI["comp"]] / pb[FI["lat"]]}
    # median task-level request ratio and the share of tasks where A makes fewer requests
    rq = [c.fA[j][FI["n"]] / c.fB[j][FI["n"]] for j in range(n)]
    out["median_paired_request_ratio"] = c.task_stat(lambda idx: statistics.median([rq[j] for j in idx]))
    return out


ALL = {}
for k, c in C.items():
    print("==", name(k), flush=True)
    r = {}
    r["additive"], (r["mult"], r["desc"]) = additive(c), mult(c)
    r["profile"] = profile(c)
    r["first_request"] = first_request_cost(c)
    r["steady_state"] = steady_state(c)
    r["robust"] = robust(c)
    r["tails"] = tails(c)
    r["strata"] = strata(c)
    r["resources"] = resources(c)
    ALL[name(k)] = r
dump("anatomy-all.json", ALL)
SCH = {m: schema(m) for m in ("deepseek", "gptoss", "glm")}
dump("anatomy-schema.json", SCH)
print("done")
