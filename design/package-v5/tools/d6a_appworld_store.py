"""D6 agent, Phase D (second source): a task-keyed store learning as we go on AppWorld TRAIN and DEV (147 tasks; the test splits are NOT opened). Offline, no model.
Reporting only (the benchmark rule): required APIs come from ground truth and are used to score the store, never shown to an agent; aggregate numbers only, no task-wise output.
Order: 20 random orders of the 147 tasks (seeds 0..19); for each task the store holds only the tasks earlier in the order ('learning as we go'); results are averaged over orders.
Policies (m seeds, non-core APIs only; core = supervisor.* and *.login): nn1 (needed APIs of the nearest earlier task by TF-IDF of the instruction), nn3 (3 nearest, similarity-weighted votes),
user_freq (the same supervisor's earlier tasks, counts), global_freq (all earlier tasks, counts), rand1 (placebo: the APIs of one random earlier task), chance (m random APIs of the catalogue = every non-core API in train+dev needs).
Strata: tasks with at least one earlier scenario sibling (same template) vs none (cold). Cluster = scenario (49) for the bootstrap.
Run: python3 -I design/package-v5/tools/d6a_appworld_store.py [--selftest]   (APPWORLD_ROOT overrides ~/r3-work/aw-root)"""
import collections
import importlib.util
import json
import os
import pathlib
import random
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("base", HERE / "d6_atr_memory_policies.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ROOT = os.environ.get("APPWORLD_ROOT", os.path.expanduser("~/r3-work/aw-root")) + "/data/"
MS = (3, 5, 10)
core = lambda a: a.split(".", 1)[0] == "supervisor" or a.split(".", 1)[1] == "login"


def ranked(c, m):
    return [t for t, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:m]]


def offer(policy, hist, cur_vec, cur_user, m, rnd):
    """hist: list of (need set, vec, user) of earlier tasks"""
    if not hist:
        return []
    if policy == "nn1":
        i = max(range(len(hist)), key=lambda j: (base.cos(cur_vec, hist[j][1]), -j))
        return ranked(collections.Counter({t: 1 for t in hist[i][0]}), m)
    if policy == "nn3":
        sims = sorted(((base.cos(cur_vec, h[1]), j) for j, h in enumerate(hist)), reverse=True)[:3]
        c = collections.Counter()
        for s, j in sims:
            for t in hist[j][0]:
                c[t] += s
        return ranked(c, m)
    if policy == "user_freq":
        c = collections.Counter(t for h in hist if h[2] == cur_user for t in h[0])
        return ranked(c, m)
    if policy == "global_freq":
        return ranked(collections.Counter(t for h in hist for t in h[0]), m)
    if policy == "rand1":
        return ranked(collections.Counter({t: 1 for t in rnd.choice(hist)[0]}), m)
    raise ValueError(policy)


POL = ("nn1", "nn3", "user_freq", "global_freq", "rand1")


def load():
    need, text, user, scen = {}, {}, {}, {}
    for split in ("train", "dev"):
        for t in open(f"{ROOT}datasets/{split}.txt").read().split():
            sp = json.load(open(f"{ROOT}tasks/{t}/specs.json"))
            need[t] = {a for a in json.load(open(f"{ROOT}tasks/{t}/ground_truth/required_apis.json")) if not core(a)}
            text[t], user[t], scen[t] = sp["instruction"], sp["supervisor"]["email"], t.split("_")[0]
    return need, text, user, scen


def run(orders=20):
    need, text, user, scen = load()
    T = sorted(need)
    tf = base.Tfidf([text[t] for t in T])
    vec = {t: tf.vec(text[t]) for t in T}
    cat = sorted({a for t in T for a in need[t]})
    rows = collections.defaultdict(list)
    for o in range(orders):
        rnd = random.Random(o)
        order = T[:]
        rnd.shuffle(order)
        for i, t in enumerate(order):
            earlier = order[:i]
            hist = [(need[x], vec[x], user[x]) for x in earlier]
            stratum = "sibling" if any(scen[x] == scen[t] for x in earlier) else "cold"
            g = need[t]
            if not g:
                continue
            for m in MS:
                ch = min(1.0, m / len(cat))
                rows[(m, "chance", stratum)].append((scen[t], ch, ch * len(g) / m, ch * 0 + (1.0 if False else 0.0), 0.0))
                for p in POL:
                    off = offer(p, hist, vec[t], user[t], m, rnd)
                    hit = len(g & set(off))
                    rows[(m, p, stratum)].append((scen[t], hit / len(g), hit / m, hit / len(off) if off else 0.0, float(len(off))))
    return rows, len(T), len(cat), {s: sum(1 for k in rows if k[2] == s) for s in ("sibling", "cold")}


def boot(rows, idx, B=2000, seed=1):
    by = collections.defaultdict(list)
    for r in rows:
        by[r[0]].append(r[idx])
    keys = sorted(by)
    rnd = random.Random(seed)
    ms = []
    for _ in range(B):
        xs = [x for k in (rnd.choice(keys) for _ in keys) for x in by[k]]
        ms.append(sum(xs) / len(xs))
    ms.sort()
    allx = [x for k in keys for x in by[k]]
    return sum(allx) / len(allx), ms[int(0.025 * B)], ms[int(0.975 * B)]


def selftest():
    h = [({"a", "b"}, {"x": 1.0}, "u1"), ({"b"}, {"y": 1.0}, "u2"), ({"b", "c"}, {"x": 0.5}, "u1")]
    assert offer("nn1", h, {"x": 1.0}, "u9", 2, None) == ["a", "b"]
    assert offer("user_freq", h, {}, "u1", 1, None) == ["b"]
    assert offer("global_freq", h, {}, "u9", 1, None) == ["b"]
    assert offer("nn1", [], {}, "u", 3, None) == []
    assert core("supervisor.show_profile") and core("spotify.login") and not core("spotify.show_song")
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv:
        sys.exit(0)
    rows, n, ncat, _ = run()
    print(f"AppWorld train+dev: {n} tasks, catalogue of non-core APIs in their needs: {ncat}; 20 random orders; cluster = scenario (49); non-core APIs only")
    for stratum in ("sibling", "cold"):
        k = len(rows[(3, "nn1", stratum)])
        print(f"\n== stratum: {stratum} (task-order pairs: {k}; {k / (n * 20):.2f} of all)")
        for lab, idx in (("coverage of needed APIs", 1), ("seed precision h = needed offered / m", 2), ("precision per API offered", 3), ("mean number offered", 4)):
            print(f"-- {lab}")
            print(f"{'policy':12s}" + "".join(f"{'m=' + str(m):>26}" for m in MS))
            for p in ("chance",) + POL:
                if idx in (3, 4) and p == "chance":
                    continue
                print(f"{p:12s}" + "".join("%26s" % ("%.3f (%.3f to %.3f)" % boot(rows[(m, p, stratum)], idx)) for m in MS))
