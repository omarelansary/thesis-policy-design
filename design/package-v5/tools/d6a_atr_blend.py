"""D6 agent, Phase D: blend of the user's own domain store and the pooled domain store on ATRBench (V5-R15 'own first, pooling later' as a weight, no hard switch). Offline, no model.
score(tool) = a * (share of the persona's own same-domain sessions that used it) + (1 - a) * (share of other personas' same-domain sessions that used it); a = 0 pooled only, a = 1 own only.
Non-core seeds (the 5 most used tools are core), m = 3, 5; test sessions (T) and prequential learning sessions (L) exactly as in d6a_atr_store.py (same helpers). Cluster = persona; 2,000 resamples.
Run: python3 -I design/package-v5/tools/d6a_atr_blend.py"""
import collections
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("store", os.path.join(HERE, "d6a_atr_store.py"))
store = importlib.util.module_from_spec(spec)
spec.loader.exec_module(store)
base = store.base
AS = (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0)
MS = (3, 5)


def shares(sessions, dom, core):
    ds = [s for s in sessions if s.dom == dom]
    c = collections.Counter(t for s in ds for t in set(s.gold) if t not in core)
    n = len(ds)
    return {t: v / n for t, v in c.items()} if n else {}, n


def blend(own, pool, dom, core, a, m):
    so, no = shares(own, dom, core)
    sp, npool = shares(pool, dom, core)
    if no == 0:
        a = 0.0
    if npool == 0:
        a = 1.0
    sc = collections.Counter()
    for t, v in so.items():
        sc[t] += a * v
    for t, v in sp.items():
        sc[t] += (1 - a) * v
    return store.ranked(sc, core, m)


def run():
    eps, tf, dom, core = store.load()
    res = collections.defaultdict(list)
    for e in eps:
        pid = e["persona_id"]
        S = [store.Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i) for i, s in enumerate(e["learning_sessions"])]
        others = [[store.Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i) for i, s in enumerate(f["learning_sessions"])] for f in eps if f["persona_id"] != pid]
        pool_all = [x for o in others for x in o]
        for t in e["test_sessions"]:
            g = {t["labels"]["task_success"]["required_actions"][0]["tool"]} - core
            if not g:
                continue
            for a in AS:
                for m in MS:
                    res[("T", a, m)].append((pid,) + store.score(blend(S, pool_all, t["domain"], core, a, m), g, m))
        for i in range(1, len(S)):
            g = S[i].gold - core
            if not g:
                continue
            pool = [x for o in others for x in o[:i]]
            for a in AS:
                for m in MS:
                    res[("L", a, m)].append((pid,) + store.score(blend(S[:i], pool, S[i].dom, core, a, m), g, m))
    return res


if __name__ == "__main__":
    assert blend([store.Sess({"x"}, "d", {}, 0)], [], "d", set(), 0.5, 1) == ["x"]
    print("selftest ok")
    if "--selftest" in sys.argv:
        sys.exit(0)
    res = run()
    for part, lab in (("T", "test sessions (one scored tool)"), ("L", "prequential learning sessions")):
        print(f"\n{lab}: coverage (h = seed precision) by weight a on the own store; non-core seeds")
        print(f"{'a':>5} " + "".join(f"{'m=' + str(m) + ' coverage':>28}{'h':>8}" for m in MS))
        for a in AS:
            print(f"{a:>5} " + "".join(f"{store.fmt(store.boot(res[(part, a, m)], 1)):>28}{store.boot(res[(part, a, m)], 2)[0]:>8.3f}" for m in MS))
