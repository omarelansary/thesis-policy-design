
"""M3b: fixed feasibility simulation (development, in-sample; train+dev ground-truth required non-core APIs as a proxy for executed tools, SCORING ONLY).
Fixes vs M3: calendar (session k of every user at time index k); pool-wide earlier-sessions popularity placebo (P2) and same-family pooled (P3);
thin one-donor placebo kept as P1; count-matched placebos; a gate that can be real (theta grid + min-count variant); tf-idf without look-ahead
(idf fitted only on instructions of sessions with time index < k). No model request. Pure python.
Usage: python3 -I sim_b.py   (writes results_*.json in this directory)"""
import sys; sys.dont_write_bytecode = True
import os, re, json, math, random, collections, statistics, multiprocessing
from collections import Counter, defaultdict
OUT = "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/"
ROOT = os.path.expanduser("~/r3-work/aw-root/data/")
core = lambda a: a.split(".", 1)[0] == "supervisor" or a.split(".", 1)[1] == "login"
def load():
    T = {}
    for split in ("train", "dev"):                      # TRAIN and DEV only
        for t in open(ROOT + f"datasets/{split}.txt").read().split():
            sp = json.load(open(ROOT + f"tasks/{t}/specs.json"))
            req = json.load(open(ROOT + f"tasks/{t}/ground_truth/required_apis.json"))
            T[t] = dict(split=split, scen=t.split("_")[0], instr=sp["instruction"], need=frozenset(a for a in req if not core(a)))
    return T
T = load(); TID = sorted(T)
SC = defaultdict(list)
for t in TID: SC[T[t]["scen"]].append(t)
SCEN = sorted(SC)
SCEN_NEED = {s: frozenset().union(*[T[t]["need"] for t in SC[s]]) for s in SCEN}
SIG = {s: frozenset(a.split(".")[0] for a in SCEN_NEED[s]) for s in SCEN}
ALLAPIS = sorted({a for s in SCEN for a in SCEN_NEED[s]})
STOP = set("the a an of to and in on my i me for with that is are it from all at by or as be this your you their its".split())
DOCS = {t: [w for w in re.findall(r"[a-z]+", T[t]["instr"].lower()) if w not in STOP] for t in TID}
# fixed-idf cosine (M3's look-ahead version, kept only for comparison)
_DF = Counter(w for d in DOCS.values() for w in set(d)); _VF = {}
for t, d in DOCS.items():
    c = Counter(d); v = {w: (1 + math.log(n)) * math.log(len(DOCS) / _DF[w]) for w, n in c.items()}
    nr = math.sqrt(sum(x * x for x in v.values())) or 1; _VF[t] = {w: x / nr for w, x in v.items()}
cos_fixed = lambda a, b: sum(x * _VF[b].get(w, 0) for w, x in _VF[a].items())
def mk_cos(df, N):
    cache = {}
    def vec(t):
        v = cache.get(t)
        if v is None:
            c = Counter(DOCS[t]); v = {w: (1 + math.log(n)) * (math.log((N + 1) / (df.get(w, 0) + 1)) + 1) for w, n in c.items()}
            nr = math.sqrt(sum(x * x for x in v.values())) or 1; v = {w: x / nr for w, x in v.items()}; cache[t] = v
        return v
    return lambda a, b: sum(x * vec(b).get(w, 0) for w, x in vec(a).items())

# ---- schemes (copied from M3's sim.py; same logic)
class TL(list): group = None
def pick_task(s, rng, used_tasks): return rng.choice([t for t in SC[s] if t not in used_tasks])
def scheme_null(rng, n, **_): sc = rng.sample(SCEN, n); return [rng.choice(SC[s]) for s in sc]
def scheme_A(rng, n, eps=0.25, **_):
    fams = defaultdict(list)
    for s in SCEN: fams[SIG[s]].append(s)
    big = [sig for sig, v in fams.items() if len(v) >= n]; home = rng.choice(big); used, out = set(), []
    for _ in range(n):
        pool = [s for s in fams[home] if s not in used] if rng.random() > eps else [s for s in SCEN if s not in used and SIG[s] != home]
        if not pool: pool = [s for s in SCEN if s not in used]
        s = rng.choice(pool); used.add(s); out.append(rng.choice(SC[s]))
    out = TL(out); out.group = home; return out
def scheme_C(rng, n, p=0.5, R=3, **_):
    routines = rng.sample(SCEN, R); used_t, used_s, out = set(), set(), []
    for i in range(n):
        cand = [s for s in routines if any(t not in used_t for t in SC[s]) and s in used_s]
        if i > 0 and cand and rng.random() < p: s = rng.choice(cand)
        else:
            fresh = [s for s in routines if s not in used_s] if i < R and rng.random() < 0.5 else []
            s = rng.choice(fresh) if fresh else rng.choice([x for x in SCEN if x not in used_s])
        t = pick_task(s, rng, used_t); used_t.add(t); used_s.add(s); out.append(t)
    return out
def scheme_B2(rng, n, beta=4.0, nseed=2, **_):
    F = set().union(*[SCEN_NEED[s] for s in rng.sample(SCEN, nseed)]); used, out = set(), []
    for _ in range(n):
        pool = [s for s in SCEN if s not in used]
        w = [math.exp(beta * len(SCEN_NEED[s] & F) / len(SCEN_NEED[s])) for s in pool]
        s = rng.choices(pool, w)[0]; used.add(s); out.append(rng.choice(SC[s]))
    return out
SCHEMES = dict(null=scheme_null, A=scheme_A, C=scheme_C, B2=scheme_B2)
def pop_B2_disjoint(rng, U, n, beta, nseed=2):      # M3's disjoint.py logic: each task used at most once across the population
    usedT = set(); Fs = [set().union(*[SCEN_NEED[s] for s in rng.sample(SCEN, nseed)]) for _ in range(U)]
    sess = [[] for _ in range(U)]; usedS = [set() for _ in range(U)]
    for i in range(n):
        for u in rng.sample(range(U), U):
            pool = [s for s in SCEN if s not in usedS[u] and any(t not in usedT for t in SC[s])]
            if not pool: return None
            w = [math.exp(beta * len(SCEN_NEED[s] & Fs[u]) / len(SCEN_NEED[s])) for s in pool]
            s = rng.choices(pool, w)[0]; t = rng.choice([t for t in SC[s] if t not in usedT]); usedT.add(t); usedS[u].add(s); sess[u].append(t)
    return sess

# ---- seed rules on a store (list of earlier task ids of ONE user)
def freq(store):
    c = Counter(a for t in store for a in T[t]["need"]); last = {}
    for i, t in enumerate(store):
        for a in T[t]["need"]: last[a] = i
    return c, last
def own_naive(store, m):
    c, last = freq(store); return [a for a, _ in sorted(c.items(), key=lambda x: (-x[1], -last[x[0]], x[0]))[:m]]
def own_gate(store, m, theta, minc=1):
    c, last = freq(store); n = len(store)
    return [a for a, _ in sorted(((a, k) for a, k in c.items() if k / n >= theta and k >= minc), key=lambda x: (-x[1], -last[x[0]], x[0]))[:m]]
def own_task(store, tgt, m, cos, tau=0.2):
    sc = Counter()
    for t in store:
        s = cos(tgt, t)
        if s >= tau:
            for a in T[t]["need"]: sc[a] += s
    return [a for a, _ in sorted(sc.items(), key=lambda x: (-x[1], x[0]))[:m]]
def ranked_counts(c, m):
    return [a for a, v in sorted(((a, v) for a, v in c.items() if v > 0), key=lambda x: (-x[1], x[0]))[:m]]
MS = (1, 3, 5)
THETAS = (0.35, 0.5, 0.7)

def run_users(draw_users, n, prng):
    """draw_users: list of draws; each draw a list of user session lists (index = calendar time). Returns acc, rec, drawlist."""
    ACC = defaultdict(Counter); REC = Counter(); DRAWH = defaultdict(list)
    for users in draw_users:
        U = len(users); acc = defaultdict(Counter)
        group = [getattr(u, "group", None) for u in users]
        tot = Counter(); scn = defaultdict(Counter); gtot = defaultdict(Counter); gscn = defaultdict(Counter)
        own = [Counter() for _ in users]; df = Counter(); Nd = 0
        for k in range(1, n):
            for ui, u in enumerate(users):                      # sessions at time index k-1 become visible (strictly earlier than k)
                t = u[k - 1]; s = T[t]["scen"]; g = group[ui]
                for a in T[t]["need"]:
                    tot[a] += 1; scn[s][a] += 1; own[ui][a] += 1
                    if g is not None: gtot[g][a] += 1; gscn[(g, s)][a] += 1
                for w in set(DOCS[t]): df[w] += 1
                Nd += 1
            cosk = mk_cos(df, Nd)
            for ui, u in enumerate(users):
                tgt = u[k]; store = u[:k]; need = T[tgt]["need"]; s = T[tgt]["scen"]; g = group[ui]
                ustore = set().union(*[T[t]["need"] for t in store])
                REC["sess"] += 1; REC["rho"] += len(need & ustore) / len(need); REC["prec"] += len(need & ustore) / len(ustore)
                REC["full"] += need <= ustore; REC["any"] += bool(need & ustore); REC[f"rho_k{k}"] += len(need & ustore) / len(need); REC[f"n_k{k}"] += 1
                ownS = Counter()
                for t in store:
                    if T[t]["scen"] == s: ownS.update(T[t]["need"])
                # placebo rankings (top 5), all use only sessions with time index < k
                c2 = {a: v - own[ui][a] - scn[s].get(a, 0) + ownS.get(a, 0) for a, v in tot.items()}
                R = {"P2": ranked_counts(c2, 5)}
                if g is not None:
                    c3 = {a: v - own[ui][a] - gscn[(g, s)].get(a, 0) + ownS.get(a, 0) for a, v in gtot[g].items()}; R["P3"] = ranked_counts(c3, 5)
                donor = users[(ui + 1 + prng.randrange(U - 1)) % U][:k]
                c1 = Counter(a for t in donor if T[t]["scen"] != s for a in T[t]["need"]); R["P1"] = ranked_counts(c1, 5)
                apps = {a.split(".")[0] for a in ustore}; poolA = [a for a in ALLAPIS if a.split(".")[0] in apps]
                for m in MS:
                    offers = {"own_naive": own_naive(store, m)}
                    for th in THETAS:
                        offers[f"own_gate{int(th*100)}"] = own_gate(store, m, th, 1); offers[f"own_gate{int(th*100)}c2"] = own_gate(store, m, th, 2)
                    offers["own_task"] = own_task(store, tgt, m, cosk); offers["own_task_fixidf"] = own_task(store, tgt, m, cos_fixed)
                    offers["oracle"] = sorted(need)[:m]
                    offers["P4"] = prng.sample(poolA, min(m, len(poolA)))
                    for p in R: offers[p] = R[p][:m]
                    for rn in list(offers):
                        if rn.startswith("own_"):
                            c_ = len(offers[rn])
                            for p in R: offers[f"{p}@{rn}"] = R[p][:c_]      # count-matched placebo: same number of seeds as the own rule gave this session
                    for name, o in offers.items():
                        hit = len(set(o) & need); a = acc[(name, m)]
                        a["sess"] += 1; a["offered"] += len(o); a["hits"] += hit; a["need"] += len(need); a["seeded"] += bool(o); a["any"] += hit > 0; a["full"] += need <= set(o); a["cov"] += hit / len(need)
        for key, a in acc.items():
            ACC[key].update(a); DRAWH[key].append((a["hits"], a["offered"]))
    return ACC, REC, DRAWH

def summarise(ACC, REC, DRAWH):
    out = {"sessions": REC["sess"], "rho": REC["rho"] / REC["sess"], "store_prec": REC["prec"] / REC["sess"], "need_full_in_store": REC["full"] / REC["sess"], "any_in_store": REC["any"] / REC["sess"],
           "rho_by_k": {k: REC[f"rho_k{k}"] / REC[f"n_k{k}"] for k in range(1, 8) if REC[f"n_k{k}"]}, "rules": {}}
    for (name, m), a in ACC.items():
        dh = [h / o for h, o in DRAWH[(name, m)] if o]
        out["rules"][f"{name}|{m}"] = dict(h=a["hits"] / a["offered"] if a["offered"] else None, cov=a["cov"] / a["sess"], seeded=a["seeded"] / a["sess"], offered_ps=a["offered"] / a["sess"],
                                          hits_ps=a["hits"] / a["sess"], any=a["any"] / a["sess"], full=a["full"] / a["sess"], h_draw_sd=statistics.pstdev(dh) if len(dh) > 1 else None, n_draws=len(dh))
    return out

def job(args):
    kind, seed, scheme, params, U, n, draws = args
    rng = random.Random(seed * 1000003 + 17); prng = random.Random(seed * 7919 + 5)      # generation and placebo draws on separate streams
    dus = []
    if kind == "std":
        for d in range(draws): dus.append([SCHEMES[scheme](rng, n, **params) for _ in range(U)])
    else:
        for d in range(draws * 3):
            p = pop_B2_disjoint(rng, U, n, params["beta"])
            if p: dus.append(p)
            if len(dus) == draws: break
    res = summarise(*run_users(dus, n, prng)); res["draws_used"] = len(dus)
    return (kind, seed, scheme, json.dumps(params, sort_keys=True), U, n), res

if __name__ == "__main__":
    SEEDS = (1, 101, 2027, 31337)
    CFG = [("null", {}), ("B2", dict(beta=0.0)), ("B2", dict(beta=1.0)), ("B2", dict(beta=2.0)), ("B2", dict(beta=4.0)), ("B2", dict(beta=8.0)),
           ("A", dict(eps=0.0)), ("A", dict(eps=0.25)), ("A", dict(eps=0.5)), ("C", dict(p=0.25)), ("C", dict(p=0.5)), ("C", dict(p=0.75))]
    jobs = [("std", sd, sc, p, 60, 8, 30) for sd in SEEDS for sc, p in CFG]
    jobs += [("disj", sd, "B2", dict(beta=b), 20, 7, 30) for sd in SEEDS for b in (4.0, 8.0)]
    jobs += [("std", sd, "B2", dict(beta=b), 20, 7, 30) for sd in SEEDS for b in (4.0, 8.0)]       # same U, n with task reuse, for contrast
    with multiprocessing.Pool(4) as pool: results = pool.map(job, jobs, chunksize=1)
    out = [dict(key=list(k), res=r) for k, r in results]
    json.dump(out, open(OUT + "results_all.json", "w"))
    print("jobs", len(out))
