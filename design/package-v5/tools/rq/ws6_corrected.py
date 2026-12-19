"""WS6: primary contrasts with two measurement corrections (offline). (1) the 33 task-passes graded offline by ws6_rescore.py replace the
'no evaluation record = failure' default; (2) E7 recomputed with place_order attempts by any route (events.jsonl). Bill unaffected by (1).
python3 -I tools/rq/ws6_corrected.py  -> inputs/rq/ws6/data/corrected-contrasts.json"""
import collections, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eval_analyze as EA
RUNS = "inputs/pilot/local/runs-rq-heldout"; B, SEED = 2000, 20261213
resc = {}
for o in json.load(open("inputs/rq/ws6/data/rescore.json")):
    for t, v in o["graded"].items(): resc[(o["folder"], t)] = v["success"]
rows = [json.loads(l) for l in open("inputs/rq/ws6/data/taskpasses.jsonl")]
folder = {(r["prefix"], r["arm"], r["task"], r["model"]): r["folder"] for r in rows}
po = collections.defaultdict(bool)
for f in {r["folder"] for r in rows}:
    for l in open(f + "/events.jsonl"):
        e = json.loads(l)
        if e.get("type") == "call" and ("place_order" in str(e.get("name")) or "place_order" in str(e.get("inner"))): po[(f, e["task"])] = True
lab = {"scds-c1": {"a1": "a1", "pol_nocon": "pol_nocon", "pol": "pol"}, "scgp-c1": {"a1": "a1", "pol": "pol"}, "scgl-c1": {"a1": "a1", "pol": "pol"}}
mdl = {"scds-c1": "deepseek", "scgp-c1": "gptoss", "scgl-c1": "glm"}
def arm(prefix, a):
    X = EA.load_arm(RUNS, prefix, a, (1,)); n = 0
    for (p, t), x in X.items():
        f = folder[(prefix, a, t, mdl[prefix])]
        if (f, t) in resc: x["success"] = resc[(f, t)]; n += 1
        x["po_any"] = po[(f, t)]
    return X, n
out = {}
for prefix, pairs in {"scds-c1": [("pol", "a1"), ("pol", "pol_nocon"), ("pol_nocon", "a1")], "scgp-c1": [("pol", "a1")], "scgl-c1": [("pol", "a1")]}.items():
    arms = {a: arm(prefix, a) for a in lab[prefix]}
    for a, b in pairs:
        A, B_ = arms[a][0], arms[b][0]; keys = sorted(set(A) & set(B_))
        noPO = [k for k in keys if not A[k]["po_any"] and not B_[k]["po_any"]]; PO = [k for k in keys if A[k]["po_any"] or B_[k]["po_any"]]
        r = {"regraded_in_A": arms[a][1], "regraded_in_B": arms[b][1],
             "bill": EA.ratio_ci(A, B_, EA.bill, keys, B, SEED), "acc": EA.acc_diff(A, B_, keys, B, SEED),
             "E7_anyroute_excl": {"bill": EA.ratio_ci(A, B_, EA.bill, noPO, B, SEED), "acc": EA.acc_diff(A, B_, noPO, B, SEED)},
             "placeorder_tasks_only": {"bill": EA.ratio_ci(A, B_, EA.bill, PO, B, SEED), "acc": EA.acc_diff(A, B_, PO, B, SEED)}}
        out[f"{mdl[prefix]} {a}/{b}"] = r
        s = lambda d: f"{d['ratio']} {d['boot95']} n={d['n_task_passes']}"; t = lambda d: f"{d['diff']:+.3f} {d['boot95']} ({d['acc_A']} vs {d['acc_B']})"
        print(f"{mdl[prefix]} {a}/{b}: bill {s(r['bill'])}; acc {t(r['acc'])}; E7-any excl: {s(r['E7_anyroute_excl']['bill'])}, acc {t(r['E7_anyroute_excl']['acc'])}; PO only {s(r['placeorder_tasks_only']['bill'])}")
json.dump(out, open("inputs/rq/ws6/data/corrected-contrasts.json", "w"), indent=1)
