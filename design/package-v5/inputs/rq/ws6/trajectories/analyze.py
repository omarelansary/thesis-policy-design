"""WS6 trajectories part 1: paired behavioural contrasts, bill decomposition by turn type, relations to bill/success. Offline, stdlib only.
Run (after extract.py): python3 -I analyze.py   -> metrics.json, tables.md. Scenario-clustered percentile bootstrap, B=2000, seed 20261213."""
import json, os, sys, math, random, collections
HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(HERE))))
sys.path.insert(0, os.path.join(PKG, "tools", "rq"))
import eval_analyze as EA  # frozen, not edited
B, SEED = 2000, 20261213
rows = [json.loads(l) for l in open(os.path.join(HERE, "behaviour.jsonl"))]
IDX = {(r["model"], r["arm"], r["task"]): r for r in rows}
def div(a, b): return a / b if b else None
def addm(r):
    t = r["n_agent_turns"]
    r["m"] = {
        "agent_turns": t, "api_calls": r["calls_total"], "search_calls": r["n_search_env"],
        "calls_per_turn": div(r["calls_total"] + r["n_search_env"], t), "parallel_share": div(r["parallel_turns"], t),
        "repeat_calls": r["repeat_calls"], "loop_flag3": int(r["max_identical"] >= 3), "repeat_after_error": r["repeat_after_error"],
        "env_errors": r["err_total"], "err_share": r["err_share"], "err_401": r["err_401"], "err_friction": r["err_friction"], "err_api_exception": r["err_exception"] - r["err_401"],
        "longest_all_error_run": r["longest_all_error_run"],
        "text_only_turns": r["text_only_turns"], "text_only_flag": int(r["text_only_turns"] > 0),
        "nomatch": r["nomatch_env"], "query_words": r["query_words"],
        "first_work_turn": r["first_work_turn"], "first_work_or_search_turn": r["first_work_turn_incl_search"],
        "login_calls": r["login_calls"], "cred_calls": r["cred_calls"], "setup_calls": r["setup_calls"], "setup_share": div(r["setup_calls"], r["calls_total"]),
        "complete_called": int(r["complete_called"]), "complete_turn": r["complete_turn"],
        "reasoning_per_turn": r["reasoning_per_turn"], "completion_per_turn": r["completion_per_turn"],
        "prompt_per_turn": div(r["agent_prompt"], t), "cached_share": div(r["agent_cached"], r["agent_prompt"]),
        "pred_bill": r["pred_bill"], "pred_share": div(r["pred_bill"], r["bill"]), "bill": r["bill"], "bill_per_turn": div(r["bill"] - r["pred_bill"], t), "success": int(r["success"]),
        "place_order_attempt": int(bool(r["place_order"])),
    }
    for ty in ("work", "search", "setup", "error", "friction", "textonly", "complete", "unmatched"):
        r["m"]["bill_" + ty] = r["bill_by_turn_type"].get(ty, 0.0)
        r["m"]["turns_" + ty] = r["turn_types"].get(ty, 0)
for r in rows: addm(r)
METRICS = list(rows[0]["m"].keys())

def pair_keys(model, a, b, flt=None):
    ks = sorted(k[2] for k in IDX if k[0] == model and k[1] == a and (model, b, k[2]) in IDX)
    if flt: ks = [t for t in ks if flt(IDX[(model, a, t)], IDX[(model, b, t)])]
    return ks
def clustered_mean_diff(model, a, b, metric, keys, boot=B, seed=SEED):
    """mean over matched task-passes of metric(a) - metric(b); only pairs where both are defined. Bootstrap over scenarios."""
    sc = collections.defaultdict(lambda: [0.0, 0])
    for t in keys:
        x, y = IDX[(model, a, t)]["m"][metric], IDX[(model, b, t)]["m"][metric]
        if x is None or y is None: continue
        s = sc[IDX[(model, a, t)]["scen"]]; s[0] += x - y; s[1] += 1
    cl = sorted(sc); n = sum(sc[c][1] for c in cl)
    if n == 0: return None
    est = sum(sc[c][0] for c in cl) / n
    rnd = random.Random(seed); bs = []
    for _ in range(boot):
        S = N = 0
        for _ in cl:
            c = cl[int(rnd.random() * len(cl))]; S += sc[c][0]; N += sc[c][1]
        if N: bs.append(S / N)
    bs.sort()
    return {"n": n, "diff": est, "lo": bs[int(.025 * len(bs))], "hi": bs[int(.975 * len(bs)) - 1]}
def arm_mean(model, arm, metric, keys):
    v = [IDX[(model, arm, t)]["m"][metric] for t in keys if IDX[(model, arm, t)]["m"][metric] is not None]
    return (sum(v) / len(v), len(v)) if v else (None, 0)
def ratio_sums(model, a, b, num, den, keys):
    """ratio of sums over matched task-passes of metric `num` (arm a)/(arm b), scenario-clustered, via the frozen ratio_ci"""
    A = {t: {"scen": IDX[(model, a, t)]["scen"], "v": IDX[(model, a, t)]["m"][num] or 0.0} for t in keys}
    Bd = {t: {"scen": IDX[(model, b, t)]["scen"], "v": IDX[(model, b, t)]["m"][num] or 0.0} for t in keys}
    return EA.ratio_ci(A, Bd, lambda x: x["v"], keys=keys, boot=B, seed=SEED)
def f(x, d=2):
    if x is None: return "NA"
    return f"{x:.{d}f}"
CONTRASTS = [("deepseek", "pol", "a1"), ("deepseek", "pol_nocon", "a1"), ("deepseek", "pol", "pol_nocon"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1")]
out = {"contrasts": {}, "arm_means": {}}
md = []
MAIN = ["agent_turns", "api_calls", "search_calls", "calls_per_turn", "parallel_share", "repeat_calls", "loop_flag3", "env_errors", "err_share", "err_401", "err_friction", "err_api_exception",
        "text_only_turns", "text_only_flag", "nomatch", "first_work_turn", "first_work_or_search_turn", "login_calls", "cred_calls", "setup_calls", "setup_share", "complete_called", "complete_turn",
        "reasoning_per_turn", "completion_per_turn", "prompt_per_turn", "cached_share", "pred_bill", "bill_per_turn", "bill", "success", "place_order_attempt"]
for model, a, b in CONTRASTS:
    keys = pair_keys(model, a, b)
    ck = f"{model}:{a}-{b}"
    out["contrasts"][ck] = {"n_matched": len(keys), "n_scen": len({IDX[(model, a, t)]["scen"] for t in keys}), "metrics": {}}
    md.append(f"\n### {model}: {a} minus {b} (matched task-passes n={len(keys)})\n\n| metric | {a} mean | {b} mean | paired diff [95% scen.-cluster CI] | n pairs |\n|---|---|---|---|---|")
    for mt in MAIN:
        ma, _ = arm_mean(model, a, mt, keys); mb, _ = arm_mean(model, b, mt, keys)
        cd = clustered_mean_diff(model, a, b, mt, keys)
        out["contrasts"][ck]["metrics"][mt] = {"a_mean": ma, "b_mean": mb, "diff": cd}
        if cd: md.append(f"| {mt} | {f(ma, 3)} | {f(mb, 3)} | {f(cd['diff'], 3)} [{f(cd['lo'], 3)}, {f(cd['hi'], 3)}] | {cd['n']} |")
    # ratio of sums for counts
    out["contrasts"][ck]["ratio_of_sums"] = {}
    md.append(f"\nRatio of sums {a}/{b}: ")
    for mt in ["agent_turns", "api_calls", "search_calls", "env_errors", "repeat_calls", "text_only_turns", "login_calls", "setup_calls", "bill", "bill_work", "bill_search", "bill_setup", "bill_error", "bill_friction", "bill_textonly", "bill_complete", "pred_bill"]:
        rc = ratio_sums(model, a, b, mt, None, keys)
        out["contrasts"][ck]["ratio_of_sums"][mt] = rc
        if rc and rc['boot95']: md.append(f"- {mt}: {rc['ratio']} [{rc['boot95'][0]}, {rc['boot95'][1]}] (sum {a}={sum(IDX[(model,a,t)]['m'][mt] or 0 for t in keys):.0f}, {b}={sum(IDX[(model,b,t)]['m'][mt] or 0 for t in keys):.0f})")
    # bill decomposition: bill = turns x per-turn bill (ratio of sums; exact)
    sa = sum(IDX[(model, a, t)]["m"]["agent_turns"] for t in keys); sb = sum(IDX[(model, b, t)]["m"]["agent_turns"] for t in keys)
    ba = sum(IDX[(model, a, t)]["bill"] - IDX[(model, a, t)]["pred_bill"] for t in keys); bb = sum(IDX[(model, b, t)]["bill"] - IDX[(model, b, t)]["pred_bill"] for t in keys)
    pa = sum(IDX[(model, a, t)]["pred_bill"] for t in keys); pb = sum(IDX[(model, b, t)]["pred_bill"] for t in keys)
    out["contrasts"][ck]["decomposition"] = {"turns_ratio": sa / sb, "agent_bill_per_turn_ratio": (ba / sa) / (bb / sb), "agent_bill_ratio": ba / bb, "pred_bill_a": pa, "pred_bill_b": pb, "bill_a": ba + pa, "bill_b": bb + pb,
                                              "bill_ratio": (ba + pa) / (bb + pb)}
    md.append(f"\nDecomposition ({a}/{b}): agent-turn count ratio {sa/sb:.3f} x agent bill-per-turn ratio {(ba/sa)/(bb/sb):.3f} = agent bill ratio {ba/bb:.3f}; predictor bill {pa:.0f} vs {pb:.0f}; total bill ratio {(ba+pa)/(bb+pb):.3f}")
# arm means over all task-passes (not matched) for descriptive
md.append("\n### Arm means over all task-passes in the arm\n\n| model | arm | n | " + " | ".join(["agent_turns", "api_calls", "search_calls", "env_errors", "err_share", "repeat_calls", "text_only_turns", "first_work_turn", "setup_calls", "complete_called", "reasoning_per_turn", "bill", "success"]) + " |\n|" + "---|" * 15)
for model in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol_nocon", "pol", "pol_noexp", "pol_forcectl"):
        ks = [k for k in IDX if k[0] == model and k[1] == arm]
        if not ks: continue
        vals = []
        for mt in ["agent_turns", "api_calls", "search_calls", "env_errors", "err_share", "repeat_calls", "text_only_turns", "first_work_turn", "setup_calls", "complete_called", "reasoning_per_turn", "bill", "success"]:
            v = [IDX[k]["m"][mt] for k in ks if IDX[k]["m"][mt] is not None]
            vals.append(f(sum(v) / len(v), 3 if mt in ("err_share", "complete_called", "success") else 1))
        md.append(f"| {model} | {arm} | {len(ks)} | " + " | ".join(vals) + " |")
        out["arm_means"][f"{model}:{arm}"] = {mt: (sum(IDX[k]["m"][mt] for k in ks if IDX[k]["m"][mt] is not None) / max(1, sum(1 for k in ks if IDX[k]["m"][mt] is not None))) for mt in METRICS}
# ------------- bill by turn type (mean per task-pass, matched) -------------
md.append("\n### Mean bill per task-pass by turn type (request bill attributed to the type of the turn it produced; predictor separate; matched pairs)\n")
TY = ["work", "search", "setup", "error", "friction", "textonly", "complete"]
md.append("| model | arm | n | predictor | " + " | ".join(TY) + " | total |\n|" + "---|" * (len(TY) + 5))
for model, a, b in CONTRASTS:
    keys = pair_keys(model, a, b)
    for arm in (a, b):
        vs = [sum(IDX[(model, arm, t)]["m"]["bill_" + ty] for t in keys) / len(keys) for ty in TY]
        pr = sum(IDX[(model, arm, t)]["pred_bill"] for t in keys) / len(keys)
        md.append(f"| {model} {a}-{b} | {arm} | {len(keys)} | {pr:.0f} | " + " | ".join(f"{v:.0f}" for v in vs) + f" | {sum(vs)+pr:.0f} |")
md.append("\nPaired diff (a minus b) in mean bill by turn type, with 95% CI (bill units per task-pass):\n\n| contrast | " + " | ".join(["predictor"] + TY) + " |\n|" + "---|" * (len(TY) + 2))
out["bill_type_diff"] = {}
for model, a, b in CONTRASTS:
    keys = pair_keys(model, a, b); cells = []
    for mt in ["pred_bill"] + ["bill_" + ty for ty in TY]:
        cd = clustered_mean_diff(model, a, b, mt, keys); out["bill_type_diff"][f"{model}:{a}-{b}:{mt}"] = cd
        cells.append(f"{cd['diff']:.0f} [{cd['lo']:.0f}, {cd['hi']:.0f}]")
    md.append(f"| {model} {a}-{b} | " + " | ".join(cells) + " |")
# ------------- relations to bill and success -------------
def ranks(v):
    o = sorted(range(len(v)), key=lambda i: v[i]); r = [0.0] * len(v); i = 0
    while i < len(o):
        j = i
        while j + 1 < len(o) and v[o[j + 1]] == v[o[i]]: j += 1
        for k in range(i, j + 1): r[o[k]] = (i + j) / 2 + 1
        i = j + 1
    return r
def pearson_cl(x, y, scen, boot=1000, seed=SEED):
    def pr(ix):
        n = len(ix); mx = sum(x[i] for i in ix) / n; my = sum(y[i] for i in ix) / n
        sxx = sum((x[i] - mx) ** 2 for i in ix); syy = sum((y[i] - my) ** 2 for i in ix); sxy = sum((x[i] - mx) * (y[i] - my) for i in ix)
        return sxy / math.sqrt(sxx * syy) if sxx > 0 and syy > 0 else float("nan")
    est = pr(list(range(len(x))))
    sc = collections.defaultdict(list)
    for i, s in enumerate(scen): sc[s].append(i)
    cl = sorted(sc); rnd = random.Random(seed); bs = []
    for _ in range(boot):
        ix = [i for c in (cl[int(rnd.random() * len(cl))] for _ in cl) for i in sc[c]]
        v = pr(ix)
        if v == v: bs.append(v)
    bs.sort()
    return est, (bs[int(.025 * len(bs))], bs[int(.975 * len(bs)) - 1]) if bs else (None, None)
REL = ["agent_turns", "api_calls", "search_calls", "env_errors", "err_share", "repeat_calls", "text_only_turns", "first_work_turn", "setup_calls", "reasoning_per_turn", "calls_per_turn", "complete_turn"]
md.append("\n### Within-arm Spearman correlation of each behaviour with the bill (log-free rank corr) and with success, task level, scenario-clustered 95% CI\n")
md.append("| model | arm | n | metric | rho with bill | rho with success |\n|---|---|---|---|---|---|")
out["relations"] = {}
for model in ("deepseek", "gptoss", "glm"):
    for arm in ("a1", "pol"):
        ks = [k for k in IDX if k[0] == model and k[1] == arm]
        for mt in REL:
            ks2 = [k for k in ks if IDX[k]["m"][mt] is not None]
            x = ranks([IDX[k]["m"][mt] for k in ks2]); yb = ranks([IDX[k]["bill"] for k in ks2]); ys = ranks([IDX[k]["m"]["success"] for k in ks2]); sc = [IDX[k]["scen"] for k in ks2]
            rb, cb = pearson_cl(x, yb, sc, boot=300); rs, cs = pearson_cl(x, ys, sc, boot=300)
            out["relations"][f"{model}:{arm}:{mt}"] = {"n": len(ks2), "rho_bill": rb, "ci_bill": cb, "rho_success": rs, "ci_success": cs}
            md.append(f"| {model} | {arm} | {len(ks2)} | {mt} | {rb:.2f} [{cb[0]:.2f}, {cb[1]:.2f}] | {rs:.2f} [{cs[0]:.2f}, {cs[1]:.2f}] |")
# paired deltas
md.append("\n### Pair-level: Spearman of (pol - a1) behaviour difference with (pol - a1) bill difference and success difference\n\n| model | metric | n | rho with d bill | rho with d success |\n|---|---|---|---|---|")
for model, a, b in [("deepseek", "pol", "a1"), ("gptoss", "pol", "a1"), ("glm", "pol", "a1")]:
    keys = pair_keys(model, a, b)
    for mt in REL:
        ks = [t for t in keys if IDX[(model, a, t)]["m"][mt] is not None and IDX[(model, b, t)]["m"][mt] is not None]
        dx = ranks([IDX[(model, a, t)]["m"][mt] - IDX[(model, b, t)]["m"][mt] for t in ks]); db = ranks([IDX[(model, a, t)]["bill"] - IDX[(model, b, t)]["bill"] for t in ks])
        ds = ranks([int(IDX[(model, a, t)]["success"]) - int(IDX[(model, b, t)]["success"]) for t in ks]); sc = [IDX[(model, a, t)]["scen"] for t in ks]
        rb, cb = pearson_cl(dx, db, sc, boot=300); rs, cs = pearson_cl(dx, ds, sc, boot=300)
        out["relations"][f"pair:{model}:{mt}"] = {"n": len(ks), "rho_dbill": rb, "ci": cb, "rho_dsucc": rs, "ci_s": cs}
        md.append(f"| {model} | d {mt} | {len(ks)} | {rb:.2f} [{cb[0]:.2f}, {cb[1]:.2f}] | {rs:.2f} [{cs[0]:.2f}, {cs[1]:.2f}] |")
json.dump(out, open(os.path.join(HERE, "metrics.json"), "w"), indent=1, default=float)
open(os.path.join(HERE, "tables.md"), "w").write("\n".join(md) + "\n")
print("ok")
