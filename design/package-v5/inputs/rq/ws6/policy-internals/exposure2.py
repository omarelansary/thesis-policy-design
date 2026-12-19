"""WS6 policy-internals, part 1c: why held-out seed recall is lower than on train/dev, and what a no-model retrieval would have declared.
(a) recall (majority proxy gold) by gt_num_apps and by gold size, held-out versus train pilot;
(b) offline replay of the repo's no-model exposure rules (policy_exposure.py: retrieve = BM25 + train-history prior; hist; core) on the held-out instructions,
    scored against the same proxy gold, at the predictor's own declared-set size per task, and the union predictor + 5 retrieved tools.
Imports tools/rq/policy_exposure.py read-only; no model request.
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/exposure2.py   (writes exposure2.json)"""
import collections, glob, json, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
sys.path.insert(0, os.path.join(os.getcwd(), "tools/rq"))
import lib, gold
import policy_exposure as PE

rows, tp, tr, cat, U, A, G, tasks = gold.build()
sc = lambda k: k[2].split("_")[0]
EXP = [("deepseek", "pol"), ("deepseek", "pol_nocon"), ("gptoss", "pol"), ("glm", "pol")]
seeds = lambda k: set(tp[k]["seeds"] or [])
OUT = {}


def keys_of(m, a):
    return sorted(k for k in tp if k[0] == m and k[1] == a)


# (a) recall by gt_num_apps and by gold size
a = {}
for m, arm in EXP:
    ks = [k for k in keys_of(m, arm) if G["maj"][k[2]]]
    for lab, f in (("1 app", lambda k: tp[k]["gt_num_apps"] == 1), ("2 apps", lambda k: tp[k]["gt_num_apps"] == 2), ("3+ apps", lambda k: tp[k]["gt_num_apps"] >= 3),
                   ("gold<=3", lambda k: len(G["maj"][k[2]]) <= 3), ("gold 4-6", lambda k: 4 <= len(G["maj"][k[2]]) <= 6), ("gold 7+", lambda k: len(G["maj"][k[2]]) >= 7)):
        kk = [k for k in ks if f(k)]
        if len(kk) < 8:
            continue
        a["%s/%s/%s" % (m, arm, lab)] = {"n": len(kk), "recall_micro": [round(x, 3) for x in lib.boot_stat(kk, sc, lambda s: sum(len(seeds(k) & G["maj"][k[2]]) for k in s) / sum(len(G["maj"][k[2]]) for k in s))],
                                         "share_full": round(sum(1 for k in kk if G["maj"][k[2]] <= seeds(k)) / len(kk), 3)}
OUT["a_recall_by_apps_and_gold_size"] = a
tn = collections.Counter(tp[(m, "a1", t)]["gt_num_apps"] for (m, aa, t) in tp if m == "deepseek" and aa == "a1")
OUT["heldout_gt_num_apps_distribution"] = dict(sorted(tn.items()))
ids = [l.strip() for l in open(gold.DATA + "datasets/train.txt") if l.strip()]
trn = collections.Counter(); gs = []
for t in ids:
    md = json.load(open(gold.DATA + "tasks/%s/ground_truth/metadata.json" % t)); trn[md["num_apps"]] += 1
    ra = json.load(open(gold.DATA + "tasks/%s/ground_truth/required_apis.json" % t)); gs.append(len([x for x in ra if not lib.is_core(x.replace(".", "__"))]))
OUT["train_num_apps_distribution"] = dict(sorted(trn.items()))
OUT["train_true_gold_size_mean"] = round(st.mean(gs), 2)
OUT["heldout_maj_gold_size_mean"] = round(st.mean(len(g) for g in G["maj"].values() if g), 2)
OUT["heldout_expected_gold_size_from_metadata(num_apis-3-num_apps)"] = round(st.mean(tp[("deepseek", "a1", t)]["gt_num_apis"] - 3 - tp[("deepseek", "a1", t)]["gt_num_apps"] for (m, aa, t) in tp if m == "deepseek" and aa == "a1"), 2)

# (b) no-model rules
catalogue = []
for f in sorted(glob.glob(gold.DATA + "api_docs/function_calling/*.json")):
    catalogue += json.load(open(f))
hist = PE.build_history(gold.DATA.rstrip("/"))
instr = {t: next(tp[k]["instruction"] for k in tp if k[2] == t) for t in tasks}
cands = {}
for t in tasks:
    r = {}
    r["retrieve14"] = set(PE.initial_exposure(instr[t], catalogue, hist, {"variant": "retrieve", "k": 14})["declare"])
    r["hist"] = set(PE.initial_exposure(instr[t], catalogue, hist, {"variant": "hist"})["declare"])
    r["core2"] = set(PE.initial_exposure(instr[t], catalogue, hist, {"variant": "core"})["declare"])
    r["retrieve_rank"] = PE.initial_exposure(instr[t], catalogue, hist, {"variant": "retrieve", "k": 60})["declare"]
    cands[t] = r
b = {}
for m, arm in EXP:
    ks = [k for k in keys_of(m, arm) if G["maj"][k[2]]]
    def rec(sub, f):
        return sum(len(f(k) & G["maj"][k[2]]) for k in sub) / sum(len(G["maj"][k[2]]) for k in sub)
    fs = {"predictor_seeds": lambda k: seeds(k),
          "retrieve_top14": lambda k: cands[k[2]]["retrieve14"],
          "retrieve_top_k=|seeds|": lambda k: set(cands[k[2]]["retrieve_rank"][:max(1, len(seeds(k)))]),
          "hist_rule": lambda k: cands[k[2]]["hist"],
          "predictor_union_retrieve_top5": lambda k: seeds(k) | set(cands[k[2]]["retrieve_rank"][:5]),
          "predictor_union_retrieve_top14": lambda k: seeds(k) | cands[k[2]]["retrieve14"]}
    d = {}
    for nm, f in fs.items():
        d[nm] = {"recall_micro": [round(x, 3) for x in lib.boot_stat(ks, sc, lambda s, f=f: rec(s, f))], "mean_size": round(st.mean(len(f(k)) for k in ks), 1),
                 "share_full": round(sum(1 for k in ks if G["maj"][k[2]] <= f(k)) / len(ks), 3)}
    b["%s/%s" % (m, arm)] = d
OUT["b_no_model_rules_on_heldout"] = b

# (c) metadata-sized gold: per task the k most used tools among successful runs, k = gt_num_apis - 3 - gt_num_apps (what the reference solution needs, approximately)
succ_runs = collections.defaultdict(list)
for k, r in tp.items():
    if r["success"]:
        succ_runs[k[2]].append(k)
topk = {}
for t in tasks:
    ks_ = succ_runs[t]
    if len(ks_) < 2:
        topk[t] = None; continue
    c = collections.Counter(n for k in ks_ for n in U[k])
    r0 = next(tp[k] for k in tp if k[2] == t)
    kk = max(1, r0["gt_num_apis"] - 3 - r0["gt_num_apps"])
    topk[t] = {n for n, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:kk]}
cc = {}
for m, arm in EXP:
    ks = [k for k in keys_of(m, arm) if topk[k[2]]]
    cc["%s/%s" % (m, arm)] = {"n": len(ks), "gold_size_mean": round(st.mean(len(topk[k[2]]) for k in ks), 2),
                             "recall_micro": [round(x, 3) for x in lib.boot_stat(ks, sc, lambda s: sum(len(seeds(k) & topk[k[2]]) for k in s) / sum(len(topk[k[2]]) for k in s))],
                             "share_full": round(sum(1 for k in ks if topk[k[2]] <= seeds(k)) / len(ks), 3)}
OUT["c_metadata_sized_topk_gold_heldout"] = cc
json.dump(OUT, open(os.path.join(lib.OUT, "exposure2.json"), "w"), indent=1)
print(json.dumps(OUT, indent=1))
