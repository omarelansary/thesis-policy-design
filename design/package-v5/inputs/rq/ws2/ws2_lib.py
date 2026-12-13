"""WS2 shared helpers (offline; no model request; reads stored runs, the catalogue, train and dev ground truth for SCORING only).
Run analysis scripts as `python3 -I -B <script>` from any directory; they insert this folder into sys.path."""
import sys, os, json, math, random, collections, statistics, importlib.util
sys.dont_write_bytecode = True
PKG = "/home/omar/Documents/thesis-policy-design/design/package-v5"
WS2 = PKG + "/inputs/rq/ws2"
DATA = os.path.expanduser("~/r3-work/aw-root/data")
RUNS_SCADS = PKG + "/inputs/pilot/local/runs-scads"
RUNS_OR = PKG + "/inputs/pilot/local/runs"
sys.path.insert(0, PKG + "/tools"); sys.path.insert(0, WS2)


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m); return m


PE = _load("policy_exposure", PKG + "/tools/rq/policy_exposure.py")
import stagec_analysis as SA


def ids(sp): return [l.strip() for l in open(f"{DATA}/datasets/{sp}.txt") if l.strip()]


DEV, TRAIN = ids("dev"), ids("train")
is_core = PE.is_core
def scen(t): return t.split("_")[0]
def instr(t): return json.load(open(f"{DATA}/tasks/{t}/specs.json"))["instruction"]
def need(t): return {a.replace(".", "__") for a in json.load(open(f"{DATA}/tasks/{t}/ground_truth/required_apis.json")) if not is_core(a.replace(".", "__"))}


CAT = []
for a in sorted(os.listdir(DATA + "/api_docs/function_calling")):
    if a != "api_docs.json":
        for d in json.load(open(DATA + "/api_docs/function_calling/" + a)): CAT.append(d["function"])
CATLOG = [{"name": c["name"], "description": c["description"], "parameters": c["parameters"]} for c in CAT]


def rec_of(t): return {"id": t, "instruction": instr(t), "all_apis": json.load(open(f"{DATA}/tasks/{t}/ground_truth/required_apis.json")), "needed": sorted(need(t))}


RECS = {t: rec_of(t) for t in TRAIN + DEV}
def hist(tasks): return PE.history_from_records([RECS[t] for t in tasks])


def score_set(t, P):
    """(recall, declared, missed tools, over-declared tools, needed)"""
    N = need(t); return (len(N & P) / len(N), len(P), len(N - P), len(P - N), len(N))


CAPPRONE = {m: set(json.load(open(f"{PKG}/inputs/stagec/closure-{f}.json"))["cap_prone_tasks"]["tasks"]) for m, f in (("dsflash", "dsflash"), ("gptoss", "gptoss"))}
def capped(x): return str(x["rec"].get("terminated", "")) not in ("completed_called", "completed", "")
def loadall(mt): return {a: SA.load(mt, a, "c1") for a in ["a1", "a1s", "a1sp", "h", "x0", "k0", "ta"]}


def ideal_bill(rs, r=SA.R_REF):
    """bill with an ideal cache after request 1 (cached = previous prompt, rounded to 64): removes provider cache-hit drift between non-contemporaneous runs"""
    s = 0.0
    for i, x in enumerate(rs):
        c = (x["cached"] or 0) if i == 0 else min(x["prompt"], (rs[i - 1]["prompt"] // 64) * 64)
        s += x["prompt"] - c + r * c + SA.OUT_W * x["completion"]
    return s


def boot_ci(items, stat, B=2000, seed=11, key=lambda x: x["sc"]):
    """scenario-clustered bootstrap of stat(list of items)"""
    sc = collections.defaultdict(list)
    for it in items: sc[key(it)].append(it)
    cl = list(sc); rnd = random.Random(seed); v = []
    for _ in range(B):
        rr = [x for c in (rnd.choice(cl) for _ in cl) for x in sc[c]]
        try: v.append(stat(rr))
        except ZeroDivisionError: pass
    v.sort(); return v[int(.025 * len(v))], v[int(.975 * len(v)) - 1]


def variant_sets(task, answers, HALL):
    """per variant: set of declared tools for `task` (answers: stored predictor texts of the agent's own predictor, for model-based variants -> list of declared sets)"""
    ins = instr(task); out = {}
    def decl(var, par, txt=None):
        return set(PE.initial_exposure(ins, CATLOG, HALL, dict(variant=var, **par), (lambda p, txt=txt: txt) if txt is not None else None)["declare"])
    nm = {"core_m2": ("core", dict(core_m=2)), "hist_p0.4": ("hist", dict(trigger_p=0.4, nb_gamma=1.0)), "retrieve_k12": ("retrieve", dict(k=12)), "retrieve_k16": ("retrieve", dict(k=16)), "retrieve_k20": ("retrieve", dict(k=20))}
    for k, (var, par) in nm.items(): out[k] = [decl(var, par)]
    mb = {"model": ("model", {}), "model_plus_p0.5": ("model_plus", dict(trigger_p=0.5, nb_gamma=0.6, companion_conf=0.9)), "model_plus_p0.3": ("model_plus", dict(trigger_p=0.3, nb_gamma=1.0, companion_conf=0.7)),
          "model_plus_p0.2": ("model_plus", dict(trigger_p=0.2, nb_gamma=1.0, companion_conf=0.7)), "retrieve_plus_k4": ("retrieve_plus", dict(k=4))}
    for k, (var, par) in mb.items(): out[k] = [decl(var, par, txt) for txt in answers]
    out["model_core2"] = [decl("model", {}, txt) | decl("core", dict(core_m=2)) for txt in answers]
    out["oracle_A1S"] = [set(need(task))]
    out["none_A1"] = None
    return out


def pred_cost(rows, r, warm=True):
    pr = statistics.mean(x["prompt"] for x in rows); ca = statistics.mean((x["cached"] or 0) for x in rows) if warm else 0.0; co = statistics.mean(x["completion"] for x in rows)
    return pr - ca + r * ca + SA.OUT_W * co, {"prompt": round(pr), "cached": round(ca), "completion": round(co)}


