"""D6 agent, Phase D: write/update rules, pooling, core exclusion, dynamic m and h against h* on ATRBench. Offline, no model request.
Hypotheses H1 to H6, H8 in `inputs/d6-agent/HYPOTHESES.md` (committed before this script was run).
Data: ATRBench episodes (synthetic personas; shared read-only copy of the lead's checkout; override with env D6A_ATR).
Two tests as in `d6_atr_memory_policies.py` (reused helpers): (T) 284 test sessions (ONE scored tool each; store = the persona's 568/20 learning sessions);
(L) prequential over learning sessions (store = earlier sessions of the persona only; others = other personas' sessions at the same position).
CORE: the 5 most used tools over all learning sessions are 'core' (V5 offers them anyway and seeds only non-core tools): seeds never contain them,
gold sets exclude them, and sessions whose non-core gold set is empty are not scored (their number is printed).
Policies (m seeds; ties by tool name): own_freq (naive per-user list), own_dom_append (V5-R13 append-only counts per domain), own_dom_over (tools of the last same-domain session),
own_dom_dec3/dec10 (decayed, half-life 3/10 sessions), own_dom_exp10 (a tool is eligible only if used within the last 10 sessions), own_dom_gate2 (only sessions with >= 2 gold tools are written),
pool_dom (other personas, same domain, at the same history position), pool_dom_eq (placebo: random other-persona sessions, as many as the own history; mean of 20 draws),
cold3 (own_dom_append if >= 3 own same-domain sessions else pool_dom), own_text (3 nearest own sessions by TF-IDF), pool_text, dyn_text (own+others nearest 10, offer until the largest score gap, cap 10).
Run: python3 -I design/package-v5/tools/d6a_atr_store.py [--selftest] > inputs/d6-agent/d6a-atr-store-output.txt
"""
import collections
import glob
import importlib.util
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("base", os.path.join(HERE, "d6_atr_memory_policies.py"))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ATR = os.environ.get("D6A_ATR", "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/d6/atrbench/")
MS = (3, 5, 10)
KSEEDS = 20


def hstar(t, r, mode, k):
    """copy of calc/memory_seed.py hstar (W=1.25, O=5, H=5000, Q=150, D=250, P=1550)"""
    W, O, H, Q, D, P = 1.25, 5.0, 5000, 150, 250, 1550
    s = ((H + P) * r if mode == "client" else 0) + O * Q
    saving = s + (k - 1) * D * (W + (t / 2) * r) - D * r * ((t - 1) - t / 2)
    cost = D * (W + (t - 1) * r)
    return None if saving <= 0 else cost / (saving + cost)


def ranked(counts, core, m=None):
    items = sorted(((t, c) for t, c in counts.items() if t not in core and c > 0), key=lambda kv: (-kv[1], kv[0]))
    items = [t for t, _ in items]
    return items if m is None else items[:m]


def dyn_cut(scores, cap=10):
    """offer down the ranked list until the largest gap between consecutive scores (min 1, cap)"""
    s = sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))
    if not s:
        return []
    vals = [v for _, v in s] + [0.0]
    gaps = [(vals[i] - vals[i + 1], i) for i in range(min(len(s), cap))]
    best = max(gaps, key=lambda g: (g[0], -g[1]))[1]
    return [t for t, _ in s[: best + 1]]


class Sess:
    __slots__ = ("gold", "dom", "vec", "idx", "txt")

    def __init__(self, gold, dom, vec, idx, txt=""):
        self.gold, self.dom, self.vec, self.idx, self.txt = gold, dom, vec, idx, txt


def text_scores(cur_vec, sessions, k, core):
    sims = sorted(((base.cos(cur_vec, s.vec), i) for i, s in enumerate(sessions)), reverse=True)[:k]
    c = collections.Counter()
    for sc, i in sims:
        for t in sessions[i].gold:
            if t not in core:
                c[t] += sc
    return c


def offer(policy, own, cur_dom, cur_vec, pool, core, m, rnd, cur_txt=None):
    """own: earlier own sessions (list of Sess, time order); pool: other personas' sessions available (list of Sess). Returns a ranked list of at most m tools."""
    n = len(own)
    dom_own = [s for s in own if s.dom == cur_dom]
    if policy == "own_freq":
        return ranked(collections.Counter(t for s in own for t in s.gold), core, m)
    if policy == "own_dom_append":
        return ranked(collections.Counter(t for s in dom_own for t in s.gold), core, m)
    if policy == "own_dom_over":
        return ranked(collections.Counter(dom_own[-1].gold), core, m) if dom_own else []
    if policy in ("own_dom_dec3", "own_dom_dec10"):
        h = 3.0 if policy.endswith("3") else 10.0
        c = collections.Counter()
        for s in dom_own:
            for t in s.gold:
                c[t] += 0.5 ** ((n - 1 - s.idx) / h)
        return ranked(c, core, m)
    if policy == "own_dom_exp10":
        last = {}
        for s in dom_own:
            for t in s.gold:
                last[t] = s.idx
        c = collections.Counter(t for s in dom_own for t in s.gold if last[t] >= n - 10)
        return ranked(c, core, m)
    if policy == "own_dom_gate2":
        return ranked(collections.Counter(t for s in dom_own if len(s.gold) >= 2 for t in s.gold), core, m)
    if policy == "pool_dom":
        return ranked(collections.Counter(t for s in pool if s.dom == cur_dom for t in s.gold), core, m)
    if policy == "pool_dom_eq":
        sub = rnd.sample(pool, min(n, len(pool)))
        return ranked(collections.Counter(t for s in sub if s.dom == cur_dom for t in s.gold), core, m)
    if policy == "cold3":
        return offer("own_dom_append" if len(dom_own) >= 3 else "pool_dom", own, cur_dom, cur_vec, pool, core, m, rnd)
    if policy == "cold1":
        return offer("own_dom_append" if len(dom_own) >= 1 else "pool_dom", own, cur_dom, cur_vec, pool, core, m, rnd)
    if policy == "own_text":
        return ranked(text_scores(cur_vec, own, 3, core), core, m) if own else []
    if policy == "pool_text":
        return ranked(text_scores(cur_vec, pool, 3, core), core, m) if pool else []
    if policy == "pool_text_nodup":
        pp = [x for x in pool if x.txt != cur_txt]
        return ranked(text_scores(cur_vec, pp, 3, core), core, m) if pp else []
    if policy in ("mix_text", "mix_text_nodup"):
        allp = own + [x for x in pool if policy == "mix_text" or x.txt != cur_txt]
        return ranked(text_scores(cur_vec, allp, 10, core), core, m) if allp else []
    if policy in ("dyn_text", "dyn_text_nodup"):
        allp = own + [x for x in pool if policy == "dyn_text" or x.txt != cur_txt]
        return dyn_cut(text_scores(cur_vec, allp, 10, core), cap=m) if allp else []
    raise ValueError(policy)


POL = ("mix_text", "mix_text_nodup", "pool_text_nodup", "own_freq", "own_dom_append", "own_dom_over", "own_dom_dec3", "own_dom_dec10", "own_dom_exp10", "own_dom_gate2", "pool_dom", "pool_dom_eq", "cold1", "cold3", "own_text", "pool_text")
RANDOM_POL = ("pool_dom_eq",)


def load():
    fs = sorted(glob.glob(ATR + "data/personas/*/episodes/*.json"))
    eps = [json.load(open(f)) for f in fs]
    tf = base.Tfidf([base.text_of(s) for e in eps for s in e["learning_sessions"] + e["test_sessions"]])
    dom = collections.defaultdict(set)
    for e in eps:
        for s in e["learning_sessions"] + e["test_sessions"]:
            dom[s["domain"]] |= {base.tname(x) for x in (s.get("local_env") or {}).get("tools") or []} - {None}
    cnt = collections.Counter(t for e in eps for s in e["learning_sessions"] for t in base.gold_set(s))
    core = {t for t, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:5]}
    return eps, tf, dom, core


def score(offered, gold, m):
    hit = len(gold & set(offered))
    return (hit / len(gold), hit / m, hit / len(offered) if offered else 0.0, float(len(offered)), float(hit > 0))


def run(core_excluded=True):
    eps, tf, dom, core0 = load()
    core = core0 if core_excluded else set()
    out = {"core": sorted(core), "T": collections.defaultdict(list), "L": collections.defaultdict(list), "skipped": {"T": 0, "L": 0}, "curve": collections.defaultdict(list)}
    domsz = {d: len(v - core) for d, v in dom.items()}
    for e in eps:
        pid = e["persona_id"]
        S = e["learning_sessions"]
        own_all = [Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i, s["reason_for_call"]) for i, s in enumerate(S)]
        others = [[Sess(base.gold_set(s), s["domain"], tf.vec(base.text_of(s)), i, s["reason_for_call"]) for i, s in enumerate(f["learning_sessions"])] for f in eps if f["persona_id"] != pid]
        # (T): test sessions, store = all own learning sessions, pool = all others' learning sessions
        pool_all = [x for o in others for x in o]
        for ti, t in enumerate(e["test_sessions"]):
            g = {t["labels"]["task_success"]["required_actions"][0]["tool"]} - core
            if not g:
                out["skipped"]["T"] += 1
                continue
            vec = tf.vec(base.text_of(t))
            for m in MS:
                out["T"][(m, "chance_dom")].append((pid, min(1.0, m / domsz[t["domain"]]), min(1.0, m / domsz[t["domain"]]) / m, 0, 0, 0))
                for p in POL:
                    rnd_runs = KSEEDS if p in RANDOM_POL else 1
                    vals = []
                    for k in range(rnd_runs):
                        o = offer(p, own_all, t["domain"], vec, pool_all, core, m, random.Random(1000 * k + ti + sum(map(ord, pid)) % 997), t.get("reason_for_call", t.get("instruction", "")))
                        vals.append(score(o, g, m))
                    out["T"][(m, p)].append((pid,) + tuple(sum(v[j] for v in vals) / len(vals) for j in range(5)))
                if m == 10:
                    pass
            for dp in ("dyn_text", "dyn_text_nodup"):
                o = offer(dp, own_all, t["domain"], vec, pool_all, core, 10, None, t.get("reason_for_call", t.get("instruction", "")))
                out["T"][("dyn", dp)].append((pid,) + score(o, g, max(1, len(o))))
        # (L): prequential
        for i in range(1, len(S)):
            g = own_all[i].gold - core
            if not g:
                out["skipped"]["L"] += 1
                continue
            own = own_all[:i]
            pool = [x for o in others for x in o[:i]]
            cur = own_all[i]
            nd = sum(1 for s in own if s.dom == cur.dom)
            bucket = "0" if nd == 0 else "1" if nd == 1 else "2" if nd == 2 else "3-5" if nd <= 5 else "6+"
            gd = len(g & (dom[cur.dom] - core))
            for m in MS:
                ch = min(1.0, m / domsz[cur.dom]) * gd / len(g)
                out["L"][(m, "chance_dom")].append((pid, ch, ch * len(g) / m, 0, 0, 0))
                for p in POL:
                    rnd_runs = KSEEDS if p in RANDOM_POL else 1
                    vals = []
                    for k in range(rnd_runs):
                        o = offer(p, own, cur.dom, cur.vec, pool, core, m, random.Random(1000 * k + i + sum(map(ord, pid)) % 997), cur.txt)
                        vals.append(score(o, g, m))
                    row = (pid,) + tuple(sum(v[j] for v in vals) / len(vals) for j in range(5))
                    out["L"][(m, p)].append(row)
                    if m == 3 and p in ("own_dom_append", "pool_dom", "cold3", "cold1"):
                        out["curve"][(bucket, p)].append(row)
            for dp in ("dyn_text", "dyn_text_nodup"):
                o = offer(dp, own, cur.dom, cur.vec, pool, core, 10, None, cur.txt)
                out["L"][("dyn", dp)].append((pid,) + score(o, g, max(1, len(o))))
    return out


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


def pdiff(a_rows, b_rows, idx, B=2000, seed=1):
    rows = [(a[0], a[idx] - b[idx]) for a, b in zip(a_rows, b_rows)]
    return boot(rows, 1, B, seed)


def fmt(t):
    return "%.3f (%.3f to %.3f)" % t


def report(out, label):
    print(f"\n######## {label}: core tools {out['core']}; sessions skipped (empty non-core gold): T {out['skipped']['T']}, L {out['skipped']['L']}")
    for tname_, key in (("(T) TEST sessions (one scored tool)", "T"), ("(L) PREQUENTIAL learning sessions (gold set 1 to 5)", "L")):
        for what, idx in (("coverage of gold set", 1), ("seed precision h = gold offered / m", 2), ("precision per tool actually offered", 3)):
            print(f"\n{tname_}: {what}  (mean, 95% persona-clustered interval)")
            print("policy              " + "".join(f"{'m=' + str(m):>28}" for m in MS))
            for p in ("chance_dom",) + POL:
                if idx == 3 and p == "chance_dom":
                    continue
                print(f"{p:19s} " + "".join("%28s" % fmt(boot(out[key][(m, p)], idx)) for m in MS))
        print(f"\n{tname_}: paired differences in coverage (a minus b)")
        for a, b in (("own_dom_append", "chance_dom"), ("own_dom_append", "pool_dom_eq"), ("own_dom_append", "own_freq"), ("pool_dom", "own_dom_append"), ("cold3", "own_dom_append"), ("cold3", "pool_dom"), ("own_dom_over", "own_dom_append"), ("own_dom_dec3", "own_dom_append"), ("own_dom_dec10", "own_dom_append"), ("own_dom_exp10", "own_dom_append"), ("own_dom_gate2", "own_dom_append"), ("own_text", "own_dom_append"), ("pool_text", "own_text"), ("pool_text_nodup", "pool_text"), ("mix_text_nodup", "mix_text"), ("mix_text", "own_dom_append"), ("mix_text_nodup", "own_dom_append")):
            print(f"  {a} - {b:16s} " + "".join("%34s" % ("m=%d %+.3f (%+.3f to %+.3f)" % ((m,) + pdiff(out[key][(m, a)], out[key][(m, b)], 1))) for m in MS))
        for dp in ("dyn_text", "dyn_text_nodup"):
            d = out[key][("dyn", dp)]
            print(f"\n{tname_}: dynamic m {dp} (largest score gap, cap 10): coverage {fmt(boot(d, 1))}, precision per offered {fmt(boot(d, 3))}, mean number offered {boot(d, 4)[0]:.2f}")
    print("\n(L) cold-start curve at m = 3 (coverage by number of the persona's own earlier sessions in the same domain; n = rows)")
    for b in ("0", "1", "2", "3-5", "6+"):
        print(f"  own same-domain history {b:4s} " + "  ".join(f"{p}: {boot(out['curve'][(b, p)], 1)[0]:.3f}" for p in ("own_dom_append", "pool_dom", "cold1", "cold3")) + f"   (n={len(out['curve'][(b, 'pool_dom')])})")


def hstar_table():
    print("\nh* (calc/memory_seed.py formula, re-implemented; W=1.25, o=5, H=5000, q=150, d=250, core prefix 1550)")
    for k in (1, 3):
        for mode in ("client", "server"):
            for r in (0.1, 0.05, 0.025):
                print(f"  K={k} {mode:6s} r={r:<5} " + " ".join(f"T={t}:{(f'{h:.2f}' if h is not None else 'never')}" for t in (3, 10, 30) for h in [hstar(t, r, mode, k)]))


def selftest():
    assert ranked({"a": 2, "b": 2, "c": 1, "x": 9}, {"x"}, 2) == ["a", "b"]
    assert dyn_cut({"a": 1.0, "b": 0.9, "c": 0.1}) == ["a", "b"]
    assert dyn_cut({}) == []
    A = Sess({"a", "b"}, "d", {}, 0)
    B = Sess({"a"}, "d", {}, 1)
    C = Sess({"c"}, "e", {}, 2)
    own = [A, B, C]
    assert offer("own_dom_append", own, "d", {}, [], set(), 2, None) == ["a", "b"]
    assert offer("own_dom_over", own, "d", {}, [], set(), 3, None) == ["a"]
    assert offer("own_dom_gate2", own, "d", {}, [], set(), 3, None) == ["a", "b"]
    assert offer("cold3", own, "d", {}, [Sess({"z"}, "d", {}, 0)], set(), 1, None) == ["z"]
    assert offer("own_dom_append", own, "d", {}, [], {"a"}, 2, None) == ["b"]
    assert abs(hstar(3, 0.1, "client", 3) - 0.15) < 0.006
    assert score(["a", "b"], {"a", "x"}, 3) == (0.5, 1 / 3, 0.5, 2.0, 1.0)
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv:
        sys.exit(0)
    print("d6a_atr_store.py: offline, one run per variant; seeds of the placebo 0..19; bootstrap 2,000 resamples, seed 1")
    hstar_table()
    report(run(True), "NON-CORE seeds (V5: the 5 most used tools are core and offered anyway)")
    report(run(False), "ALL tools (no core exclusion; comparison with the review)")
