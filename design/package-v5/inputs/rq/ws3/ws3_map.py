#!/usr/bin/env python3
"""WS3 (RQ programme, AUTH-078): condition map of layout (TA vs A1) and initial exposure (H vs A1) from the stored Stage C runs.
Offline; reads run folders only (no model request); DEVELOPMENT evidence (57 dev tasks, designer-seen; every number is in-sample unless marked out-of-fold).
  python3 -I ws3_map.py OUTDIR      writes grid.csv, breakeven.csv, preferred.csv, routes.csv, sensitivity.csv, regret.json, accuracy.json, components.json, check.json
Reuses tools/stagec_analysis.py (load, pair_stats, acc_pair, bill) unchanged: loading and the reproduction check.

Bill of a task-pass (unit: fresh input price):  F + r*C + (p-1)*W + w*O
  F = prompt - cached, C = cached tokens, O = output tokens (w = output price / fresh input price), W = tokens written to a cache at premium p.
Write approximation 'seen': W_i = max(0, min(F_i, cached_{i+1} - cached_i)): the part of request i's fresh tokens the next request of the same task reads back
  (the trace shows a new cached prefix); the last request of a task writes nothing (lower bound). 'all': premium on every fresh token (upper bound).
Cache state: warm = as observed; cold = first request of every task fully fresh (H: its predictor call and first agent request fresh), as in stagec_closure.
Estimands: aggregate (all matched task-passes, runaways included) and never_capped (tasks no Stage C arm capped or refused, as in the closure).
Intervals: scenario-clustered bootstrap (resample scenarios, B=2000, one draw shared by every cell of a contrast); 19 clusters: unreliable at this size."""
import collections, csv, json, os, random, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools")
import stagec_analysis as SA

MODELS = ["dsflash", "gptoss"]
R_GRID = [0.025, 0.05, 0.08, 0.10, 0.15, 0.25, 0.35, 0.50, 0.75, 1.0]
P_GRID = [1.0, 1.25, 2.0]
W_GRID = [1, 2, 4, 8]
CACHES = ["warm", "cold"]
CONTRASTS = [("ta", "a1"), ("h", "a1"), ("a1s", "a1"), ("k0", "a1"), ("h", "ta")]
ESTIMANDS = ["aggregate", "never_capped"]
ROUTES = [  # name, r, p, w (ROUTES.md); r for DeepSeek official is 0.02
    ("DeepSeek official (deepseek-flash)", 0.02, 1.0, 4.0), ("Fireworks gpt-oss-120b", 0.10, 1.0, 4.0), ("Groq gpt-oss-120b", 0.515, 1.0, 2.15),
    ("DeepInfra gpt-oss-120b", 0.514, 1.0, 4.6), ("OpenAI GPT-5.6+ 30 min (w assumed 4)", 0.10, 1.25, 4.0), ("Anthropic 5 min (w assumed 4)", 0.10, 1.25, 4.0),
    ("Anthropic 1 h (w assumed 4)", 0.10, 2.0, 4.0), ("Gemini 3.8 Flash", 0.10, 1.0, 5.0), ("Gemini 4 Carbon from 2027-01-12", 0.05, 1.25, 5.0),
    ("Stage C reference (r=0.08, w=4)", 0.08, 1.0, 4.0), ("equal prices (r=1, w=4)", 1.0, 1.0, 4.0)]
B = 2000
SEED = 7


def capped(x): return str(x["rec"].get("terminated", "")) not in ("completed_called", "completed", "")


def comps(rs, arm, cold, wmode):
    n = len(rs); c = [(x["cached"] or 0) for x in rs]
    if cold and n:
        c[0] = 0
        if arm == "h" and n > 1: c[1] = 0
    F = Cc = W = O = 0
    for i, x in enumerate(rs):
        f = x["prompt"] - c[i]; F += f; Cc += c[i]; O += x["completion"]
        if wmode == "all": W += f
        elif i + 1 < n: W += max(0, min(f, c[i + 1] - c[i]))
    return [F, Cc, W, O]


def draws(K, B, seed):
    rnd = random.Random(seed); out = []
    for _ in range(B):
        cnt = [0] * K
        for _ in range(K): cnt[rnd.randrange(K)] += 1
        out.append(cnt)
    return out


def cb(v, r, p, w): return v[0] + r * v[1] + (p - 1) * v[2] + w * v[3]
def pct(vals, q): return vals[min(len(vals) - 1, max(0, int(q * len(vals))))]
def status(lo, hi, pt=None, S=0.0):
    """below1/above1: interval excludes 1 and the distance from 1 exceeds S (the larger pass-to-pass bill spread of the two arms, closure reading rule);
    excl1_within_S: interval excludes 1 but the distance does not exceed S (fragile: not called resolved); unresolved otherwise."""
    if hi < 1: return "below1" if (1 - pt) > S else "excl1_within_S"
    if lo > 1: return "above1" if (pt - 1) > S else "excl1_within_S"
    return "unresolved"
SPASS = {m: json.load(open(f"/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/stagec/closure-{m}.json"))["reading_rules_post_hoc"]["S_F_per_arm"] for m in ("dsflash", "gptoss")}
def smax(mt, x, y): return max(SPASS[mt][a]["S"] for a in (x, y) if a in SPASS[mt])


def rstar(vx, vy, p, w):
    x0 = vx[0] + (p - 1) * vx[2] + w * vx[3]; y0 = vy[0] + (p - 1) * vy[2] + w * vy[3]; dc = vx[1] - vy[1]
    if abs(dc) < 1e-12: return None, None
    return (y0 - x0) / dc, ("cheaper below r*" if x0 < y0 else "cheaper above r*")


def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    G = []; BE = []; PREF = []; RT = []; SENS = []; regret = {}; accuracy = {}; components = {}; check = {}
    for mt in MODELS:
        data = {a: SA.load(mt, a, "c1") for a in SA.ARMS}
        cap_task = {t for a in SA.ARMS for (p, t), x in data[a].items() if str(x["rec"].get("terminated", "")) == "step_cap" or x["rec"].get("refused_400")}
        check[mt] = {"cap_prone_tasks": len(cap_task), "task_passes": {a: len(data[a]) for a in SA.ARMS}}
        vec = {(a, cache, wm): {k: comps(x["ok"], a, cache == "cold", wm) for k, x in data[a].items() if x["ok"]} for a in ("a1", "ta", "h", "a1s", "k0") for cache in CACHES for wm in ("seen", "all")}
        chk = {}
        for (x, y) in CONTRASTS:
            keys = sorted(set(data[x]) & set(data[y])); nk = [k for k in keys if k[1] not in cap_task]
            f = lambda t: SA.bill(t["ok"], 0.08)
            ps = SA.pair_stats(data[x], data[y], f); ps2 = SA.pair_stats({k: data[x][k] for k in nk}, {k: data[y][k] for k in nk}, f)
            m1 = sum(cb(vec[(x, "warm", "seen")][k], .08, 1, 4) for k in keys) / sum(cb(vec[(y, "warm", "seen")][k], .08, 1, 4) for k in keys)
            m2 = sum(cb(vec[(x, "warm", "seen")][k], .08, 1, 4) for k in nk) / sum(cb(vec[(y, "warm", "seen")][k], .08, 1, 4) for k in nk)
            chk[f"{x}/{y}"] = {"aggregate_stagec_analysis": ps["ratio"], "aggregate_mine": round(m1, 3), "never_capped_stagec_analysis": ps2["ratio"], "never_capped_mine": round(m2, 3), "n": len(keys), "n_never_capped": len(nk)}
        check[mt]["reproduction_r0.08_p1_w4_warm"] = chk
        accuracy[mt] = {}
        for (x, y) in (("ta", "a1"), ("h", "a1"), ("a1s", "a1"), ("k0", "a1")):
            ap = SA.acc_pair(data[x], data[y]); keys = sorted(set(data[x]) & set(data[y]))
            ap["discordant_x_only_y_only"] = (sum(1 for k in keys if data[x][k]["success"] and not data[y][k]["success"]), sum(1 for k in keys if data[y][k]["success"] and not data[x][k]["success"]))
            ap["net_per_pass"] = {str(p_): sum(data[x][k]["success"] - data[y][k]["success"] for k in keys if k[0] == p_) for p_ in (1, 2) if any(k[0] == p_ for k in keys)}
            ap["flag_loss"] = bool(ap["boot95"][1] < 0 or ap["diff"] <= -0.05); accuracy[mt][f"{x}/{y}"] = ap
        allowed = {"ta": not accuracy[mt]["ta/a1"]["flag_loss"], "h": not accuracy[mt]["h/a1"]["flag_loss"]}
        # bootstrap totals per (est, contrast, cache, wmode)
        bs = {}
        for est in ESTIMANDS:
            for (x, y) in CONTRASTS:
                keys = sorted(set(data[x]) & set(data[y]))
                if est == "never_capped": keys = [k for k in keys if k[1] not in cap_task]
                cl = sorted({k[1].split("_")[0] for k in keys}); idx = {c: i for i, c in enumerate(cl)}; cnts = draws(len(cl), B, SEED)
                for cache in CACHES:
                    for wm in ("seen", "all"):
                        sx = [[0] * 4 for _ in cl]; sy = [[0] * 4 for _ in cl]
                        for k in keys:
                            i = idx[k[1].split("_")[0]]
                            for j in range(4): sx[i][j] += vec[(x, cache, wm)][k][j]; sy[i][j] += vec[(y, cache, wm)][k][j]
                        K = len(cl)
                        bx = [[sum(cn[i] * sx[i][j] for i in range(K)) for j in range(4)] for cn in cnts]; by = [[sum(cn[i] * sy[i][j] for i in range(K)) for j in range(4)] for cn in cnts]
                        bs[(est, x, y, cache, wm)] = {"bx": bx, "by": by, "tx": [sum(s[j] for s in sx) for j in range(4)], "ty": [sum(s[j] for s in sy) for j in range(4)], "clusters": K, "n": len(keys)}

        def rci(est, x, y, cache, wm, r, p, w):
            d = bs[(est, x, y, cache, wm)]; pt = cb(d["tx"], r, p, w) / cb(d["ty"], r, p, w)
            vals = sorted(cb(a, r, p, w) / cb(b, r, p, w) for a, b in zip(d["bx"], d["by"]))
            return pt, pct(vals, 0.025), vals[int(0.975 * len(vals)) - 1]

        def label(est, cache, r, p, w):
            res = {a: rci(est, a, "a1", cache, "seen", r, p, w) for a in ("ta", "h")}
            cheap = [a for a in ("ta", "h") if res[a][2] < 1 and (1 - res[a][0]) > smax(mt, a, "a1")]; flagged_cheap = [a.upper() for a in cheap if not allowed[a]]; ok = [a for a in cheap if allowed[a]]
            pr = {a: (res[a][0], res[a][1], res[a][2]) for a in res}
            if ok:
                best = min(ok, key=lambda a: res[a][0]); txt = best.upper() + " resolved cheaper"
                if len(ok) == 2:
                    ht = rci(est, "h", "ta", cache, "seen", r, p, w); txt = ("TA" if res["ta"][0] < res["h"][0] else "H") + " resolved cheaper than A1; TA vs H " + ("resolved" if ((ht[2] < 1 and 1 - ht[0] > smax(mt, "h", "ta")) or (ht[1] > 1 and ht[0] - 1 > smax(mt, "h", "ta"))) else "not resolved")
                lab = txt
            else:
                pc = [a for a in ("ta", "h") if allowed[a] and res[a][0] < 1]
                if all(res[a][1] > 1 and res[a][0] - 1 > smax(mt, a, "a1") for a in ("ta", "h") if allowed[a]) and any(allowed.values()): lab = "A1 resolved cheapest"
                elif pc: lab = "A1 default (" + "/".join(a.upper() for a in pc) + " cheaper by point, not resolved)"
                else: lab = "A1 default (no resolved difference)"
            if flagged_cheap: lab += " [" + "/".join(flagged_cheap) + " cheaper but accuracy-flagged]"
            return lab, res

        for est in ESTIMANDS:
            for (x, y) in CONTRASTS:
                for cache in CACHES:
                    for p in P_GRID:
                        for w in W_GRID:
                            d = bs[(est, x, y, cache, "seen")]
                            for r in R_GRID:
                                pt, lo, hi = rci(est, x, y, cache, "seen", r, p, w)
                                G.append([mt, est, f"{x}/{y}", cache, p, w, r, round(pt, 4), round(lo, 4), round(hi, 4), status(lo, hi, pt, smax(mt, x, y)), d["n"], d["clusters"]])
                            for wm in ("all",):
                                if (x, y) in (("ta", "a1"), ("h", "a1")) and w == 4:
                                    d2 = bs[(est, x, y, cache, "all")]; rs0, dr = rstar(d2["tx"], d2["ty"], p, w); rs1, dr1 = rstar(d["tx"], d["ty"], p, w)
                                    SENS.append([mt, est, f"{x}/{y}", cache, p, w, "" if rs1 is None else round(rs1, 3), "" if rs0 is None else round(rs0, 3)] + [round(cb(d2["tx"], r, p, w) / cb(d2["ty"], r, p, w), 3) for r in (0.05, 0.25, 1.0)] + [round(cb(d["tx"], r, p, w) / cb(d["ty"], r, p, w), 3) for r in (0.05, 0.25, 1.0)])
                            rs0, dirn = rstar(d["tx"], d["ty"], p, w); vals = []; inr = 0
                            for a, b in zip(d["bx"], d["by"]):
                                v, _ = rstar(a, b, p, w)
                                if v is not None and 0 < v <= 1: inr += 1; vals.append(v)
                            vals.sort()
                            BE.append([mt, est, f"{x}/{y}", cache, p, w, "" if rs0 is None else round(rs0, 4), dirn or "", round(pct(vals, .025), 4) if len(vals) > 40 else "", round(pct(vals, .975), 4) if len(vals) > 40 else "", round(inr / B, 3)])
            for cache in CACHES:
                for p in P_GRID:
                    for w in W_GRID:
                        for r in R_GRID:
                            lab, res = label(est, cache, r, p, w)
                            PREF.append([mt, est, cache, p, w, r, lab, round(res["ta"][0], 3), round(res["h"][0], 3)])
            for (nm, r, p, w) in ROUTES:
                for cache in CACHES:
                    lab, res = label(est, cache, r, p, w)
                    RT.append([mt, est, nm, r, p, w, cache, lab] + [round(v, 3) for a in ("ta", "h") for v in res[a]])
        # regret over the grid, deployable menu {A1, TA, H}, keys common to the three arms
        triple = sorted(set(data["a1"]) & set(data["ta"]) & set(data["h"])); regret[mt] = {}
        for est in ESTIMANDS:
            keys = [k for k in triple if est == "aggregate" or k[1] not in cap_task]
            scs = sorted({k[1].split("_")[0] for k in keys}); sidx = {c: i for i, c in enumerate(scs)}; NS = len(scs)
            V = {}
            for a in ("a1", "ta", "h"):
                for cache in CACHES:
                    S = [[0] * 4 for _ in scs]
                    for k in keys:
                        for j in range(4): S[sidx[k[1].split("_")[0]]][j] += vec[(a, cache, "seen")][k][j]
                    V[(a, cache)] = S
            cells = [(cache, p, w, r) for cache in CACHES for p in P_GRID for w in W_GRID for r in R_GRID]
            sb = lambda a, c, s: cb(V[(a, c[0])][s], c[3], c[1], c[2])
            names = ["a1"] + [a for a in ("ta", "h") if allowed[a]]
            pooled = lambda a, c, ss: sum(sb(a, c, s) for s in ss)
            gm_ = lambda a, ss: sum(pooled(a, c, ss) / pooled("a1", c, ss) for c in cells) / len(cells)
            allss = list(range(NS)); res = {"menu_after_accuracy_flag": names, "accuracy_flagged_out": [a for a in ("ta", "h") if not allowed[a]], "scenarios": NS, "cells": len(cells), "task_passes": len(keys)}
            res["in_sample_grid_mean_ratio_to_A1_fixed"] = {a: round(gm_(a, allss), 4) for a in ("a1", "ta", "h")}
            res["in_sample_per_cell_best_of_menu_mean_ratio"] = round(sum(min(pooled(a, c, allss) / pooled("a1", c, allss) for a in names) for c in cells) / len(cells), 4)
            res["cells_where_each_is_point_best_in_menu"] = {a: sum(1 for c in cells if all(pooled(a, c, allss) <= pooled(b, c, allss) for b in names)) for a in names}
            for delta in (0.0, 0.05, 0.10):
                rule_b = {c: [0.0] * NS for c in cells}; fix_b = {c: [0.0] * NS for c in cells}; a1_b = {c: [sb("a1", c, s) for s in range(NS)] for c in cells}
                picks = collections.Counter(); fpicks = collections.Counter()
                for s in range(NS):
                    tr = [t for t in range(NS) if t != s]; fx = min(names, key=lambda a: gm_(a, tr)); fpicks[fx] += 1
                    for c in cells:
                        base = pooled("a1", c, tr); ch = "a1"; best = 1.0 - delta
                        for a in names:
                            if a != "a1" and pooled(a, c, tr) / base < best: best = pooled(a, c, tr) / base; ch = a
                        picks[ch] += 1; rule_b[c][s] = sb(ch, c, s); fix_b[c][s] = sb(fx, c, s)
                def gm(bd, cnt):
                    return sum(sum(cnt[s] * bd[c][s] for s in range(NS)) / sum(cnt[s] * a1_b[c][s] for s in range(NS)) for c in cells) / len(cells)
                ones = [1] * NS; rnd = random.Random(13); dif = []; rv = []; fv = []
                for _ in range(400):
                    cnt = [0] * NS
                    for _ in range(NS): cnt[rnd.randrange(NS)] += 1
                    a_, b_ = gm(rule_b, cnt), gm(fix_b, cnt); dif.append(a_ - b_); rv.append(a_); fv.append(b_)
                dif.sort(); rv.sort(); fv.sort()
                res[f"loso_switch_if_ratio_below_{1 - delta:.2f}"] = {"oof_mean_ratio_to_A1_rule": round(gm(rule_b, ones), 4), "oof_mean_ratio_best_fixed_chosen_in_fold": round(gm(fix_b, ones), 4), "oof_regret_rule_minus_best_fixed": round(gm(rule_b, ones) - gm(fix_b, ones), 4),
                                                                      "regret_boot95": (round(pct(dif, .025), 4), round(pct(dif, .975), 4)), "rule_boot95": (round(pct(rv, .025), 4), round(pct(rv, .975), 4)), "best_fixed_boot95": (round(pct(fv, .025), 4), round(pct(fv, .975), 4)),
                                                                      "cell_choices_over_folds": dict(picks), "best_fixed_choice_over_folds": dict(fpicks)}
            regret[mt][est] = res
            components[f"{mt}|{est}"] = {"scenarios": scs, **{f"{a}|{cache}": V[(a, cache)] for a in ("a1", "ta", "h") for cache in CACHES}}
    def wr(name, hdr, rows):
        with open(os.path.join(outdir, name), "w", newline="") as f: w_ = csv.writer(f); w_.writerow(hdr); w_.writerows(rows)
    wr("grid.csv", ["model", "estimand", "contrast", "cache", "write_premium", "output_weight", "r", "ratio", "lo95", "hi95", "status", "n_task_passes", "clusters"], G)
    wr("breakeven.csv", ["model", "estimand", "contrast", "cache", "write_premium", "output_weight", "r_star", "direction", "r_star_lo95_among_crossing_resamples", "r_star_hi95", "share_of_resamples_with_crossing_in_(0,1]"], BE)
    wr("preferred.csv", ["model", "estimand", "cache", "write_premium", "output_weight", "r", "preferred", "TA/A1", "H/A1"], PREF)
    wr("routes.csv", ["model", "estimand", "route", "r", "write_premium", "output_weight", "cache", "preferred", "TA/A1", "TA lo", "TA hi", "H/A1", "H lo", "H hi"], RT)
    wr("sensitivity.csv", ["model", "estimand", "contrast", "cache", "write_premium", "output_weight", "r_star_seen", "r_star_all", "ratio_all_r0.05", "ratio_all_r0.25", "ratio_all_r1", "ratio_seen_r0.05", "ratio_seen_r0.25", "ratio_seen_r1"], SENS)
    for n, o in (("regret.json", regret), ("accuracy.json", accuracy), ("check.json", check)): json.dump(o, open(os.path.join(outdir, n), "w"), indent=1)
    json.dump(components, open(os.path.join(outdir, "components.json"), "w"))
    print("done", len(G), len(BE), len(PREF), len(RT))


if __name__ == "__main__":
    main(sys.argv[1])
