"""WS6 policy-internals, part 1b: calibrate the proxy gold on the TRAIN pilot runs, where the true required APIs exist (required_apis.json).
30 train tasks (10 scenarios) per model: seed recall against (i) the true non-core required APIs, (ii) the proxy gold built the same way as on held-out
(majority/any of the used sets of successful runs of the same task), so that the deflation caused by the proxy can be measured.
Run from design/package-v5:  python3 -I -B inputs/rq/ws6/policy-internals/train_calibration.py   (writes train_calibration.json)"""
import collections, glob, json, os, statistics as st, sys
sys.path.insert(0, os.path.join(os.getcwd(), "inputs/rq/ws6/policy-internals"))
import lib, gold

RUNS = "inputs/pilot/local/runs-rq-train"
cat = gold.catalogue()
DATA = gold.DATA
train = {}   # (prefix, arm, task) -> dict
for d in sorted(glob.glob(RUNS + "/*-c1*-p1-*")):
    base = os.path.basename(d)
    parts = base.split("-")          # scds, c1, pol_nocon, p1, c3
    prefix, arm = parts[0], parts[2]
    if not os.path.exists(d + "/evaluation.json"):
        continue
    ev = json.load(open(d + "/evaluation.json"))["individual"]
    events = collections.defaultdict(list)
    for l in open(d + "/events.jsonl"):
        e = json.loads(l); events[e["task"]].append(e)
    seeds = {}
    pj = d + "/trace/policy.jsonl"
    if os.path.exists(pj):
        for l in open(pj):
            r = json.loads(l)
            if r.get("kind") == "exposure" and r.get("task"):
                seeds[r["task"]] = set(r.get("declared") or [])
    for t, x in ev.items():
        used = {e["inner"] for e in events[t] if e["type"] == "call" and e["route"] == "run" and e["inner"] in cat and not lib.is_core(e["inner"])}
        train[(prefix, arm, t)] = {"success": bool(x["success"]), "used": used, "seeds": seeds.get(t)}
need = {}
for t in {k[2] for k in train}:
    ra = json.load(open(DATA + "tasks/%s/ground_truth/required_apis.json" % t))
    need[t] = {a.replace(".", "__") for a in ra if not lib.is_core(a.replace(".", "__"))}

OUT = {"n_runs": len(train)}
by = collections.defaultdict(list)
for k in train:
    by[(k[0], k[1])].append(k)
OUT["cells"] = {"%s/%s" % k: len(v) for k, v in by.items()}
tasks = sorted({k[2] for k in train})
succ = collections.defaultdict(list)
for k, v in train.items():
    if v["success"]:
        succ[k[2]].append(k)
proxy_any = {t: (set().union(*[train[k]["used"] for k in succ[t]]) if succ[t] else None) for t in tasks}
proxy_maj = {}
for t in tasks:
    ks = succ[t]
    if len(ks) >= 2:
        c = collections.Counter(n for k in ks for n in train[k]["used"])
        proxy_maj[t] = {n for n, v in c.items() if v >= len(ks) / 2}
    else:
        proxy_maj[t] = None
OUT["true_gold_size_mean"] = round(st.mean(len(need[t]) for t in tasks), 2)
OUT["proxy_any_size_mean"] = round(st.mean(len(proxy_any[t]) for t in tasks if proxy_any[t]), 2)
OUT["proxy_maj_size_mean"] = round(st.mean(len(proxy_maj[t]) for t in tasks if proxy_maj[t]), 2)
OUT["by_cell"] = {}
sc = lambda k: k[2].split("_")[0]
for key, ks in sorted(by.items()):
    ks = [k for k in ks if train[k]["seeds"]]
    if not ks:
        continue
    d = {"n": len(ks), "seeds_mean": round(st.mean(len(train[k]["seeds"]) for k in ks), 2)}
    for nm, G in (("true", need), ("proxy_maj", proxy_maj), ("proxy_any", proxy_any)):
        kk = [k for k in ks if G[k[2]]]
        d[nm + "_recall_micro"] = [round(x, 3) for x in lib.boot_stat(kk, sc, lambda s: sum(len(train[k]["seeds"] & G[k[2]]) for k in s) / sum(len(G[k[2]]) for k in s))] if kk else None
        d[nm + "_share_full"] = round(sum(1 for k in kk if G[k[2]] <= train[k]["seeds"]) / len(kk), 3) if kk else None
        d[nm + "_n"] = len(kk)
    out_ = [k for k in ks]
    d["precision_vs_true"] = round(sum(len(train[k]["seeds"] & need[k[2]]) for k in ks) / sum(len(train[k]["seeds"]) for k in ks), 3)
    d["own_use_vs_true: share of true needed that the run actually used"] = round(sum(len(train[k]["used"] & need[k[2]]) for k in ks) / sum(len(need[k[2]]) for k in ks), 3)
    OUT["by_cell"]["%s/%s" % key] = d
# how well does the proxy gold recover the true gold, on train? (success-based union / majority vs required_apis)
rec = []
for t in tasks:
    if proxy_any[t]:
        rec.append((len(proxy_any[t] & need[t]) / len(need[t]) if need[t] else 1.0, len(proxy_any[t] & need[t]) / len(proxy_any[t]) if proxy_any[t] else 0.0))
OUT["proxy_any_recovers_true: mean share of true needed that proxy_any contains / share of proxy_any that is truly needed"] = [round(st.mean(x[0] for x in rec), 3), round(st.mean(x[1] for x in rec), 3), len(rec)]
json.dump(OUT, open(os.path.join(lib.OUT, "train_calibration.json"), "w"), indent=1)
print(json.dumps(OUT, indent=1))

# metadata-sized top-k proxy (the same construction used on held-out) versus the true gold on train
topk = {}
for t in tasks:
    ks_ = succ[t]
    if len(ks_) < 2:
        topk[t] = None; continue
    c = collections.Counter(n for k in ks_ for n in train[k]["used"])
    md = json.load(open(DATA + "tasks/%s/ground_truth/metadata.json" % t))
    kk = max(1, md["num_apis"] - 3 - md["num_apps"])
    topk[t] = {n for n, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:kk]}
OUT["topk_proxy_vs_true"] = {}
for key, ks in sorted(by.items()):
    ks = [k for k in ks if train[k]["seeds"] and topk[k[2]]]
    if ks:
        OUT["topk_proxy_vs_true"]["%s/%s" % key] = {"n": len(ks), "recall_topk_proxy": round(sum(len(train[k]["seeds"] & topk[k[2]]) for k in ks) / sum(len(topk[k[2]]) for k in ks), 3),
                                                     "recall_true": round(sum(len(train[k]["seeds"] & need[k[2]]) for k in ks) / sum(len(need[k[2]]) for k in ks), 3),
                                                     "topk_gold_size": round(st.mean(len(topk[k[2]]) for k in ks), 2), "true_gold_size": round(st.mean(len(need[k[2]]) for k in ks), 2),
                                                     "overlap_topk_true": round(sum(len(topk[k[2]] & need[k[2]]) for k in ks) / sum(len(need[k[2]]) for k in ks), 3)}
json.dump(OUT, open(os.path.join(lib.OUT, "train_calibration.json"), "w"), indent=1)
print(json.dumps(OUT["topk_proxy_vs_true"], indent=1))
