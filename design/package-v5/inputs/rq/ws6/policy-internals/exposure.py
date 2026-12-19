"""WS6 policy-internals, part 1: exposure (declared set, seed quality, misses, predictor, unseen apps).
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/exposure.py   (writes exposure.json)"""
import collections, json, statistics as st, sys, os
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, gold

rows, tp, tr, cat, U, A, G, tasks = gold.build()
EXP_ARMS = [("deepseek", "pol"), ("deepseek", "pol_nocon"), ("gptoss", "pol"), ("glm", "pol")]
sc = lambda k: k[2].split("_")[0]
OUT = {}


def keys_of(model, arm):
    return sorted(k for k in tp if k[0] == model and k[1] == arm)


def seeds(k):
    return set(tp[k]["seeds"] or [])


# ------------------------------------------------------------------ E1 declared-set size
E1 = {}
for m, a in EXP_ARMS + [("deepseek", "a1"), ("deepseek", "pol_noexp")]:
    ks = keys_of(m, a)
    n = [len(seeds(k)) for k in ks]
    E1["%s/%s" % (m, a)] = {"n": len(ks), "seeds_mean": round(st.mean(n), 2), "seeds_median": st.median(n), "seeds_min": min(n), "seeds_max": max(n),
                            "declared_total_mean": round(st.mean(tp[k]["declared"] for k in ks), 2)}
# tokens per declared definition: first agent request prompt, pol minus A1 twin, regressed on number of seeds
slope = {}
for m, a in EXP_ARMS:
    xs, ys, kk = [], [], []
    for k in keys_of(m, a):
        k1 = (m, "a1", k[2])
        if k1 in tr and tr[k]["reqs"] and tr[k1]["reqs"]:
            xs.append(len(seeds(k))); ys.append(tr[k]["reqs"][0]["prompt"] - tr[k1]["reqs"][0]["prompt"]); kk.append(k)
    def sl(ks, xs=xs, ys=ys, kk=kk):
        idx = [kk.index(k) for k in ks] if False else None
        return float("nan")
    # plain least squares slope and intercept, scenario bootstrap on indices
    import random
    sc_idx = collections.defaultdict(list)
    for i, k in enumerate(kk):
        sc_idx[sc(k)].append(i)
    cl = sorted(sc_idx)
    def ols(idx):
        mx = st.mean(xs[i] for i in idx); my = st.mean(ys[i] for i in idx)
        sxx = sum((xs[i] - mx) ** 2 for i in idx)
        return sum((xs[i] - mx) * (ys[i] - my) for i in idx) / sxx if sxx else float("nan")
    est = ols(range(len(kk)))
    rnd = random.Random(lib.SEED); bs = []
    for _ in range(lib.BOOT):
        idx = [i for c in (rnd.choice(cl) for _ in cl) for i in sc_idx[c]]
        bs.append(ols(idx))
    bs.sort()
    slope["%s/%s" % (m, a)] = {"n": len(kk), "tokens_per_declared_def": round(est, 1), "ci95": [round(bs[int(.025 * len(bs))], 1), round(bs[int(.975 * len(bs)) - 1], 1)],
                               "mean_first_request_prompt_delta": round(st.mean(ys), 0)}
E1["first_request_prompt_slope"] = slope

# ------------------------------------------------------------------ E2 seed quality against proxy gold
def micro(keys, gname, what):
    """micro recall (hit/gold) or precision (hit/seeds) over keys that have gold"""
    ks = [k for k in keys if G[gname][k[2]]]
    def stat(sub):
        h = sum(len(seeds(k) & G[gname][k[2]]) for k in sub)
        d = sum(len(G[gname][k[2]]) if what == "recall" else len(seeds(k)) for k in sub)
        return h / d if d else float("nan")
    return len(ks), lib.boot_stat(ks, sc, stat)


def share_full(keys, gname):
    ks = [k for k in keys if G[gname][k[2]]]
    return len(ks), lib.boot_stat(ks, sc, lambda sub: sum(1 for k in sub if G[gname][k[2]] <= seeds(k)) / len(sub))


E2 = {}
for m, a in EXP_ARMS:
    ks = keys_of(m, a)
    d = {}
    for g in ("any", "a1", "maj"):
        n, r = micro(ks, g, "recall"); _, p = micro(ks, g, "precision"); _, f = share_full(ks, g)
        d[g] = {"n_tasks_with_gold": n, "recall_micro": [round(x, 3) for x in r], "precision_micro": [round(x, 3) for x in p], "share_tasks_full_recall": [round(x, 3) for x in f]}
    # own-run coverage: share of the tools the run itself used that were seeds (use coverage) and share of seeds the run used (precision)
    own = [k for k in ks if U[k]]
    d["own_use_coverage"] = [round(x, 3) for x in lib.boot_stat(own, sc, lambda sub: sum(len(U[k] & seeds(k)) for k in sub) / sum(len(U[k]) for k in sub))]
    d["own_seed_use_rate"] = [round(x, 3) for x in lib.boot_stat(own, sc, lambda sub: sum(len(U[k] & seeds(k)) for k in sub) / sum(len(seeds(k)) for k in sub))]
    succ_own = [k for k in own if tp[k]["success"]]
    d["own_use_coverage_success_runs"] = [round(x, 3) for x in lib.boot_stat(succ_own, sc, lambda sub: sum(len(U[k] & seeds(k)) for k in sub) / sum(len(U[k]) for k in sub))]
    d["n_runs_own"] = len(own)
    E2["%s/%s" % (m, a)] = d

# systematic misses: tools in maj gold (or used in own successful runs) that are seeds least often when needed
miss_tools = collections.Counter(); need_tools = collections.Counter()
for m, a in EXP_ARMS:
    for k in keys_of(m, a):
        g = G["maj"][k[2]]
        if not g:
            continue
        for n in g:
            need_tools[(m, n)] += 1
            if n not in seeds(k):
                miss_tools[(m, n)] += 1
E2["systematic_misses"] = {}
for m in ("deepseek", "gptoss", "glm"):
    top = sorted(((miss_tools[(mm, n)], need_tools[(mm, n)], n) for (mm, n) in need_tools if mm == m and need_tools[(mm, n)] >= 8), key=lambda x: -x[0])[:8]
    E2["systematic_misses"][m] = [{"tool": n, "missed": a, "needed": b} for a, b, n in top]

# ------------------------------------------------------------------ E3 consequence of misses
def classes(k):
    s = seeds(k); g = G["maj"][k[2]]
    run_miss = len(U[k] - s)
    return run_miss


E3 = {}
for m, a in EXP_ARMS:
    out = {}
    ks = [k for k in keys_of(m, a) if (m, "a1", k[2]) in tp]
    # (a) by gold-recall class: full recall of the majority gold vs at least one missed (task x seed property; gold comes from other runs too)
    for gname in ("maj", "any"):
        for cls, f in (("full", lambda k, g=gname: G[g][k[2]] and G[g][k[2]] <= seeds(k)), ("miss", lambda k, g=gname: G[g][k[2]] and not G[g][k[2]] <= seeds(k))):
            sub = [k for k in ks if f(k)]
            if len(sub) < 5:
                continue
            P = {k: tp[k]["bill"] for k in sub}; B1 = {k: tp[(m, "a1", k[2])]["bill"] for k in sub}
            ratio = lib.boot_ratio(P, B1, sub, sc)
            acc = lib.boot_stat(sub, sc, lambda s2: sum(int(tp[k]["success"]) - int(tp[(m, "a1", k[2])]["success"]) for k in s2) / len(s2))
            srch = lib.boot_stat(sub, sc, lambda s2: sum(tp[k]["searches"] for k in s2) / len(s2))
            srch1 = lib.boot_stat(sub, sc, lambda s2: sum(tp[(m, "a1", k[2])]["searches"] for k in s2) / len(s2))
            steps = lib.boot_stat(sub, sc, lambda s2: sum(tp[k]["steps"] for k in s2) / len(s2))
            steps1 = lib.boot_stat(sub, sc, lambda s2: sum(tp[(m, "a1", k[2])]["steps"] for k in s2) / len(s2))
            out["gold_%s_%s" % (gname, cls)] = {"n": len(sub), "bill_pol_over_a1": [round(x, 3) for x in ratio], "acc_diff_pol_minus_a1": [round(x, 3) for x in acc],
                                                 "acc_pol": round(sum(tp[k]["success"] for k in sub) / len(sub), 3), "acc_a1": round(sum(tp[(m, "a1", k[2])]["success"] for k in sub) / len(sub), 3),
                                                 "searches_pol": [round(x, 2) for x in srch], "searches_a1": [round(x, 2) for x in srch1],
                                                 "steps_pol": [round(x, 1) for x in steps], "steps_a1": [round(x, 1) for x in steps1]}
    # (b) by own-run misses: tools the run itself used that were not seeds (found by search, or guessed)
    for lab, f in (("own_miss_0", lambda k: len(U[k] - seeds(k)) == 0), ("own_miss_1", lambda k: len(U[k] - seeds(k)) == 1), ("own_miss_2plus", lambda k: len(U[k] - seeds(k)) >= 2)):
        sub = [k for k in ks if f(k)]
        if len(sub) < 5:
            continue
        P = {k: tp[k]["bill"] for k in sub}; B1 = {k: tp[(m, "a1", k[2])]["bill"] for k in sub}
        out[lab] = {"n": len(sub), "bill_pol_over_a1": [round(x, 3) for x in lib.boot_ratio(P, B1, sub, sc)],
                    "acc_pol": round(sum(tp[k]["success"] for k in sub) / len(sub), 3), "acc_a1": round(sum(tp[(m, "a1", k[2])]["success"] for k in sub) / len(sub), 3),
                    "searches_pol_mean": round(st.mean(tp[k]["searches"] for k in sub), 2), "no_matches_pol_mean": round(st.mean(tp[k]["no_matches"] for k in sub), 3),
                    "steps_pol_mean": round(st.mean(tp[k]["steps"] for k in sub), 1), "steps_a1_mean": round(st.mean(tp[(m, "a1", k[2])]["steps"] for k in sub), 1)}
    # (c) slope of log(bill pol/bill a1) on majority-gold recall (task level), scenario bootstrap
    pts = [(k, len(seeds(k) & G["maj"][k[2]]) / len(G["maj"][k[2]])) for k in ks if G["maj"][k[2]]]
    import math
    def slope_fn(sub, pts=dict(pts)):
        xs = [pts[k] for k in sub]; ys = [math.log(tp[k]["bill"] / tp[(m, "a1", k[2])]["bill"]) for k in sub]
        mx, my = st.mean(xs), st.mean(ys); sxx = sum((x - mx) ** 2 for x in xs)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else float("nan")
    out["slope_logbillratio_on_recall_maj"] = {"n": len(pts), "slope": [round(x, 3) for x in lib.boot_stat([k for k, _ in pts], sc, slope_fn)]}
    # recall vs success within pol
    def slope_succ(sub, pts=dict(pts)):
        xs = [pts[k] for k in sub]; ys = [int(tp[k]["success"]) for k in sub]
        mx, my = st.mean(xs), st.mean(ys); sxx = sum((x - mx) ** 2 for x in xs)
        return sum((x - mx) * (y - my) for x, y in zip(xs, ys)) / sxx if sxx else float("nan")
    out["slope_success_on_recall_maj"] = {"n": len(pts), "slope": [round(x, 3) for x in lib.boot_stat([k for k, _ in pts], sc, slope_succ)]}
    E3["%s/%s" % (m, a)] = out

# how the missed tools were found: by search (shown_before True) or guessed (shown_before False), and attempts of undeclared tools (route text)
found = collections.defaultdict(collections.Counter)
for m, a in EXP_ARMS + [("deepseek", "a1"), ("gptoss", "a1"), ("glm", "a1")]:
    for k in keys_of(m, a):
        s = seeds(k)
        for e in tr[k]["events"]:
            if e["type"] == "call" and e["route"] == "run" and e["inner"] in cat and not lib.is_core(e["inner"]):
                kind = "seed" if e["inner"] in s else ("shown_by_search" if e.get("shown_before") else "guessed_unseen")
                found["%s/%s" % (m, a)][kind] += 1
        found["%s/%s" % (m, a)]["text_attempts_undeclared"] += sum(A[k].values())
        found["%s/%s" % (m, a)]["n_runs"] += 1
E3["call_provenance"] = {k: dict(v) for k, v in found.items()}

# ------------------------------------------------------------------ E4 predictor
E4 = {}
for m, a in EXP_ARMS:
    ks = keys_of(m, a)
    ps = {k: tp[k]["pred_bill"] for k in ks}; bl = {k: tp[k]["bill"] for k in ks}
    share = lib.boot_ratio(ps, bl, ks, sc)
    a1k = [k for k in ks if (m, "a1", k[2]) in tp]
    A1b = {k: tp[(m, "a1", k[2])]["bill"] for k in a1k}
    agent = {k: tp[k]["bill"] - tp[k]["pred_bill"] for k in a1k}
    d = {"n": len(ks), "pred_share_of_pol_bill": [round(x, 4) for x in share],
         "pol_over_a1": [round(x, 3) for x in lib.boot_ratio({k: tp[k]["bill"] for k in a1k}, A1b, a1k, sc)],
         "pol_without_predictor_over_a1": [round(x, 3) for x in lib.boot_ratio(agent, A1b, a1k, sc)],
         "pred_tokens_prompt_mean": round(st.mean(tr[k]["pred"]["prompt"] for k in ks if tr[k]["pred"]), 0),
         "pred_cached_share": round(sum(tr[k]["pred"]["cached"] for k in ks if tr[k]["pred"]) / sum(tr[k]["pred"]["prompt"] for k in ks if tr[k]["pred"]), 3),
         "pred_output_mean": round(st.mean(tr[k]["pred"]["out"] for k in ks if tr[k]["pred"]), 0)}
    # predicted apps vs gold apps and gt_num_apps
    def apps(s):
        return {gold.app_of(n) for n in s}
    gt_n = {k: tp[k]["gt_num_apps"] for k in ks}
    pa = {k: apps(seeds(k)) for k in ks}
    d["pred_apps_mean"] = round(st.mean(len(pa[k]) for k in ks), 2); d["gt_num_apps_mean"] = round(st.mean(gt_n.values()), 2)
    d["pred_apps_eq_gt_num_apps"] = [round(x, 3) for x in lib.boot_stat(ks, sc, lambda sub: sum(1 for k in sub if len(pa[k]) == gt_n[k]) / len(sub))]
    d["pred_apps_gt_gt_num_apps"] = [round(x, 3) for x in lib.boot_stat(ks, sc, lambda sub: sum(1 for k in sub if len(pa[k]) > gt_n[k]) / len(sub))]
    d["pred_apps_lt_gt_num_apps"] = [round(x, 3) for x in lib.boot_stat(ks, sc, lambda sub: sum(1 for k in sub if len(pa[k]) < gt_n[k]) / len(sub))]
    gk = [k for k in ks if G["maj"][k[2]]]
    ga = {k: apps(G["maj"][k[2]]) for k in gk}
    d["app_recall_vs_maj_gold"] = [round(x, 3) for x in lib.boot_stat(gk, sc, lambda sub: sum(len(pa[k] & ga[k]) for k in sub) / sum(len(ga[k]) for k in sub))]
    d["app_precision_vs_maj_gold"] = [round(x, 3) for x in lib.boot_stat(gk, sc, lambda sub: sum(len(pa[k] & ga[k]) for k in sub) / sum(len(pa[k]) for k in sub))]
    d["share_tasks_all_gold_apps_predicted"] = [round(x, 3) for x in lib.boot_stat(gk, sc, lambda sub: sum(1 for k in sub if ga[k] <= pa[k]) / len(sub))]
    # apps the agent actually used (own run, any success status) vs predicted
    ok = [k for k in ks if U[k]]
    ua = {k: apps(U[k]) for k in ok}
    d["own_app_recall"] = [round(x, 3) for x in lib.boot_stat(ok, sc, lambda sub: sum(len(pa[k] & ua[k]) for k in sub) / sum(len(ua[k]) for k in sub))]
    d["pred_valid_line_fallback_runs"] = sum(1 for k in ks if not seeds(k))
    E4["%s/%s" % (m, a)] = d

# ------------------------------------------------------------------ E5 unseen apps
need, ttools, train_ids = gold.train_apps()
seen_apps = set(need)
E5 = {"train_tasks": len(train_ids), "apps_needed_in_train": dict(need), "apps_all": sorted({gold.app_of(n) for n in cat if not n.startswith("supervisor") and not n.startswith("api_docs")})}
unseen_apps = set(E5["apps_all"]) - seen_apps
E5["unseen_apps"] = sorted(unseen_apps)
E5["train_tools_needed_n"] = len(ttools)
tk = {}
for t in tasks:
    g = G["any"][t]
    gm = G["maj"][t]
    base = gm if gm else g
    if not base:
        tk[t] = None; continue
    ap = {gold.app_of(n) for n in base}
    tk[t] = "unseen" if (ap & unseen_apps) else "seen_only"
E5["tasks_by_class"] = dict(collections.Counter(v for v in tk.values()))
E5["tasks_no_success"] = sum(1 for v in tk.values() if v is None)
E5["by_class"] = {}
for m, a in EXP_ARMS:
    for cls in ("seen_only", "unseen"):
        ks = [k for k in keys_of(m, a) if tk[k[2]] == cls and G["maj"][k[2]]]
        if len(ks) < 5:
            continue
        P = {k: tp[k]["bill"] for k in ks}; B1 = {k: tp[(m, "a1", k[2])]["bill"] for k in ks if (m, "a1", k[2]) in tp}
        kk = [k for k in ks if k in B1]
        def rec(sub):
            return sum(len(seeds(k) & G["maj"][k[2]]) for k in sub) / sum(len(G["maj"][k[2]]) for k in sub)
        E5["by_class"]["%s/%s/%s" % (m, a, cls)] = {
            "n_tasks": len(ks), "recall_maj": [round(x, 3) for x in lib.boot_stat(ks, sc, rec)],
            "share_full_recall": [round(x, 3) for x in lib.boot_stat(ks, sc, lambda sub: sum(1 for k in sub if G["maj"][k[2]] <= seeds(k)) / len(sub))],
            "bill_pol_over_a1": [round(x, 3) for x in lib.boot_ratio(P, B1, kk, sc)],
            "acc_pol": round(sum(tp[k]["success"] for k in ks) / len(ks), 3), "acc_a1": round(sum(tp[(m, "a1", k[2])]["success"] for k in kk) / len(kk), 3)}
# per-app recall of the predictor (maj gold tools by app), pooled over the 4 pol arms
perapp = collections.defaultdict(lambda: [0, 0])
for m, a in EXP_ARMS:
    for k in keys_of(m, a):
        g = G["maj"][k[2]]
        if g:
            for n in g:
                perapp[gold.app_of(n)][1] += 1
                perapp[gold.app_of(n)][0] += (n in seeds(k))
E5["per_app_recall_pooled"] = {ap: {"hit": h, "gold": d, "recall": round(h / d, 3), "seen_in_train": ap in seen_apps} for ap, (h, d) in sorted(perapp.items())}

OUT.update({"E1_declared_size": E1, "E2_seed_quality": E2, "E3_misses": E3, "E4_predictor": E4, "E5_unseen_apps": E5})
json.dump(OUT, open(os.path.join(lib.OUT, "exposure.json"), "w"), indent=1)
print(json.dumps(OUT, indent=1)[:200000])
