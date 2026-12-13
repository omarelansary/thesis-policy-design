"""WS2 step 2: predictor variants scored offline against dev ground truth (required_apis; core tools excluded).  Offline.
Output: ws2/variants.json.  History is always built from train tasks only.
 (a) stored predictor answers (ps and h arms, five models; dev tasks only);
 (b) no-model retrieval (BM25 + history prior), (c) train-history priors (core, hist), (d) unions and operating points (model_plus, retrieve_plus);
 out-of-fold: retrieve/hist/core on train by leave-one-scenario-out (history excludes the task's scenario) and on dev (history = all train);
 unseen-app stress test: leave-app-out (history without the train tasks that need the app) scored on dev tasks that need that app."""
import sys; sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws2")
from ws2_lib import *
ROWS = json.load(open(WS2 + "/predictor-rows.json"))
HALL = hist(TRAIN)
sc_of = collections.defaultdict(list)
for t in TRAIN: sc_of[scen(t)].append(t)
HLOSO = {s: hist([u for u in TRAIN if scen(u) != s]) for s in sc_of}
mkey = lambda r: r["model"].split("/")[-1].lower() + "/" + r["arm"]


def agg(items):
    """items: (task, recall, declared, missed, over, needed); means per row, task-level miss rate, scenario-clustered CI of recall"""
    n = len(items)
    recs = [{"sc": scen(i[0]), "v": i[1]} for i in items]
    lo, hi = boot_ci(recs, lambda x: sum(r["v"] for r in x) / len(x), B=1000)
    return {"rows": n, "recall": round(sum(i[1] for i in items) / n, 3), "recall_ci95": [round(lo, 3), round(hi, 3)], "declared": round(sum(i[2] for i in items) / n, 2), "over": round(sum(i[4] for i in items) / n, 2),
            "missed_tools": round(sum(i[3] for i in items) / n, 3), "tasks_with_miss": round(sum(1 for i in items if i[3] > 0) / n, 3), "needed": round(sum(i[5] for i in items) / n, 2)}


def run_rule(tasks, histf, variant, params, answers=None):
    out = []
    for t in tasks:
        pred = (lambda prompt, txt=answers[t]: txt) if answers is not None else None
        r = PE.initial_exposure(instr(t), CATLOG, histf(t), dict(variant=variant, **params), pred)
        rc, dc, ms, ov, nd = score_set(t, set(r["declare"])); out.append((t, rc, dc, ms, ov, nd))
    return out


def run_rows(rows, variant, params):
    out = []
    for r in rows:
        t = r["task"]; txt = r["text"]
        res = PE.initial_exposure(instr(t), CATLOG, HALL, dict(variant=variant, **params), lambda prompt, txt=txt: txt)
        rc, dc, ms, ov, nd = score_set(t, set(res["declare"])); out.append((t, rc, dc, ms, ov, nd))
    return out


OUT = {"note": "development (designer-seen) evidence; history from train only; recall = needed non-core tools declared / needed non-core tools"}
# (a) stored predictors as run (== PE 'model')
groups = collections.defaultdict(list)
for r in ROWS: groups[mkey(r)].append(r)
OUT["a_stored_predictors"] = {k: agg(run_rows(v, "model", {})) for k, v in sorted(groups.items())}
# stored predictors: repeat-call variability (same model, arm, task predicted several times)
rep = collections.defaultdict(list)
for r in ROWS: rep[(mkey(r), r["task"])].append(tuple(sorted(x for x in r["asrun"] if not is_core(x))))
OUT["a_repeat_variability"] = {"groups_with_repeats": sum(1 for v in rep.values() if len(v) > 1), "groups_with_differing_answers": sum(1 for v in rep.values() if len(set(v)) > 1)}
# (d) unions on the stored answers
GRID = {"model_plus_p0.5_g0.6": ("model_plus", dict(trigger_p=0.5, nb_gamma=0.6, companion_conf=0.9)), "model_plus_p0.4": ("model_plus", dict(trigger_p=0.4, nb_gamma=1.0, companion_conf=0.8)),
        "model_plus_p0.3": ("model_plus", dict(trigger_p=0.3, nb_gamma=1.0, companion_conf=0.7)), "model_plus_p0.2": ("model_plus", dict(trigger_p=0.2, nb_gamma=1.0, companion_conf=0.7)),
        "model_plus_p0.2_nocomp": ("model_plus", dict(trigger_p=0.2, nb_gamma=1.0, companion_conf=1.1)),
        "retrieve_plus_k2": ("retrieve_plus", dict(k=2)), "retrieve_plus_k4": ("retrieve_plus", dict(k=4)), "retrieve_plus_k8": ("retrieve_plus", dict(k=8)),
        "model_core2": ("core+model", dict(core_m=2))}
OUT["d_unions_on_stored_answers"] = {}
for name, (var, par) in GRID.items():
    OUT["d_unions_on_stored_answers"][name] = {}
    for k, v in sorted(groups.items()):
        if var == "core+model":     # model answer united with the 2 most frequent train tools: implemented here from the module's pieces
            out = []
            for r in v:
                t = r["task"]; res = PE.initial_exposure(instr(t), CATLOG, HALL, dict(variant="model"), lambda p, txt=r["text"]: txt)["declare"]
                core = PE.initial_exposure(instr(t), CATLOG, HALL, dict(variant="core", **par))["declare"]
                rc, dc, ms, ov, nd = score_set(t, set(res) | set(core)); out.append((t, rc, dc, ms, ov, nd))
        else: out = run_rows(v, var, par)
        OUT["d_unions_on_stored_answers"][name][k] = agg(out)
# (b),(c): no-model variants, out of fold on train (leave-one-scenario-out) and on dev (history = all train)
NM = [("core_m1", "core", dict(core_m=1)), ("core_m2", "core", dict(core_m=2)), ("core_m3", "core", dict(core_m=3)), ("core_m5", "core", dict(core_m=5)),
      ("hist_p0.5_g1", "hist", dict(trigger_p=0.5, nb_gamma=1.0)), ("hist_p0.4_g1", "hist", dict(trigger_p=0.4, nb_gamma=1.0)), ("hist_p0.3_g1", "hist", dict(trigger_p=0.3, nb_gamma=1.0)), ("hist_p0.2_g1", "hist", dict(trigger_p=0.2, nb_gamma=1.0)),
      ("retrieve_k8", "retrieve", dict(k=8)), ("retrieve_k12", "retrieve", dict(k=12)), ("retrieve_k16", "retrieve", dict(k=16)), ("retrieve_k20", "retrieve", dict(k=20)),
      ("bm25_only_k12", "retrieve", dict(k=12, w_prior=0.0, w_nb=0.0)), ("bm25_only_k20", "retrieve", dict(k=20, w_prior=0.0, w_nb=0.0))]
OUT["bc_no_model"] = {}
for name, var, par in NM:
    OUT["bc_no_model"][name] = {"train_leave_one_scenario_out": agg(run_rule(TRAIN, lambda t: HLOSO[scen(t)], var, par)), "dev_history_from_train": agg(run_rule(DEV, lambda t: HALL, var, par))}
# unseen-app stress: history without train tasks that need the app; scored on dev tasks that need it
APPS = ["spotify", "venmo", "phone", "file_system", "simple_note"]
OUT["unseen_app_stress"] = {}
def app_of(t): return {n.split("__")[0] for n in need(t)}
for a in APPS:
    Ha = hist([t for t in TRAIN if a not in app_of(t)]); tasks = [t for t in DEV if a in app_of(t)]
    if not tasks: continue
    res = {"dev_tasks_needing_app": len(tasks), "train_tasks_kept": sum(1 for t in TRAIN if a not in app_of(t))}
    for name, var, par in (("retrieve_k16", "retrieve", dict(k=16)), ("bm25_only_k16", "retrieve", dict(k=16, w_prior=0.0, w_nb=0.0)), ("hist_p0.4_g1", "hist", dict(trigger_p=0.4, nb_gamma=1.0)), ("core_m2", "core", dict(core_m=2))):
        full = run_rule(tasks, lambda t: Ha, var, par)
        # recall of the app's own tools only
        own = []
        for t in tasks:
            r = PE.initial_exposure(instr(t), CATLOG, Ha, dict(variant=var, **par)); N = {n for n in need(t) if n.startswith(a + "__")}
            if N: own.append((t, len(N & set(r["declare"])) / len(N), 0, 0, 0, len(N)))
        res[name] = {"all_needed": agg(full), "app_tools_only_recall": round(sum(x[1] for x in own) / len(own), 3) if own else None}
    # model_plus on stored DS answers with the app-less history (do triggers/companions help or hurt when history has no knowledge of the app)
    rows = [r for r in ROWS if mkey(r) == "deepseek-v4.1-flash/h" and a in app_of(r["task"])]
    for name, var, par in (("model", "model", {}), ("model_plus_p0.3", "model_plus", dict(trigger_p=0.3, nb_gamma=1.0, companion_conf=0.7))):
        out = []
        for r in rows:
            t = r["task"]; rs = PE.initial_exposure(instr(t), CATLOG, Ha, dict(variant=var, **par), lambda p, txt=r["text"]: txt); out.append((t,) + score_set(t, set(rs["declare"])))
        res["DSh_" + name] = agg(out)
    OUT["unseen_app_stress"][a] = res
json.dump(OUT, open(WS2 + "/variants.json", "w"), indent=1)
def show(d): return "recall %.3f [%.3f,%.3f] declared %.2f over %.2f miss-tasks %.2f" % (d["recall"], d["recall_ci95"][0], d["recall_ci95"][1], d["declared"], d["over"], d["tasks_with_miss"])
for k, v in OUT["a_stored_predictors"].items(): print("A", k, v["rows"], show(v))
for name, d in OUT["bc_no_model"].items(): print("BC", name, "| trainLOSO", show(d["train_leave_one_scenario_out"]), "| dev", show(d["dev_history_from_train"]))
for name, d in OUT["d_unions_on_stored_answers"].items():
    for k in ("deepseek-v4.1-flash/h", "gpt-oss-120b/h"): print("D", name, k, show(d[k]))
print(json.dumps(OUT["unseen_app_stress"], indent=0)[:3500])
