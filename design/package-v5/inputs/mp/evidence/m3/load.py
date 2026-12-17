import json, os, collections
ROOT = os.path.expanduser("~/r3-work/aw-root/data/")
core = lambda a: a.split(".", 1)[0] == "supervisor" or a.split(".", 1)[1] == "login"
def load():
    T = {}
    for split in ("train", "dev"):
        for t in open(ROOT + f"datasets/{split}.txt").read().split():
            sp = json.load(open(ROOT + f"tasks/{t}/specs.json"))
            req = json.load(open(ROOT + f"tasks/{t}/ground_truth/required_apis.json"))
            T[t] = dict(split=split, scen=t.split("_")[0], instr=sp["instruction"],
                        need=frozenset(a for a in req if not core(a)),
                        apps=frozenset(a.split(".")[0] for a in req if not core(a)))
    return T
if __name__ == "__main__":
    T = load()
    print(len(T), len({v["scen"] for v in T.values()}))
    sc = collections.defaultdict(list)
    for t, v in T.items(): sc[v["scen"]].append(t)
    print(collections.Counter(len(v) for v in sc.values()))
    # scenario-level need sets: union across siblings, and sibling variability
    fam = collections.defaultdict(list)
    for s, ts in sc.items():
        apps = frozenset().union(*[T[t]["apps"] for t in ts]); fam[apps].append(s)
    print("app signatures", len(fam), sorted(collections.Counter(len(v) for v in fam.values()).items()))
    for a, v in sorted(fam.items(), key=lambda x: -len(x[1]))[:12]: print(sorted(a), len(v))
    allapps = collections.Counter(a for v in T.values() for a in v["apps"]); print(allapps)
    print("need sizes", collections.Counter(len(v["need"]) for v in T.values()))
    allapis = {a for v in T.values() for a in v["need"]}; print("distinct non-core needed apis", len(allapis))
