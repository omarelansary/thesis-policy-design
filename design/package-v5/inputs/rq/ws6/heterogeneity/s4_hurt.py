"""Tasks the policy hurts: much dearer (paired bill ratio > 1.5) or losing success. Characterisation, noise benchmark, persistence, predictability (AUC, grouped CV). Exploratory.
Writes hurt.json"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

rnd = random.Random(SEED)
CONTR = ["deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:nocon/a1", "deepseek:pol/nocon"]
out = {}


def mean(v): return sum(v) / len(v) if v else float("nan")


def auc(score, lab):
    pos = [s for s, l in zip(score, lab) if l]; neg = [s for s, l in zip(score, lab) if not l]
    if not pos or not neg: return float("nan")
    r = ranks(score); sp = sum(r[i] for i, l in enumerate(lab) if l)
    return (sp - len(pos) * (len(pos) + 1) / 2) / (len(pos) * len(neg))


def logit_fit(X, y, ridge=1.0, it=30):
    k = len(X[0]); b = [0.0] * k
    for _ in range(it):
        eta = [sum(x[j] * b[j] for j in range(k)) for x in X]; p = [1 / (1 + math.exp(-max(-30, min(30, e)))) for e in eta]
        W = [max(pi * (1 - pi), 1e-6) for pi in p]
        H = [[sum(W[i] * X[i][a] * X[i][c] for i in range(len(X))) + (ridge if a == c and a > 0 else 0.0) for c in range(k)] for a in range(k)]
        g = [sum((y[i] - p[i]) * X[i][a] for i in range(len(X))) - (ridge * b[a] if a > 0 else 0.0) for a in range(k)]
        d = solve(H, g); b = [b[j] + d[j] for j in range(k)]
        if max(abs(x) for x in d) < 1e-6: break
    return b


def zs(v):
    m = mean(v); s = math.sqrt(sum((x - m) ** 2 for x in v) / (len(v) - 1)); return [(x - m) / s if s > 0 else 0.0 for x in v]


def cv_auc(rowsX, y, scen, folds=5, reps=5):
    """grouped (by scenario) CV AUC of ridge logistic; returns mean AUC over reps"""
    sc = sorted(set(scen)); res = []
    for r in range(reps):
        perm = sc[:]; rnd.shuffle(perm); fold = {s: i % folds for i, s in enumerate(perm)}
        pred = [0.0] * len(y)
        for f in range(folds):
            tr = [i for i in range(len(y)) if fold[scen[i]] != f]; te = [i for i in range(len(y)) if fold[scen[i]] == f]
            if sum(y[i] for i in tr) < 3: return None
            b = logit_fit([rowsX[i] for i in tr], [y[i] for i in tr])
            for i in te: pred[i] = sum(rowsX[i][j] * b[j] for j in range(len(b)))
        res.append(auc(pred, y))
    return mean(res)


def other_a1(model, t):
    vals = [math.log(D[(o, "a1", t)]["bill"]) for o in MODELS if o != model and (o, "a1", t) in D and D[(o, "a1", t)]["bill"]]
    return mean(vals)


for cn in CONTR:
    P = pr(cn); model = PAIRS[cn][0]; n = len(P); r = {"n": n}
    flags = {"dearer>1.5": [a["bill"] / b["bill"] > 1.5 for t, a, b in P], "cheaper<1/1.5": [a["bill"] / b["bill"] < 1 / 1.5 for t, a, b in P],
             "A_loses_success": [bool(b["success"]) and not a["success"] for t, a, b in P], "A_gains_success": [bool(a["success"]) and not b["success"] for t, a, b in P]}
    for k, f in flags.items(): r["count:" + k] = sum(f)
    tot_extra = sum(max(a["bill"] - b["bill"], 0) for t, a, b in P); tot_saved = sum(max(b["bill"] - a["bill"], 0) for t, a, b in P); netsav = sum(b["bill"] - a["bill"] for t, a, b in P)
    hurt = [(a["bill"] - b["bill"]) for (t, a, b), f in zip(P, flags["dearer>1.5"]) if f]
    r["extra_bill_in_dearer>1.5_share_of_total_B_bill"] = sum(hurt) / sum(b["bill"] for t, a, b in P)
    r["gross_extra_share_of_B"] = tot_extra / sum(b["bill"] for t, a, b in P); r["gross_saved_share_of_B"] = tot_saved / sum(b["bill"] for t, a, b in P); r["net_saved_share_of_B"] = netsav / sum(b["bill"] for t, a, b in P)
    # characterise dearer>1.5 vs rest
    def prof(sel):
        S = [(t, a, b) for (t, a, b), f in zip(P, sel) if f]; N = [(t, a, b) for (t, a, b), f in zip(P, sel) if not f]
        d = {}
        for nm, fn in (("difficulty", lambda t, a, b: TASKCOV[t]["gt_difficulty"]), ("num_apps", lambda t, a, b: TASKCOV[t]["gt_num_apps"]), ("api_calls", lambda t, a, b: TASKCOV[t]["gt_num_api_calls"]),
                       ("a1_bill_k", lambda t, a, b: b["bill"] / 1000), ("A_bill_k", lambda t, a, b: a["bill"] / 1000), ("A_steps", lambda t, a, b: a["steps"] or 0), ("B_steps", lambda t, a, b: b["steps"] or 0),
                       ("A_capped", lambda t, a, b: a["klass"] == "capped"), ("B_capped", lambda t, a, b: b["klass"] == "capped"), ("A_policy_stop", lambda t, a, b: a["klass"] == "policy_stop"),
                       ("A_place_order", lambda t, a, b: bool(a["place_order"])), ("A_searches", lambda t, a, b: a["searches"] or 0), ("A_no_matches", lambda t, a, b: a["no_matches"] or 0),
                       ("A_pred_bill_k", lambda t, a, b: (a["pred_bill"] or 0) / 1000), ("A_success", lambda t, a, b: bool(a["success"])), ("B_success", lambda t, a, b: bool(b["success"])),
                       ("A_n_err", lambda t, a, b: a["n_err"] or 0), ("A_after_switch", lambda t, a, b: after_switch(a))):
            d[nm] = [mean([float(fn(*x)) for x in S]), mean([float(fn(*x)) for x in N])]
        return d, len(S)
    r["profile_dearer"], _ = prof(flags["dearer>1.5"])
    if sum(flags["A_loses_success"]) > 0: r["profile_loses"], _ = prof(flags["A_loses_success"])
    if sum(flags["A_gains_success"]) > 0: r["profile_gains"], _ = prof(flags["A_gains_success"])
    # discordance
    r["discordant"] = {"only_B_succeeds": sum(flags["A_loses_success"]), "only_A_succeeds": sum(flags["A_gains_success"]), "both": sum(1 for t, a, b in P if a["success"] and b["success"]), "neither": sum(1 for t, a, b in P if not a["success"] and not b["success"])}
    # predictability of hurt flag
    scen = [a["scen"] for t, a, b in P]; C = [TASKCOV[t] for t, a, b in P]
    dep = [zs([c["gt_difficulty"] for c in C]), zs([c["gt_num_apps"] for c in C]), zs([math.log(c["gt_num_api_calls"]) for c in C]), zs([math.log(c["gt_num_solution_code_lines"]) for c in C]), zs([len(c["instruction"].split()) for c in C])]
    orc = [zs([math.log(b["bill"]) for t, a, b in P]), zs([1.0 if b["klass"] == "capped" else 0.0 for t, a, b in P]), zs([other_a1(model, t) for t, a, b in P])]
    pa = {}
    for flag in ("dearer>1.5", "A_loses_success"):
        y = [1.0 if v else 0.0 for v in flags[flag]]
        if sum(y) < 8: pa[flag] = None; continue
        Xd = [[1.0] + [c[i] for c in dep] for i in range(n)]; Xo = [[1.0] + [c[i] for c in dep + orc] for i in range(n)]
        Xo2 = [[1.0] + [c[i] for c in dep + orc[2:]] for i in range(n)]
        pa[flag] = {"cv_auc_task_covariates(gt+instr_len)": cv_auc(Xd, y, scen), "cv_auc_plus_own_a1_bill_capped_otherA1": cv_auc(Xo, y, scen), "cv_auc_plus_other_models_a1_bill_only": cv_auc(Xo2, y, scen),
                    "auc_log_own_a1_bill": auc([math.log(b["bill"]) for t, a, b in P], [bool(v) for v in flags[flag]])}
    r["predictability"] = pa
    out[cn] = r
    print(cn, n, {k: r[k] for k in r if k.startswith("count")}, "net saved share %.3f gross extra %.3f gross saved %.3f" % (r["net_saved_share_of_B"], r["gross_extra_share_of_B"], r["gross_saved_share_of_B"]))
    print("   discordant", r["discordant"]); print("   predictability", json.dumps(pa))

# ---- persistence (replication) of the hurt flags: DeepSeek pol/a1 vs nocon/a1; and across models
def flagmap(cn, kind):
    P = pr(cn)
    if kind == "dearer": return {t: a["bill"] / b["bill"] > 1.5 for t, a, b in P}
    if kind == "loses": return {t: bool(b["success"]) and not a["success"] for t, a, b in P}
    if kind == "cheaper": return {t: a["bill"] / b["bill"] < 1 / 1.5 for t, a, b in P}


def overlap(m1, m2, kind):
    ts = sorted(set(m1) & set(m2)); a = sum(1 for t in ts if m1[t] and m2[t]); n1 = sum(1 for t in ts if m1[t]); n2 = sum(1 for t in ts if m2[t]); n = len(ts)
    exp = n1 * n2 / n
    # scenario-permutation p: shuffle scenario blocks of m2
    scens = sorted({t.split("_")[0] for t in ts}); byv = {t: m2[t] for t in ts}
    cnt = 0
    for _ in range(2000):
        sh = scens[:]; rnd.shuffle(sh); mp = dict(zip(scens, sh))
        c = sum(1 for t in ts if m1[t] and byv.get("%s_%s" % (mp[t.split("_")[0]], t.split("_")[1]), False))
        if c >= a: cnt += 1
    return {"n": n, "n1": n1, "n2": n2, "both": a, "expected_if_independent": exp, "perm_p": (cnt + 1) / 2001}


pers = {}
for kind in ("dearer", "loses", "cheaper"):
    pers["deepseek pol/a1 vs nocon/a1 :" + kind] = overlap(flagmap("deepseek:pol/a1", kind), flagmap("deepseek:nocon/a1", kind), kind)
    for m1, m2 in (("deepseek", "gptoss"), ("deepseek", "glm"), ("gptoss", "glm")):
        pers[f"{m1} vs {m2} pol/a1 :{kind}"] = overlap(flagmap(m1 + ":pol/a1", kind), flagmap(m2 + ":pol/a1", kind), kind)
out["persistence"] = pers
for k, v in pers.items(): print(k, v)

# ---- top hurt tasks (largest absolute extra bill) per model, with instruction text
top = {}
for cn in ("deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1"):
    P = sorted(pr(cn), key=lambda x: x[1]["bill"] - x[2]["bill"], reverse=True)[:8]
    top[cn] = [{"task": t, "A_bill": a["bill"], "B_bill": b["bill"], "ratio": a["bill"] / b["bill"], "A_klass": a["klass"], "B_klass": b["klass"], "A_success": a["success"], "B_success": b["success"], "A_steps": a["steps"], "B_steps": b["steps"],
                "A_place_order": a["place_order"], "A_searches": a["searches"], "A_nomatch": a["no_matches"], "difficulty": TASKCOV[t]["gt_difficulty"], "instr": TASKCOV[t]["instruction"][:140]} for t, a, b in P]
out["top_extra_bill"] = top
json.dump(out, open(os.path.join(HERE, "hurt.json"), "w"), indent=1)
