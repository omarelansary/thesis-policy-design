"""Subgroup heterogeneity of the policy effect. Exploratory, post hoc. Standard library only.
For each contrast and each dimension: per-group ratio of sums (bill) and paired success difference with scenario-clustered
percentile bootstrap (B=2000), and a permutation test of the interaction (labels permuted across scenarios; variants permuted within scenario).
Writes subgroups.json."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *

PERM = 2000
CONTRASTS = ["deepseek:pol/a1", "gptoss:pol/a1", "glm:pol/a1", "deepseek:pol/nocon", "deepseek:nocon/a1"]


def terciles(vals):
    s = sorted(vals); c1 = s[len(s) // 3]; c2 = s[2 * len(s) // 3]
    return c1, c2


API_CUT = terciles([TASKCOV[t]["gt_num_api_calls"] for t in TASKS])
LINE_CUT = terciles([TASKCOV[t]["gt_num_solution_code_lines"] for t in TASKS])
print("cuts api_calls", API_CUT, "lines", LINE_CUT)


def tercile_label(v, cut):
    return "T1 low" if v <= cut[0] else ("T2 mid" if v <= cut[1] else "T3 high")


def labels(dim):
    L = {}
    for t in TASKS:
        c = TASKCOV[t]
        if dim == "difficulty": L[t] = str(c["gt_difficulty"])
        elif dim == "num_apps": L[t] = "4+" if c["gt_num_apps"] >= 4 else str(c["gt_num_apps"])
        elif dim == "api_calls_tercile": L[t] = tercile_label(c["gt_num_api_calls"], API_CUT)
        elif dim == "code_lines_tercile": L[t] = tercile_label(c["gt_num_solution_code_lines"], LINE_CUT)
        elif dim == "variant": L[t] = str(c["variant"])
        elif dim.startswith("app:"): L[t] = "in" if dim[4:] in APPS[t] else "out"
    return L


DIMS = ["difficulty", "num_apps", "api_calls_tercile", "code_lines_tercile", "variant"] + ["app:" + a for a in ["amazon", "gmail", "phone", "file_system", "simple_note", "venmo", "todoist", "spotify", "splitwise"]]


def Qstat(items, lab):
    """items: list of (tid, A, B, ds). returns (Q_ratio, Q_acc): n-weighted between-group variance of log ratio of sums / acc diff"""
    g = collections.defaultdict(lambda: [0.0, 0.0, 0.0, 0])
    for t, A, B, ds in items:
        v = g[lab[t]]; v[0] += A; v[1] += B; v[2] += ds; v[3] += 1
    n = sum(v[3] for v in g.values()); sA = sum(v[0] for v in g.values()); sB = sum(v[1] for v in g.values()); sd = sum(v[2] for v in g.values())
    lr = math.log(sA / sB); dd = sd / n; qr = qa = 0.0
    for v in g.values():
        if v[3] < 1 or v[0] <= 0: continue
        qr += v[3] / n * (math.log(v[0] / v[1]) - lr) ** 2; qa += v[3] / n * (v[2] / v[3] - dd) ** 2
    return qr, qa


def perm_test(P, dim, rnd):
    lab = labels(dim)
    items = [(t, a["bill"], b["bill"], int(bool(a["success"])) - int(bool(b["success"]))) for t, a, b in P]
    obs = Qstat(items, lab)
    scs = sorted({TASKCOV[t]["scen"] for t, *_ in P}); byscen = collections.defaultdict(list)
    for t, *_ in P: byscen[TASKCOV[t]["scen"]].append(t)
    allscen = SCENS; ge = [0, 0]; tot = 0
    for _ in range(PERM):
        if dim == "variant":
            pl = {}
            for s, ts in byscen.items():
                v = [lab[t] for t in ts]; rnd.shuffle(v)
                for t, x in zip(ts, v): pl[t] = x
        else:
            sh = allscen[:]; rnd.shuffle(sh); mp = dict(zip(allscen, sh)); pl = {}
            for t, *_ in P:
                tt = "%s_%d" % (mp[TASKCOV[t]["scen"]], TASKCOV[t]["variant"]); pl[t] = lab.get(tt, lab[t])
        q = Qstat(items, pl)
        if q[0] >= obs[0]: ge[0] += 1
        if q[1] >= obs[1]: ge[1] += 1
    return obs, [(ge[0] + 1) / (PERM + 1), (ge[1] + 1) / (PERM + 1)]


def group_rows(P, dim):
    lab = labels(dim); out = []
    for g in sorted(set(lab[t] for t, *_ in P)):
        sel = lambda t, a, b, g=g: lab[t] == g
        S = scen_stats(P, sel)
        n = sum(v[3] for v in S.values())
        r = boot_ci(S, ratio_stat); d = boot_ci(S, acc_stat); gm = boot_ci(S, gm_stat)
        sa = sum(v[0] for v in S.values())
        out.append({"group": g, "n": n, "scen": len(S), "ratio": r[:3], "acc_diff": d[:3], "geo_mean_ratio": gm[:3], "a1_bill_share": None, "sumB": sum(v[1] for v in S.values())})
    tot = sum(o["sumB"] for o in out)
    for o in out: o["a1_bill_share"] = o["sumB"] / tot; del o["sumB"]
    return out


if __name__ == "__main__":
    res = {}; rnd = random.Random(SEED); ncells = 0; ntests = 0
    for cn in CONTRASTS:
        P = pr(cn); res[cn] = {"n": len(P)}
        for dim in DIMS:
            rows = group_rows(P, dim); (qo, pv) = perm_test(P, dim, rnd)
            res[cn][dim] = {"groups": rows, "Q_ratio": qo[0], "Q_acc": qo[1], "p_ratio": pv[0], "p_acc": pv[1]}
            ncells += len(rows); ntests += 2
            print(cn, dim, "p_ratio=%.3f p_acc=%.3f" % tuple(pv), flush=True)
    res["_meta"] = {"cells": ncells, "omnibus_tests": ntests, "perm": PERM, "api_cut": API_CUT, "line_cut": LINE_CUT}
    # Benjamini-Hochberg over all omnibus p-values
    allp = [(res[cn][d]["p_" + k], cn, d, k) for cn in CONTRASTS for d in DIMS for k in ("ratio", "acc")]
    allp.sort(); m = len(allp); q = {}; prev = 1.0
    for i in range(m - 1, -1, -1):
        prev = min(prev, allp[i][0] * m / (i + 1)); q[(allp[i][1], allp[i][2], allp[i][3])] = prev
    for cn in CONTRASTS:
        for d in DIMS:
            for k in ("ratio", "acc"): res[cn][d]["q_" + k] = q[(cn, d, k)]
    json.dump(res, open(os.path.join(HERE, "subgroups.json"), "w"), indent=1)
    print("cells", ncells, "tests", ntests)
