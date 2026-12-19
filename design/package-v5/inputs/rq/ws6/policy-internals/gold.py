"""Proxy gold sets and per-run used-tool sets (shared by exposure.py and selection.py).
used(run) = inner names of executed calls (route 'run': direct calls plus tools__call inner names), non-core, in the AppWorld catalogue.
called_names in taskpasses.jsonl holds only the OUTER names (tools__call hides the inner tool), so it cannot be used for this.
Gold variants (all proxies; the test_challenge ground truth has no required_apis.json):
  any  : union of used sets over all successful runs of the task (any model, any arm)   -> liberal, includes exploration, recall biased low
  a1   : union over successful A1 runs of the task (seed-free arm)                      -> not influenced by declared seeds
  maj  : tools used in at least half of the successful runs (needs >= 2 successes)      -> closest to 'needed'
  own  : the run's own used set (successful or not)                                      -> what this agent actually wanted"""
import glob, json, collections, os
import lib

DATA = "inputs/pilot/local/runs-rq-heldout/scds-c1-pol-p1-c1-r2/data/"
TRAIN_ONLY_APPS = None


def catalogue():
    cat = set()
    for f in glob.glob(DATA + "api_docs/function_calling/*.json"):
        for x in json.load(open(f)):
            cat.add(x["function"]["name"])
    return cat


def build():
    rows, tp = lib.load_tp()
    tr = lib.build_traj()
    cat = catalogue()
    U, A = {}, {}
    for r in rows:
        k = (r["model"], r["arm"], r["task"])
        ev = tr[k]["events"]
        U[k] = {e["inner"] for e in ev if e["type"] == "call" and e["route"] == "run" and e["inner"] in cat and not lib.is_core(e["inner"])}
        A[k] = collections.Counter(e["name"] for e in ev if e["type"] == "call" and e["route"] == "text" and e["name"] not in lib.HELPERS)
    tasks = sorted({r["task"] for r in rows})
    succ = collections.defaultdict(list)
    for r in rows:
        if r["success"]:
            succ[r["task"]].append((r["model"], r["arm"], r["task"]))
    G = {"any": {}, "a1": {}, "maj": {}}
    for t in tasks:
        ks = succ[t]
        G["any"][t] = set().union(*[U[k] for k in ks]) if ks else None
        a = [k for k in ks if k[1] == "a1"]
        G["a1"][t] = set().union(*[U[k] for k in a]) if a else None
        if len(ks) >= 2:
            c = collections.Counter(n for k in ks for n in U[k])
            G["maj"][t] = {n for n, v in c.items() if v >= len(ks) / 2}
        else:
            G["maj"][t] = None
    return rows, tp, tr, cat, U, A, G, tasks


def app_of(n):
    return n.split("__")[0]


def train_apps():
    """apps whose non-core tools some train task needs (required_apis.json of the 90 train tasks; the data root is reached through a run folder's data link)."""
    ids = [l.strip() for l in open(DATA + "datasets/train.txt") if l.strip()]
    need = collections.Counter()
    tools = collections.Counter()
    for t in ids:
        ra = json.load(open(DATA + "tasks/%s/ground_truth/required_apis.json" % t))
        for a in ra:
            n = a.replace(".", "__")
            if not lib.is_core(n):
                need[app_of(n)] += 1
                tools[n] += 1
    return need, tools, ids
