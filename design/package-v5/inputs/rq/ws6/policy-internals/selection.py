"""WS6 policy-internals, part 4: selection by strengths (per model and per task), oracle versus deployable.
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/selection.py   (writes selection.json)

S1 model level: bill and accuracy of every arm against A1, and the arm an accuracy margin would select (oracle: uses the held-out outcomes).
S2 task level oracle: per task, the arm with success first, then lowest bill (upper bound; includes winner's-curse selection on run noise).
S3 scenario-informed: choose the arm per task from the OTHER variants of the same scenario (leave-variant-out): does task-specific signal survive?
S4 deployable: leave-scenario-out stump and ridge rules on features known before running (instruction text, predictor output); predictor cost charged
   to A1 when the rule routes a task to A1 after the predictor already ran (conservative; the predictor could be skipped by features of the instruction alone).
All intervals: scenario-clustered percentile bootstrap (B = 2000) over the out-of-fold outcomes."""
import collections, json, math, os, random, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, gold

rows, tp = lib.load_tp()
sc = lambda t: t.split("_")[0]
MODELS = {"deepseek": ["a1", "pol_nocon", "pol"], "gptoss": ["a1", "pol"], "glm": ["a1", "pol"]}
UNSEEN = {"amazon", "gmail", "splitwise", "todoist"}
OUT = {}


def rnd(t, d=3):
    return [round(x, d) for x in t]


def B(m, a, t):
    return tp[(m, a, t)]["bill"]


def S(m, a, t):
    return int(tp[(m, a, t)]["success"])


tasks_of = {m: sorted(t for (mm, a, t) in tp if mm == m and a == "a1" and all((m, x, t) in tp for x in arms)) for m, arms in MODELS.items()}
OUT["n_tasks"] = {m: len(v) for m, v in tasks_of.items()}

# ------------------------------------------------------------------ S1
S1 = {}
for m, arms in MODELS.items():
    ts = tasks_of[m]
    d = {}
    for a in arms:
        if a == "a1":
            d[a] = {"acc": round(sum(S(m, "a1", t) for t in ts) / len(ts), 3), "bill_per_task": round(sum(B(m, "a1", t) for t in ts) / len(ts))}
            continue
        d[a] = {"acc": round(sum(S(m, a, t) for t in ts) / len(ts), 3), "bill_per_task": round(sum(B(m, a, t) for t in ts) / len(ts)),
                "bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(B(m, a, t) for t in s) / sum(B(m, "a1", t) for t in s))),
                "acc_diff": rnd(lib.boot_stat(ts, sc, lambda s: sum(S(m, a, t) - S(m, "a1", t) for t in s) / len(s)))}
    # selection at margins: cheapest arm whose point accuracy loss vs a1 is within the margin (oracle: held-out data); and interval-safe version
    sel = {}
    for mg in (0.05, 0.075, 0.10):
        best, best_safe = "a1", "a1"
        for a in arms:
            if a == "a1":
                continue
            if d[a]["acc_diff"][0] > -mg and d[a]["bill_over_a1"][0] < d[best]["bill_over_a1"][0] if best != "a1" else (d[a]["acc_diff"][0] > -mg and d[a]["bill_over_a1"][0] < 1):
                best = a
            if (d[a]["acc_diff"][1] > -mg) and ((d[best_safe]["bill_over_a1"][0] if best_safe != "a1" else 1.0) > d[a]["bill_over_a1"][0]) and d[a]["bill_over_a1"][2] < 1:
                best_safe = a
        sel[str(mg)] = {"point_rule": best, "interval_rule(acc lower bound > -m and bill upper bound < 1)": best_safe}
    d["selected_by_margin"] = sel
    S1[m] = d
OUT["S1_model_level"] = S1

# ------------------------------------------------------------------ S2 / S3 per task selection
def choose_oracle(m, t, arms):
    return sorted(arms, key=lambda a: (-S(m, a, t), B(m, a, t)))[0]


S2 = {}
for m, arms in MODELS.items():
    ts = tasks_of[m]
    ch = {t: choose_oracle(m, t, arms) for t in ts}
    cost = {t: B(m, ch[t], t) for t in ts}; suc = {t: S(m, ch[t], t) for t in ts}
    a1b = {t: B(m, "a1", t) for t in ts}
    chcost = {t: min(B(m, a, t) for a in arms) for t in ts}
    # best fixed arm by bill among arms
    fixed = {a: lib.boot_stat(ts, sc, lambda s, a=a: sum(B(m, a, t) for t in s) / sum(a1b[t] for t in s)) for a in arms}
    S2[m] = {"oracle_success_then_cost": {"bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(cost[t] for t in s) / sum(a1b[t] for t in s))),
                                          "acc": round(sum(suc.values()) / len(ts), 3), "acc_a1": round(sum(S(m, "a1", t) for t in ts) / len(ts), 3),
                                          "share_by_arm": dict(collections.Counter(ch.values()))},
             "oracle_cost_only": {"bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(chcost[t] for t in s) / sum(a1b[t] for t in s)))},
             "fixed_arms_bill_over_a1": {a: rnd(v) for a, v in fixed.items()}}

# S3 leave-variant-out: for task t of scenario s, choose the arm that did best (success sum, then bill sum) on the other variants of s
for m, arms in MODELS.items():
    ts = tasks_of[m]
    byscen = collections.defaultdict(list)
    for t in ts:
        byscen[sc(t)].append(t)
    ch = {}
    for t in ts:
        others = [u for u in byscen[sc(t)] if u != t]
        if not others:
            ch[t] = "a1"; continue
        ch[t] = sorted(arms, key=lambda a: (-sum(S(m, a, u) for u in others), sum(B(m, a, u) for u in others)))[0]
    a1b = {t: B(m, "a1", t) for t in ts}
    S2[m]["S3_leave_variant_out"] = {"bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(B(m, ch[t], t) for t in s) / sum(a1b[t] for t in s))),
                                     "acc": round(sum(S(m, ch[t], t) for t in ts) / len(ts), 3), "acc_diff_vs_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(S(m, ch[t], t) - S(m, "a1", t) for t in s) / len(s))),
                                     "share_by_arm": dict(collections.Counter(ch.values()))}
    # agreement of per-task winner across the 3 variants of a scenario (is the per-task preference a scenario property?)
OUT["S2_S3_task_level"] = S2

# ------------------------------------------------------------------ S4 deployable rules, leave-scenario-out
def features(m, t):
    r = tp[(m, "pol", t)]
    seeds = r["seeds"] or []
    apps = {gold.app_of(n) for n in seeds}
    ins = r["instruction"]
    low = ins.lower()
    f = {"n_seeds": len(seeds), "n_pred_apps": len(apps), "unseen_pred": 1 if apps & UNSEEN else 0, "instr_chars": len(ins), "instr_words": len(ins.split()),
         "pred_amazon": 1 if "amazon" in apps else 0, "pred_gmail": 1 if "gmail" in apps else 0, "multi_app": 1 if len(apps) >= 2 else 0,
         "has_digits": sum(c.isdigit() for c in ins), "mentions_n_apps": sum(1 for a in ("amazon", "gmail", "spotify", "venmo", "splitwise", "todoist", "simple note", "file system", "phone") if a in low)}
    return f


FEATS = ["n_seeds", "n_pred_apps", "unseen_pred", "instr_chars", "instr_words", "pred_amazon", "pred_gmail", "multi_app", "has_digits", "mentions_n_apps"]


def stump_fit(ts, m, lam):
    """choose (feature, threshold, side): route to pol when feature >=/< threshold, else a1; objective = total bill + lam * failures (lam = mean a1 bill)."""
    best = None
    X = {t: features(m, t) for t in ts}
    for f in FEATS:
        vals = sorted({X[t][f] for t in ts})
        for th in vals:
            for side in (">=", "<"):
                tot = 0.0
                for t in ts:
                    use = (X[t][f] >= th) if side == ">=" else (X[t][f] < th)
                    a = "pol" if use else "a1"
                    tot += B(m, a, t) + (B(m, "pol", t) * 0 if a == "pol" else tp[(m, "pol", t)]["pred_bill"]) + lam * (1 - S(m, a, t))
                if best is None or tot < best[0]:
                    best = (tot, f, th, side)
    # baselines: all pol / all a1
    tp_all = sum(B(m, "pol", t) + lam * (1 - S(m, "pol", t)) for t in ts)
    ta_all = sum(B(m, "a1", t) + lam * (1 - S(m, "a1", t)) for t in ts)
    return best, tp_all, ta_all


S4 = {}
for m in MODELS:
    ts = tasks_of[m]
    X = {t: features(m, t) for t in ts}
    lam_full = st.mean(B(m, "a1", t) for t in ts)
    scs = sorted({sc(t) for t in ts})
    choice = {}
    picks = collections.Counter()
    for so in scs:
        trn = [t for t in ts if sc(t) != so]; tst = [t for t in ts if sc(t) == so]
        best, tp_all, ta_all = stump_fit(trn, m, lam_full)
        if best[0] >= min(tp_all, ta_all) - 1e-9:
            rule = "all_pol" if tp_all <= ta_all else "all_a1"
        else:
            rule = (best[1], best[2], best[3])
        picks[str(rule)] += 1
        for t in tst:
            if rule == "all_pol":
                choice[t] = "pol"
            elif rule == "all_a1":
                choice[t] = "a1"
            else:
                f, th, side = rule
                choice[t] = "pol" if ((X[t][f] >= th) if side == ">=" else (X[t][f] < th)) else "a1"
    cost = {t: B(m, choice[t], t) + (tp[(m, "pol", t)]["pred_bill"] if choice[t] == "a1" else 0.0) for t in ts}
    a1b = {t: B(m, "a1", t) for t in ts}; polb = {t: B(m, "pol", t) for t in ts}
    d = {"stump_loso": {"bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(cost[t] for t in s) / sum(a1b[t] for t in s))),
                        "bill_over_pol": rnd(lib.boot_stat(ts, sc, lambda s: sum(cost[t] for t in s) / sum(polb[t] for t in s))),
                        "acc": round(sum(S(m, choice[t], t) for t in ts) / len(ts), 3),
                        "acc_diff_vs_pol": rnd(lib.boot_stat(ts, sc, lambda s: sum(S(m, choice[t], t) - S(m, "pol", t) for t in s) / len(s))),
                        "share_pol": round(sum(1 for t in ts if choice[t] == "pol") / len(ts), 3), "rules_picked_across_folds": picks.most_common(5)},
         "fixed_pol_bill_over_a1": rnd(lib.boot_stat(ts, sc, lambda s: sum(polb[t] for t in s) / sum(a1b[t] for t in s))),
         "acc_pol": round(sum(S(m, "pol", t) for t in ts) / len(ts), 3), "acc_a1": round(sum(S(m, "a1", t) for t in ts) / len(ts), 3)}
    # univariate association of each feature with log(pol/a1) (descriptive; 10 features: multiplicity)
    assoc = {}
    for f in FEATS:
        xs = [X[t][f] for t in ts]; ys = [math.log(polb[t] / a1b[t]) for t in ts]
        if len(set(xs)) < 2:
            continue
        def corr(s, f=f):
            x = [X[t][f] for t in s]; y = [math.log(polb[t] / a1b[t]) for t in s]
            mx, my = st.mean(x), st.mean(y); sx = math.sqrt(sum((a - mx) ** 2 for a in x)); sy = math.sqrt(sum((b - my) ** 2 for b in y))
            return sum((a - mx) * (b - my) for a, b in zip(x, y)) / (sx * sy) if sx and sy else float("nan")
        assoc[f] = rnd(lib.boot_stat(ts, sc, corr, B=500))
    d["corr_feature_logbillratio"] = assoc
    # ceiling: how much of the per-task log ratio variance sits at scenario level (ICC from one-way ANOVA over scenarios, 3 variants each)
    by = collections.defaultdict(list)
    for t in ts:
        by[sc(t)].append(math.log(polb[t] / a1b[t]))
    k = len(by); n = st.mean(len(v) for v in by.values())
    allv = [x for v in by.values() for x in v]; gm = st.mean(allv)
    ssb = sum(len(v) * (st.mean(v) - gm) ** 2 for v in by.values()); ssw = sum(sum((x - st.mean(v)) ** 2 for x in v) for v in by.values())
    msb = ssb / (k - 1); msw = ssw / (len(allv) - k)
    d["icc_logbillratio_scenario"] = round((msb - msw) / (msb + (n - 1) * msw), 3)
    sy = {}
    by2 = collections.defaultdict(list)
    for t in ts:
        by2[sc(t)].append(S(m, "pol", t) - S(m, "a1", t))
    allv = [x for v in by2.values() for x in v]; gm = st.mean(allv)
    ssb = sum(len(v) * (st.mean(v) - gm) ** 2 for v in by2.values()); ssw = sum(sum((x - st.mean(v)) ** 2 for x in v) for v in by2.values())
    msb = ssb / (k - 1); msw = ssw / (len(allv) - k)
    d["icc_success_diff_scenario"] = round((msb - msw) / (msb + (n - 1) * msw), 3)
    S4[m] = d
OUT["S4_deployable"] = S4
json.dump(OUT, open(os.path.join(lib.OUT, "selection.json"), "w"), indent=1)
print(json.dumps(OUT, indent=1))
