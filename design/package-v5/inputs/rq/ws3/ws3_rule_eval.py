#!/usr/bin/env python3
"""WS3: score the shipped rule (tools/rq/policy_config.decide) as regret against the best fixed configuration over the condition grid.
  python3 -I ws3_rule_eval.py OUTFILE [resolved|point]
In-sample (full grid, 240 cells per model: r x premium x output weight x cache) and OUT-OF-FOLD by scenario (leave one scenario out on a coarse grid of
32 cells, B=300 bootstrap inside each fold: the rule is re-derived from the other scenarios and its choice is scored on the held-out scenario).
Score = grid mean over cells of (bill of the configuration used / bill of A1), each cell a ratio of sums over scenarios. Development evidence only."""
import json, os, random, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
import policy_config as pc

R = [0.025, 0.05, 0.08, 0.10, 0.15, 0.25, 0.35, 0.50, 0.75, 1.0]
P = [1.0, 1.25, 2.0]
W = [1, 2, 4, 8]
CACHES = ["warm", "cold"]
RC = [0.025, 0.08, 0.25, 1.0]; PC = [1.0, 2.0]; WC = [2, 4]


def sub(table, drop):
    keep = [i for i, s in enumerate(table["scenarios"]) if s != drop]
    out = {"scenarios": [table["scenarios"][i] for i in keep]}
    for k, v in table.items():
        if k != "scenarios": out[k] = [v[i] for i in keep]
    return out


def sbill(table, arm, cache, s, r, p, w):
    if s not in table["scenarios"]: return 0.0
    return pc._bill(table[arm + "|" + cache][table["scenarios"].index(s)], r, p, w)


def run(outfile, mode="resolved"):
    res = {}
    for mk in ("dsflash", "gptoss"):
        m = pc._DATA["models"][mk]; spass = pc._DATA["spass"][mk]; flags = m["accuracy_flag"]; T = m["tables"]
        res[mk] = {}
        # in-sample, full grid
        cells = [(c, p, w, r) for c in CACHES for p in P for w in W for r in R]
        ins = {est: {"A1": 0.0, "TA": 0.0, "H": 0.0, "rule": 0.0, "per_cell_best_of_menu": 0.0, "choice_counts": {}} for est in T}
        for (c, p, w, r) in cells:
            ch, _, _ = pc.decide(T, flags, spass, r, p, w, c, mode=mode)
            for est, t in T.items():
                tot = {a: sum(pc._bill(row, r, p, w) for row in t[a + "|" + c]) for a in ("a1", "ta", "h")}
                menu = ["a1", "h"] + ([] if flags["ta"] else ["ta"])
                ins[est]["A1"] += 1.0; ins[est]["TA"] += tot["ta"] / tot["a1"]; ins[est]["H"] += tot["h"] / tot["a1"]; ins[est]["rule"] += tot[ch] / tot["a1"]
                ins[est]["per_cell_best_of_menu"] += min(tot[a] for a in menu) / tot["a1"]
                ins[est]["choice_counts"][ch] = ins[est]["choice_counts"].get(ch, 0) + 1
        for est in ins:
            for k in ("A1", "TA", "H", "rule", "per_cell_best_of_menu"): ins[est][k] = round(ins[est][k] / len(cells), 4)
        res[mk]["in_sample_full_grid_mean_ratio_to_A1"] = ins
        # out of fold, coarse grid
        cells = [(c, p, w, r) for c in CACHES for p in PC for w in WC for r in RC]
        scs = T["aggregate"]["scenarios"]
        oof = {est: {"A1": 0.0, "TA": 0.0, "H": 0.0, "rule": 0.0, "best_fixed_in_fold": 0.0, "choices": {"a1": 0, "h": 0, "ta": 0}} for est in T}
        acc = {est: {k: {cell: {} for cell in cells} for k in ("a1", "ta", "h", "rule", "fixed")} for est in T}
        fixed_counts = {}
        for s in scs:
            tr = {est: sub(t, s) for est, t in T.items()}
            # best fixed in fold: lowest grid mean ratio among the menu (aggregate estimand, in-fold)
            gm = {a: 0.0 for a in ("a1", "ta", "h")}
            for (c, p, w, r) in cells:
                base = sum(pc._bill(row, r, p, w) for row in tr["aggregate"]["a1|" + c])
                for a in gm: gm[a] += sum(pc._bill(row, r, p, w) for row in tr["aggregate"][a + "|" + c]) / base
            menu = [a for a in ("a1", "h", "ta") if a == "a1" or not flags[a]]
            fx = min(menu, key=lambda a: gm[a]); fixed_counts[fx] = fixed_counts.get(fx, 0) + 1
            for cell in cells:
                c, p, w, r = cell
                ch, _, _ = pc.decide(tr, flags, spass, r, p, w, c, b=300, mode=mode)
                for est in T:
                    oof[est]["choices"][ch] += 1
                    for k, a in (("a1", "a1"), ("ta", "ta"), ("h", "h"), ("rule", ch), ("fixed", fx)): acc[est][k][cell][s] = sbill(T[est], a, c, s, r, p, w)
        for est in T:
            ss = T[est]["scenarios"]
            def gmean(k, cnt):
                return sum(sum(cnt[i] * acc[est][k][cell][ss[i]] for i in range(len(ss))) / sum(cnt[i] * acc[est]["a1"][cell][ss[i]] for i in range(len(ss))) for cell in cells) / len(cells)
            ones = [1] * len(ss)
            for kk, k in (("A1", "a1"), ("TA", "ta"), ("H", "h"), ("rule", "rule"), ("best_fixed_in_fold", "fixed")): oof[est][kk] = round(gmean(k, ones), 4)
            oof[est]["regret_rule_minus_best_fixed"] = round(gmean("rule", ones) - gmean("fixed", ones), 4)
            rnd = random.Random(21); dif = []; rl = []
            for _ in range(300):
                cnt = [0] * len(ss)
                for _ in ss: cnt[rnd.randrange(len(ss))] += 1
                dif.append(gmean("rule", cnt) - gmean("fixed", cnt)); rl.append(gmean("rule", cnt))
            dif.sort(); rl.sort()
            oof[est]["regret_boot95_over_scenarios_selection_not_rerun"] = (round(dif[7], 4), round(dif[292], 4)); oof[est]["rule_ratio_boot95"] = (round(rl[7], 4), round(rl[292], 4))
            oof[est]["fixed_choice_over_folds"] = fixed_counts
        res[mk]["out_of_fold_coarse_grid_32_cells"] = oof
    json.dump(res, open(outfile, "w"), indent=1); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else "resolved")
