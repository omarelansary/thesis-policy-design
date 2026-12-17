"""M3 offline feasibility: constructed returning users on AppWorld TRAIN+DEV (development, in-sample).
Uses ground-truth required non-core APIs as a proxy for the tools a session executes (ceiling; real executed sets differ) FOR SCORING ONLY.
No model request. Pure python. Usage: python3 -I sim.py"""
import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3")
from load import *
import random, math, json, statistics, contextlib, io, importlib.util, itertools
T = load()
TID = sorted(T)
SC = collections.defaultdict(list)
for t in TID: SC[T[t]["scen"]].append(t)
SCEN = sorted(SC)
SCEN_NEED = {s: frozenset().union(*[T[t]["need"] for t in SC[s]]) for s in SCEN}
SIG = {s: frozenset(a.split(".")[0] for a in SCEN_NEED[s]) for s in SCEN}
# ---- break-even from the stored calculator (import with stdout suppressed), plus saving/cost
spec = importlib.util.spec_from_file_location("ms", "/home/omar/Documents/thesis-policy-design/design/package-v5/calc/memory_seed.py")
ms = importlib.util.module_from_spec(spec)
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(ms)
def sv_cost(t, r, mode, k):
    s = ((ms.H + ms.P) * r if mode == "client" else 0) + ms.O * ms.Q
    saving = s + (k - 1) * ms.D * (ms.W + (t / 2) * r) - ms.D * r * ((t - 1) - t / 2)
    cost = ms.D * (ms.W + (t - 1) * r)
    return saving, cost
for (t, r, mode, k) in [(10, .1, "client", 3), (30, .05, "server", 1), (3, .1, "client", 1)]:
    sa, co = sv_cost(t, r, mode, k); h = None if sa <= 0 else co / (sa + co)
    assert (h is None and ms.hstar(t, r, mode, k) is None) or abs(h - ms.hstar(t, r, mode, k)) < 1e-12
# ---- text vectors (tf-idf fitted on the 147 instructions: development-only, mild look-ahead, stated)
words = lambda s: re.findall(r"[a-z]+", s.lower())
import re
STOP = set("the a an of to and in on my i me for with that is are it from all at by or as be this your you their its".split())
DOCS = {t: [w for w in words(T[t]["instr"]) if w not in STOP] for t in TID}
DF = collections.Counter(w for d in DOCS.values() for w in set(d))
VEC = {}
for t, d in DOCS.items():
    c = collections.Counter(d); v = {w: (1 + math.log(n)) * math.log(len(DOCS) / DF[w]) for w, n in c.items()}
    nrm = math.sqrt(sum(x * x for x in v.values())) or 1; VEC[t] = {w: x / nrm for w, x in v.items()}
cos = lambda a, b: sum(x * VEC[b].get(w, 0) for w, x in VEC[a].items())

# ---- assignment schemes: return list of task ids (one per session) for one user; rng-based
def pick_task(s, rng, used_tasks):
    c = [t for t in SC[s] if t not in used_tasks]; return rng.choice(c)
def scheme_null(rng, n, **_):
    sc = rng.sample(SCEN, n); return [rng.choice(SC[s]) for s in sc]
class TL(list):
    group = None
def scheme_A(rng, n, eps=0.25, **_):  # app-family owner
    fams = collections.defaultdict(list)
    for s in SCEN: fams[SIG[s]].append(s)
    big = [sig for sig, v in fams.items() if len(v) >= n]; home = rng.choice(big)
    used, out = set(), []
    for _ in range(n):
        pool = [s for s in fams[home] if s not in used] if rng.random() > eps else [s for s in SCEN if s not in used and SIG[s] != home]
        if not pool: pool = [s for s in SCEN if s not in used]
        s = rng.choice(pool); used.add(s); out.append(rng.choice(SC[s]))
    out = TL(out); out.group = home; return out
def scheme_B(rng, n, beta=3.0, fsize=6, **_):  # favoured tool set, softmax selection
    allapis = sorted({a for s in SCEN for a in SCEN_NEED[s]}); F = set(rng.sample(allapis, fsize)); used, out = set(), []
    for _ in range(n):
        pool = [s for s in SCEN if s not in used]
        w = [math.exp(beta * len(SCEN_NEED[s] & F) / len(SCEN_NEED[s])) for s in pool]
        s = rng.choices(pool, w)[0]; used.add(s); out.append(rng.choice(SC[s]))
    return out
def scheme_C(rng, n, p=0.5, R=3, **_):  # template-sibling routines (template memory)
    routines = rng.sample(SCEN, R); used_t, used_s, out = set(), set(), []
    for i in range(n):
        cand = [s for s in routines if any(t not in used_t for t in SC[s]) and s in used_s]
        if i > 0 and cand and rng.random() < p: s = rng.choice(cand)
        else:
            fresh = [s for s in routines if s not in used_s] if i < R and rng.random() < 0.5 else []
            s = rng.choice(fresh) if fresh else rng.choice([x for x in SCEN if x not in used_s])
        t = pick_task(s, rng, used_t); used_t.add(t); used_s.add(s); out.append(t)
    return out
def scheme_B2(rng, n, beta=4.0, nseed=2, **_):  # personal workflow habit: F = union of the needs of nseed random scenarios (a person-specific tool set); softmax selection on overlap share
    F = set().union(*[SCEN_NEED[s] for s in rng.sample(SCEN, nseed)]); used, out = set(), []
    for _ in range(n):
        pool = [s for s in SCEN if s not in used]
        w = [math.exp(beta * len(SCEN_NEED[s] & F) / len(SCEN_NEED[s])) for s in pool]
        s = rng.choices(pool, w)[0]; used.add(s); out.append(rng.choice(SC[s]))
    return out
def scheme_B2d(rng, n, beta=4.0, nseed=2, **_):  # personal habit that DRIFTS after half the sessions (tests expiry, V5-R14)
    F = [set().union(*[SCEN_NEED[s] for s in rng.sample(SCEN, nseed)]) for _ in range(2)]; used, out = set(), []
    for i in range(n):
        f = F[0] if i < n // 2 else F[1]; pool = [s for s in SCEN if s not in used]
        w = [math.exp(beta * len(SCEN_NEED[s] & f) / len(SCEN_NEED[s])) for s in pool]
        s = rng.choices(pool, w)[0]; used.add(s); out.append(rng.choice(SC[s]))
    return out
SCHEMES = dict(B2d=scheme_B2d, null=scheme_null, A=scheme_A, B=scheme_B, B2=scheme_B2, C=scheme_C)

# ---- seed rules: store = list of earlier task ids of this user
def freq(store):
    c = collections.Counter(a for t in store for a in T[t]["need"])
    last = {}
    for i, t in enumerate(store):
        for a in T[t]["need"]: last[a] = i
    return c, last
def rule_own_top(store, tgt, m, **_):
    c, last = freq(store); return [a for a, _ in sorted(c.items(), key=lambda x: (-x[1], -last[x[0]], x[0]))[:m]]
def rule_gated(store, tgt, m, theta=0.35, **_):
    c, last = freq(store); n = len(store)
    return [a for a, _ in sorted(((a, k) for a, k in c.items() if k / n >= theta), key=lambda x: (-x[1], -last[x[0]], x[0]))[:m]]
def rule_task(store, tgt, m, tau=0.2, **_):
    sims = [(cos(tgt, t), t) for t in store]; sc = collections.Counter()
    for s, t in sims:
        if s >= tau:
            for a in T[t]["need"]: sc[a] += s
    return [a for a, _ in sc.most_common(m)]
def rule_oracle(store, tgt, m, **_):
    return sorted(T[tgt]["need"])[:m] if m else []
def rule_recent(store, tgt, m, E=3, **_): return rule_own_top(store[-E:], tgt, m)
RULES = dict(own_top=rule_own_top, own_E3=lambda s, t, m, **k: rule_recent(s, t, m, 3), own_E2=lambda s, t, m, **k: rule_recent(s, t, m, 2), gated35=lambda s, t, m, **k: rule_gated(s, t, m, 0.35), gated50=lambda s, t, m, **k: rule_gated(s, t, m, 0.5),
             task=rule_task)
def pooled_placebo(others_hist, tgt, m, exclude_scen):
    c = collections.Counter(a for t in others_hist for a in T[t]["need"] if T[t]["scen"] != exclude_scen)
    return [a for a, _ in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:m]]
def random_same_apps(store, tgt, m, rng):
    apps = {a.split(".")[0] for t in store for a in T[t]["need"]}
    pool = sorted({a for s in SCEN for a in SCEN_NEED[s] if a.split(".")[0] in apps})
    return rng.sample(pool, min(m, len(pool)))

def run(scheme, params, U=60, n=8, draws=20, ms_=(1, 3, 5), seed=1):
    """returns dict[(rule,m)] -> pooled stats over returning sessions (k>=2, history>=1)"""
    rng = random.Random(seed); acc = collections.defaultdict(lambda: collections.Counter())
    rec = collections.Counter()
    for d in range(draws):
        users = [SCHEMES[scheme](rng, n, **params) for _ in range(U)]
        for ui, sess in enumerate(users):
            for k in range(1, n):
                tgt, store = sess[k], sess[:k]; need = T[tgt]["need"]
                u = set().union(*[T[t]["need"] for t in store])
                rec["sess"] += 1; rec["rec_hit"] += len(need & u) / len(need); rec["store_prec"] += len(need & u) / len(u)
                rec["full_in_store"] += need <= u; rec["any_in_store"] += bool(need & u)
                other = users[(ui + 1 + rng.randrange(U - 1)) % U]; oh = other[:k]       # equal-history other user
                grp = [x for j, x in enumerate(users) if j != ui and getattr(x, "group", None) is not None and x.group == getattr(sess, "group", 0)]
                oh_g = rng.choice(grp)[:k] if grp else None
                for m in ms_:
                    offers = {name: f(store, tgt, m) for name, f in RULES.items()}
                    offers["pooled_other"] = pooled_placebo(oh, tgt, m, T[tgt]["scen"])
                    if oh_g is not None: offers["pooled_samefam"] = pooled_placebo(oh_g, tgt, m, T[tgt]["scen"])
                    offers["pooled_other_notex"] = pooled_placebo(oh, tgt, m, None)
                    offers["random_sameapps"] = random_same_apps(store, tgt, m, rng)
                    offers["oracle"] = rule_oracle(store, tgt, m)
                    for name, o in offers.items():
                        hit = len(set(o) & need); a = acc[(name, m)]
                        a["sess"] += 1; a["offered"] += len(o); a["hits"] += hit; a["need"] += len(need)
                        a["seeded_sessions"] += bool(o); a["any"] += hit > 0; a["full"] += (need <= set(o))
                        a["cov"] += hit / len(need)
    return acc, rec

def summarise(acc, rec):
    out = {"returning_sessions": rec["sess"], "store_recall": rec["rec_hit"] / rec["sess"], "store_precision": rec["store_prec"] / rec["sess"],
           "need_fully_in_store": rec["full_in_store"] / rec["sess"]}
    rules = {}
    for (name, m), a in acc.items():
        rules[f"{name}|m={m}"] = dict(h=a["hits"] / a["offered"] if a["offered"] else None, cov=a["cov"] / a["sess"], seeded_share=a["seeded_sessions"] / a["sess"],
                                      offered_per_session=a["offered"] / a["sess"], hits_per_session=a["hits"] / a["sess"], any=a["any"] / a["sess"], full=a["full"] / a["sess"])
    out["rules"] = rules; return out
if __name__ == "__main__":
    cfgs = ([("B2", dict(beta=b)) for b in (1.0, 2.0, 4.0, 8.0)] if len(sys.argv) > 1 and sys.argv[1] == "b2sweep" else [("B2", dict(beta=4.0)), ("B2d", dict(beta=4.0)), ("A", dict(eps=0.25))]) if len(sys.argv) > 1 else [("null", {}), ("A", dict(eps=0.0)), ("A", dict(eps=0.25)), ("A", dict(eps=0.5)), ("A", dict(eps=0.75)),
            ("B", dict(beta=0.0)), ("B", dict(beta=2.0)), ("B", dict(beta=4.0)), ("B", dict(beta=8.0)),
            ("C", dict(p=0.0)), ("C", dict(p=0.25)), ("C", dict(p=0.5)), ("C", dict(p=0.75))]
    res = {}
    for sch, p in cfgs:
        acc, rec = run(sch, p); key = sch + ":" + ",".join(f"{k}={v}" for k, v in p.items()); res[key] = summarise(acc, rec)
        print(key, "store recall %.2f prec %.2f full %.2f" % (res[key]["store_recall"], res[key]["store_precision"], res[key]["need_fully_in_store"]), flush=True)
    json.dump(res, open("/tmp/claude-1000/s/917952554576/scratchpad/mp/m3/" + (("feasibility_B2sweep.json" if sys.argv[1] == "b2sweep" else "feasibility_B2.json") if len(sys.argv) > 1 else "feasibility.json"), "w"), indent=1)
