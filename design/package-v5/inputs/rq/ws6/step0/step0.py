"""WS6 step 0 (2026-12-19, INT-T-162 follow-up): offline predictions for the two proposed arms, before any model request.
A. Static exposure: recall of fixed tool lists (train top-k, held-out oracle top-k) and of no-model BM25 retrieval at k = 9, against the proxy gold
   sets of policy-internals (maj; top-k of reference size), next to the predictor's seeds.
B. GLM: success of the policy arm by seed recall (does GLM need the needed tools declared, or does any declared list rescue it?).
C. Cheaper predictor: pol/A1 bill with the predictor's cost as run, without its reasoning tokens, and without it (behaviour held fixed).
D. Static arm bill on the design models: a proportional projection from H's predictor-free saving (assumption stated in the output).
No model request. Run from design/package-v5:  python3 -I -B inputs/rq/ws6/step0/step0.py   (writes step0.json next to it)"""
import collections, glob, json, os, random, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
sys.path.insert(0, os.path.join(os.getcwd(), "tools/rq"))
import lib, gold
import policy_exposure as PE

OUT = os.path.join(os.getcwd(), "inputs/rq/ws6/step0/step0.json")
R, W = lib.R, lib.W
res = {}

rows, tp, tr, cat, U, A, G, tasks = gold.build()
succ = collections.defaultdict(list)
for r in rows:
    if r["success"]:
        succ[r["task"]].append((r["model"], r["arm"], r["task"]))
# top-k gold (reference-solution size), as in policy-internals
meta = {r["task"]: r for r in rows}
G["topk"] = {}
for t in tasks:
    ks = succ[t]
    m = meta[t]
    k = (m.get("gt_num_apis") or 0) - 3 - (m.get("gt_num_apps") or 0)
    if not ks or k <= 0:
        G["topk"][t] = None
        continue
    c = collections.Counter(n for kk in ks for n in U[kk])
    G["topk"][t] = {n for n, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:k]}


def recall(decl_of, gname, tasks_=None):
    hit = tot = full = n = 0
    for t in (tasks_ or tasks):
        g = G[gname].get(t)
        if not g:
            continue
        d = decl_of(t)
        h = len(g & d)
        hit += h; tot += len(g); n += 1; full += (h == len(g))
    return {"recall": round(hit / tot, 3) if tot else None, "full_recall_share": round(full / n, 3) if n else None, "n_tasks": n}


# ---- A. fixed lists and retrieval
need_apps, train_tools, train_ids = gold.train_apps()
train_top = [n for n, _ in sorted(train_tools.items(), key=lambda x: (-x[1], x[0]))]
heldout_freq = collections.Counter(n for t in tasks if G["maj"].get(t) for n in G["maj"][t])
oracle_top = [n for n, _ in sorted(heldout_freq.items(), key=lambda x: (-x[1], x[0]))]

catalogue = []
for f in sorted(glob.glob(gold.DATA + "api_docs/function_calling/*.json")):
    catalogue += json.load(open(f))
hist = PE.build_history(gold.DATA)
instr = {r["task"]: r["instruction"] for r in rows}
bm25 = {}
for t in tasks:
    out = PE.initial_exposure(instr[t], catalogue, hist, {"variant": "retrieve", "k": 9})
    bm25[t] = set(out["declare"])

seeds_ds = {t: set(tp[("deepseek", "pol", t)]["seeds"] or []) for t in tasks if ("deepseek", "pol", t) in tp}
A_ = {"note": "micro recall of non-core needed tools; gold = proxy (maj: used in >= half of successful runs; topk: reference-solution size). "
              "oracle lists are built from the held-out gold itself (in-sample upper bound for ANY fixed list), not deployable."}
for gname in ("maj", "topk"):
    d = {}
    for k in (9, 14, 20, 30):
        d["train_top%d" % k] = recall(lambda t, k=k: set(train_top[:k]), gname)
        d["oracle_static_top%d" % k] = recall(lambda t, k=k: set(oracle_top[:k]), gname)
    d["bm25_retrieve_k9"] = recall(lambda t: bm25[t], gname)
    d["predictor_seeds_deepseek_pol"] = recall(lambda t: seeds_ds.get(t, set()), gname, [t for t in tasks if t in seeds_ds])
    A_[gname] = d
A_["train_top9_list"] = train_top[:9]
A_["oracle_top9_list"] = oracle_top[:9]
A_["train_apps"] = sorted(need_apps)
A_["heldout_gold_apps"] = sorted({gold.app_of(n) for n in heldout_freq})
res["A_static_coverage"] = A_

# ---- B. GLM: policy success by seed recall (maj gold)
def bucket(x):
    return "0" if x == 0 else ("<0.5" if x < 0.5 else ("<1" if x < 1 else "1"))
B_ = {}
for m in ("glm", "gptoss", "deepseek"):
    acc = collections.defaultdict(lambda: [0, 0])
    for t in tasks:
        k = (m, "pol", t)
        g = G["maj"].get(t)
        if k not in tp or not g:
            continue
        s = set(tp[k]["seeds"] or [])
        b = bucket(len(g & s) / len(g))
        acc[b][0] += 1; acc[b][1] += bool(tp[k]["success"])
    a1 = [bool(tp[(m, "a1", t)]["success"]) for t in tasks if (m, "a1", t) in tp and G["maj"].get(t)]
    B_[m] = {"pol_by_seed_recall": {b: {"n": v[0], "success": round(v[1] / v[0], 3)} for b, v in sorted(acc.items())},
             "a1_success_same_tasks": round(sum(a1) / len(a1), 3), "note": "frozen grading; maj gold exists only for tasks with >= 2 successes (selection toward easier tasks)"}
res["B_success_by_recall"] = B_

# ---- C. predictor cost projections (all task-passes per arm, as the frozen ratio of sums)
calls = lib.load_calls()


def scen(t):
    return t.split("_")[0]


# per-task bills from taskpasses.jsonl (first folder per task, as the frozen analysis); calls.jsonl also holds rerun folders' requests,
# so it is used only for the predictor's reasoning tokens per task (mean over that task's predictor calls when a rerun repeated it).
pred_reason = collections.defaultdict(list)
for (mm, aa, t), cs in calls.items():
    for c in cs:
        if c.get("n_tools") == 0 and c.get("status") != "Stop":
            pred_reason[(mm, aa, t)].append(c.get("reasoning") or 0)


def arm_tot(m, a, mode, other="a1"):
    """per-scenario bill sums over the tasks present in BOTH arm a and arm `other` (matched tasks, as the frozen contrast)."""
    have = {r["task"] for r in rows if r["model"] == m and r["arm"] == other}
    tot = collections.defaultdict(float)
    for r in rows:
        if r["model"] != m or r["arm"] != a or r["task"] not in have:
            continue
        b = r["bill"] or 0.0
        pb = r.get("pred_bill") or 0.0
        if mode == "nopred":
            b -= pb
        elif mode == "noreason" and pb:
            pr = pred_reason.get((m, a, r["task"])) or [0]
            b -= W * (sum(pr) / len(pr)) * (r.get("pred_n") or 1)
        tot[scen(r["task"])] += b
    return tot


def boot(num, den, B=2000, seed=20261213):
    ks = sorted(set(num) & set(den))
    pt = sum(num[k] for k in ks) / sum(den[k] for k in ks)
    rnd = random.Random(seed)
    v = []
    for _ in range(B):
        s = [ks[rnd.randrange(len(ks))] for _ in ks]
        v.append(sum(num[k] for k in s) / sum(den[k] for k in s))
    v.sort()
    return [round(pt, 3), round(v[int(0.025 * B)], 3), round(v[int(0.975 * B) - 1], 3)]


C_ = {}
pred_stats = {}
for m in ("deepseek", "gptoss", "glm"):
    C_[m] = {mode: boot(arm_tot(m, "pol", mode), arm_tot(m, "a1", "asrun", "pol")) for mode in ("asrun", "noreason", "nopred")}
    if m == "deepseek":
        C_[m]["H_asrun"] = boot(arm_tot(m, "pol_nocon", "asrun"), arm_tot(m, "a1", "asrun", "pol_nocon"))
        C_[m]["H_nopred"] = boot(arm_tot(m, "pol_nocon", "nopred"), arm_tot(m, "a1", "asrun", "pol_nocon"))
        C_[m]["H_noreason"] = boot(arm_tot(m, "pol_nocon", "noreason"), arm_tot(m, "a1", "asrun", "pol_nocon"))
    pc = [c for (mm, aa, t), cs in calls.items() if mm == m and aa == "pol" for c in cs if c.get("n_tools") == 0 and c.get("status") != "Stop"]
    pred_stats[m] = {"n": len(pc), "mean_prompt": round(sum(c["prompt"] or 0 for c in pc) / len(pc)), "mean_cached": round(sum(c["cached"] or 0 for c in pc) / len(pc)),
                     "mean_completion": round(sum(c["completion"] or 0 for c in pc) / len(pc)), "mean_reasoning": round(sum(c["reasoning"] or 0 for c in pc) / len(pc))}
C_["predictor_call_tokens"] = pred_stats
C_["note"] = ("pol/A1 bill ratio [point, 2.5%, 97.5%], scenario bootstrap B=2000 seed 20261213, tasks present in both arms (frozen grading set); behaviour held fixed "
              "(a cheaper predictor with different seeds would change behaviour; this is arithmetic, not a measurement). "
              "noreason = predictor output minus its reasoning tokens; nopred = predictor call removed.")
res["C_predictor_projection"] = C_

# ---- D. static arm, proportional projection (DeepSeek)
rh = res["A_static_coverage"]["maj"]["predictor_seeds_deepseek_pol"]["recall"]
D_ = {"assumption": "the static arm keeps the share of H's predictor-free saving that equals its recall relative to H's seeds (saving proportional to covered needed tools); "
                    "the cost of the larger tool list and of the colder cache is ignored (both raise the bill), so these are optimistic for the static arm."}
hn = C_["deepseek"]["H_nopred"][0]
for name in ("train_top9", "oracle_static_top9", "bm25_retrieve_k9"):
    rs = res["A_static_coverage"]["maj"][name]["recall"]
    D_[name] = {"recall_ratio_to_seeds": round(rs / rh, 3), "projected_static_over_A1": round(1 - (1 - hn) * rs / rh, 3)}
D_["H_nopred_over_A1"] = hn
res["D_static_bill_projection_deepseek"] = D_

json.dump(res, open(OUT, "w"), indent=1)
print(json.dumps(res, indent=1))
