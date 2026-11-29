"""D6 (AUTH-068): which way of WRITING and UPDATING a user's tool memory predicts the tools of the next session best? Offline, free, no model request, counts only.
Data: the released ATRBench episodes (git-ignored, design/package-v5/inputs/pilot/local/d6/atrbench/). Synthetic personas; recurrence is partly built in by the generator.
Two tests, same policies:
  (T) TEST sessions (284, ONE gold tool each): the store is built from the persona's learning sessions only; score = share of sessions whose gold tool is among the m offered tools.
  (L) PREQUENTIAL over the learning sessions (568, gold set of 1 to 5 tools = expected_tools + gold_trajectory tools): for session i the store holds only sessions 0..i-1 of the same persona
      (learning as we go, updated after every session); scored against the full gold set: coverage (share of the gold set offered), precision (share of the m offered tools that are gold), and any-hit.
Policies (all offer m tools; ties broken by tool name; no policy sees the gold of the session it is scored on):
  chance      expected value for m random tools of the catalogue (closed form)
  pooled      the m most used tools over OTHER personas' sessions (a role/placebo memory)
  freq        the m most used tools of this persona (append-only counts)
  recent      the m most recently used distinct tools of this persona
  decay       counts weighted by 0.5 ** (age / 5 sessions) (expiry by decay, V5-R14 in spirit)
  domain      freq among this persona's sessions with the SAME domain label (the label is given in the benchmark; a deployment would have to infer it: optimistic)
  retrieve    tools of the most similar earlier sessions by TF-IDF cosine on the task text (needs only text; k=3 nearest, votes weighted by similarity)
  pooled_domain   CONTROL: like domain, but the history is the OTHER personas' sessions of the same domain (no personal history; task conditioning only)
  pooled_domain_eq, pooled_retrieve_eq   the same two controls with a RANDOM subset of the other personas' sessions as large as this persona's own history (equal amount of history; seeded)
  pooled_retrieve CONTROL: like retrieve, but the nearest sessions come from OTHER personas (no personal history; task conditioning only)
  union       all tools this persona ever used (V5-R13 append-only record; size is NOT m: reported as its mean size)
Run: python3 -I design/package-v5/tools/d6_atr_memory_policies.py [--selftest]"""
import glob, json, math, os, random, statistics as st, sys, collections

N = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "inputs", "pilot", "local", "d6", "atrbench") + "/"
MS = (3, 5, 10)


def tname(t): return t["name"] if isinstance(t, dict) and "name" in t else (t if isinstance(t, str) else None)


def gold_set(s): return set(s.get("expected_tools") or []) | {x["tool"] for x in s.get("gold_trajectory") or [] if isinstance(x, dict) and "tool" in x}


def toks(text): return [w for w in "".join(c.lower() if c.isalnum() else " " for c in text).split() if len(w) > 2]


def text_of(s): return " ".join(str(s.get(k, "")) for k in ("reason_for_call", "instruction", "task_params"))


class Tfidf:
    def __init__(self, docs):
        df = collections.Counter(w for d in docs for w in set(toks(d)))
        self.n = len(docs); self.df = df

    def vec(self, d):
        c = collections.Counter(toks(d)); v = {w: (1 + math.log(k)) * math.log((self.n + 1) / (self.df.get(w, 0) + 1)) for w, k in c.items()}
        nm = math.sqrt(sum(x * x for x in v.values())) or 1.0
        return {w: x / nm for w, x in v.items()}


def cos(a, b): return sum(x * b.get(w, 0.0) for w, x in a.items())


def top(score, m): return [t for t, _ in sorted(score.items(), key=lambda kv: (-kv[1], kv[0]))[:m]]


def offers(policy, hist, cur, m, others_counts, pool, catalogue):
    """hist: list of (gold_set, domain, vec) in time order; cur: (domain, vec). Returns a list of tools (or a set for union)."""
    if policy == "pooled": return top(others_counts, m)
    if policy.endswith("_eq"):
        sub = random.Random(hash_seed(cur, len(hist))).sample(pool, min(len(hist), len(pool)))
        return offers(policy[:-3], hist, cur, m, others_counts, sub, catalogue)
    if policy == "pooled_domain":
        c = collections.Counter(t for g, d, _ in pool if d == cur[0] for t in g); return top(c, m) if c else []
    if policy == "pooled_retrieve":
        sims = sorted(((cos(cur[1], v), i) for i, (_, _, v) in enumerate(pool)), reverse=True)[:3]
        c = collections.Counter()
        for sc, i in sims:
            for t in pool[i][0]: c[t] += sc
        return top(c, m)
    if not hist: return []
    if policy == "freq":
        c = collections.Counter(t for g, _, _ in hist for t in g); return top(c, m)
    if policy == "recent":
        seen, out = set(), []
        for g, _, _ in reversed(hist):
            for t in sorted(g):
                if t not in seen: seen.add(t); out.append(t)
            if len(out) >= m: break
        return out[:m]
    if policy == "decay":
        c = collections.Counter(); n = len(hist)
        for i, (g, _, _) in enumerate(hist):
            for t in g: c[t] += 0.5 ** ((n - 1 - i) / 5.0)
        return top(c, m)
    if policy == "domain":
        c = collections.Counter(t for g, d, _ in hist if d == cur[0] for t in g)
        return top(c, m) if c else []
    if policy == "retrieve":
        sims = sorted(((cos(cur[1], v), i) for i, (_, _, v) in enumerate(hist)), reverse=True)[:3]
        c = collections.Counter()
        for s, i in sims:
            for t in hist[i][0]: c[t] += s
        return top(c, m)
    if policy == "union": return sorted({t for g, _, _ in hist for t in g})
    raise ValueError(policy)


def hash_seed(cur, n): return (n * 1000003 + sum(ord(c) for c in cur[0])) % (2 ** 31)   # deterministic per (domain, history size)


POLICIES = ("pooled", "freq", "recent", "decay", "domain", "pooled_domain", "pooled_domain_eq", "retrieve", "pooled_retrieve", "pooled_retrieve_eq")


def load():
    eps = [json.load(open(f)) for f in sorted(glob.glob(N + "data/personas/*/episodes/*.json"))]
    allt = set()
    for e in eps:
        for s in e["learning_sessions"] + e["test_sessions"]:
            allt |= {tname(x) for x in (s.get("local_env") or {}).get("tools") or []} - {None}
            allt |= gold_set(s)
            for a in (s.get("labels") or {}).get("task_success", {}).get("required_actions", []): allt.add(a["tool"])
    return eps, allt


def run():
    eps, allt = load()
    tf = Tfidf([text_of(s) for e in eps for s in e["learning_sessions"] + e["test_sessions"]])
    used = {e["persona_id"]: collections.Counter(t for s in e["learning_sessions"] for t in gold_set(s)) for e in eps}
    out = {"catalogue": len(allt), "personas": len(eps)}
    # (T) test sessions
    resT = collections.defaultdict(lambda: collections.defaultdict(list)); sizes = []
    for e in eps:
        hist = [(gold_set(s), s["domain"], tf.vec(text_of(s))) for s in e["learning_sessions"]]
        oc = collections.Counter(); [oc.update(c) for p, c in used.items() if p != e["persona_id"]]
        pool = [(gold_set(s), s["domain"], tf.vec(text_of(s))) for f in eps if f["persona_id"] != e["persona_id"] for s in f["learning_sessions"]]
        for t in e["test_sessions"]:
            g = t["labels"]["task_success"]["required_actions"][0]["tool"]; cur = (t["domain"], tf.vec(text_of(t)))
            sizes.append(len({x for gg, _, _ in hist for x in gg}))
            for m in MS:
                resT[m]["chance"].append((e["persona_id"], m / len(allt)))
                for p in POLICIES: resT[m][p].append((e["persona_id"], float(g in offers(p, hist, cur, m, oc, pool, allt))))
            resT["all"]["union"].append((e["persona_id"], float(g in offers("union", hist, cur, 0, oc, None, allt))))
    # (L) prequential over learning sessions
    resL = collections.defaultdict(lambda: collections.defaultdict(list)); nl = 0
    for e in eps:
        S = e["learning_sessions"]; assert [s["day_offset"] for s in S] == sorted(s["day_offset"] for s in S)
        vecs = [tf.vec(text_of(s)) for s in S]; golds = [gold_set(s) for s in S]
        others = [[(gold_set(s), s["domain"], tf.vec(text_of(s))) for s in f["learning_sessions"]] for f in eps if f["persona_id"] != e["persona_id"]]
        for i, s in enumerate(S):
            if i == 0: continue
            oc = collections.Counter()
            for p, c in used.items():
                if p != e["persona_id"]: oc.update(c)
            pool = [x for o in others for x in o[:i]]   # other personas' sessions up to the same position (same amount of history)
            hist = [(golds[j], S[j]["domain"], vecs[j]) for j in range(i)]; cur = (s["domain"], vecs[i]); g = golds[i]; nl += 1
            for m in MS:
                resL[m]["chance"].append((e["persona_id"], m / len(allt), len(g) / len(allt), 1 - math.comb(len(allt) - len(g), m) / math.comb(len(allt), m)))
                for p in POLICIES:
                    o = set(offers(p, hist, cur, m, oc, pool, allt))
                    resL[m][p].append((e["persona_id"], len(g & o) / len(g), len(g & o) / m, float(bool(g & o))))
    out["n_test"], out["n_learning_scored"], out["union_size_mean"] = len(sizes), nl, round(st.mean(sizes), 1)
    out["T"] = {str(m): {p: v for p, v in resT[m].items()} for m in MS}; out["T_union"] = resT["all"]["union"]
    out["L"] = {str(m): {p: v for p, v in resL[m].items()} for m in MS}
    return out


def boot(rows, idx, B=2000, seed=1):
    """persona-clustered bootstrap of the mean of column idx; rows = tuples with persona first"""
    by = collections.defaultdict(list)
    for r in rows: by[r[0]].append(r[idx])
    keys = sorted(by); rnd = random.Random(seed); ms = []
    for _ in range(B):
        xs = [x for k in (rnd.choice(keys) for _ in keys) for x in by[k]]; ms.append(sum(xs) / len(xs))
    ms.sort(); allx = [x for k in keys for x in by[k]]
    return sum(allx) / len(allx), ms[int(.025 * B)], ms[int(.975 * B)]


def report(out):
    print(f"catalogue {out['catalogue']} tools, {out['personas']} personas; test sessions {out['n_test']} (one gold tool each); learning sessions scored prequentially {out['n_learning_scored']}; V5-R13 'union' record: mean {out['union_size_mean']} tools")
    u = out["T_union"]; print(f"(T) 'union' of everything the persona used (size {out['union_size_mean']}): gold in it {boot(u, 1)[0]:.3f}")
    print("\n(T) TEST sessions: share whose gold tool is among the m offered (95% persona-clustered interval)")
    print("policy    " + "".join(f"{'m=' + str(m):>26}" for m in MS))
    for p in ("chance",) + POLICIES:
        print(f"{p:9s} " + "".join("%26s" % ("%.3f (%.3f-%.3f)" % boot(out["T"][str(m)][p], 1)) for m in MS))
    for lab, idx in (("coverage of the gold set", 1), ("precision of the offered tools", 2), ("any gold tool offered", 3)):
        print(f"\n(L) PREQUENTIAL learning sessions: {lab}")
        print("policy    " + "".join(f"{'m=' + str(m):>26}" for m in MS))
        for p in ("chance",) + POLICIES:
            print(f"{p:9s} " + "".join("%26s" % ("%.3f (%.3f-%.3f)" % boot(out["L"][str(m)][p], idx)) for m in MS))


def selftest():
    h = [({"a", "b"}, "x", {}), ({"a"}, "x", {}), ({"c"}, "y", {})]
    assert offers("freq", h, ("x", {}), 1, None, None, None) == ["a"]
    assert offers("recent", h, ("x", {}), 2, None, None, None)[0] == "c"
    assert offers("domain", h, ("y", {}), 1, None, None, None) == ["c"]
    assert offers("decay", h, ("x", {}), 1, None, None, None) == ["a"]   # a: 0.758 + 0.871 = 1.63 beats c: 1.0
    assert offers("decay", [({"c"}, "y", {})] * 1 + [({"a"}, "x", {})] * 10, ("x", {}), 1, None, None, None) == ["a"]
    assert offers("union", h, ("x", {}), 0, None, None, None) == ["a", "b", "c"]
    assert top({"b": 1, "a": 1, "c": 2}, 2) == ["c", "a"]
    assert abs(cos({"a": 1.0}, {"a": 1.0}) - 1.0) < 1e-9
    assert math.comb(5, 2) == 10
    print("selftest ok")


if __name__ == "__main__":
    if "--selftest" in sys.argv: selftest()
    else:
        report(run())
