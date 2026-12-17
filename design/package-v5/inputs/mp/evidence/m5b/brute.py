import sys; sys.dont_write_bytecode = True
import os, json, math, random, statistics, importlib.util
from collections import Counter, defaultdict
ROOT = os.path.expanduser("~/r3-work/aw-root/data/")
def iscore(a):
    app, name = a.split(".", 1); return app == "supervisor" or name == "login"
NEED, SCEN_OF = {}, {}
for split in ("train", "dev"):
    for t in open(ROOT + f"datasets/{split}.txt").read().split():
        req = json.load(open(ROOT + f"tasks/{t}/ground_truth/required_apis.json"))
        NEED[t] = frozenset(a for a in req if not iscore(a)); SCEN_OF[t] = t.split("_")[0]
SC = defaultdict(list)
for t in sorted(NEED): SC[SCEN_OF[t]].append(t)
SCEN = sorted(SC)
SN = {s: frozenset().union(*[NEED[t] for t in SC[s]]) for s in SCEN}

def own_naive(store, m):
    cnt = Counter(); last = {}
    for i, t in enumerate(store):
        for a in NEED[t]: cnt[a] += 1; last[a] = i
    return [a for a in sorted(cnt, key=lambda a: (-cnt[a], -last[a], a))][:m]

def p2(users, ui, k, tgt_scen, top):
    cnt = Counter()
    for vi, v in enumerate(users):
        if vi == ui: continue
        for idx in range(k):                      # time index strictly < k
            t = v[idx]
            if SCEN_OF[t] == tgt_scen: continue   # target scenario removed
            for a in NEED[t]: cnt[a] += 1
    return [a for a in sorted(cnt, key=lambda a: (-cnt[a], a))][:top]

def evaluate(draws, n, m=3):
    R = Counter()
    for users in draws:
        for ui, u in enumerate(users):
            for k in range(1, n):
                tgt = u[k]; need = NEED[tgt]; store = u[:k]
                ustore = set().union(*[NEED[t] for t in store])
                R["sess"] += 1; R["rho"] += len(need & ustore) / len(need)
                o = own_naive(store, m); pl = p2(users, ui, k, SCEN_OF[tgt], 5)
                R["own_off"] += len(o); R["own_hit"] += len(set(o) & need)
                R["p2_off"] += min(m, len(pl)); R["p2_hit"] += len(set(pl[:m]) & need)
                pm = pl[:len(o)]
                R["p2m_off"] += len(pm); R["p2m_hit"] += len(set(pm) & need)
    return R
def summ(R): return dict(rho=R["rho"]/R["sess"], own=R["own_hit"]/R["own_off"], P2=R["p2_hit"]/R["p2_off"], P2m=R["p2m_hit"]/R["p2m_off"])

# independent generators (from the written definitions)
def gen_null(rng, n):
    return [rng.choice(SC[s]) for s in rng.sample(SCEN, n)]
def gen_B2(rng, n, beta, nseed=2):
    F = set()
    for s in rng.sample(SCEN, nseed): F |= SN[s]
    used, out = set(), []
    for _ in range(n):
        pool = [s for s in SCEN if s not in used]
        w = [math.exp(beta * len(SN[s] & F) / len(SN[s])) for s in pool]
        s = rng.choices(pool, w)[0]; used.add(s); out.append(rng.choice(SC[s]))
    return out

if __name__ == "__main__":
    mode = sys.argv[1]
    if mode == "indep":
        scheme = sys.argv[2]; beta = float(sys.argv[3]) if len(sys.argv) > 3 else 0
        rows = []
        for seed in (11, 12, 13, 14):
            rng = random.Random(seed); draws = []
            for d in range(30):
                draws.append([gen_null(rng, 8) if scheme == "null" else gen_B2(rng, 8, beta) for _ in range(60)])
            s = summ(evaluate(draws, 8)); rows.append(s); print(scheme, beta, seed, {k: round(v, 3) for k, v in s.items()}, flush=True)
        print("MEAN", {k: round(statistics.mean(r[k] for r in rows), 3) for k in rows[0]})
    else:  # exact: use sim_b's generation + its run_users on the same draws
        spec = importlib.util.spec_from_file_location("sim_b", "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3b/sim_b.py")
        sb = importlib.util.module_from_spec(spec); spec.loader.exec_module(sb)
        scheme = sys.argv[2]; params = json.loads(sys.argv[3]); 
        for seed in (1, 101):
            rng = random.Random(seed * 1000003 + 17); prng = random.Random(seed * 7919 + 5)
            draws = [[sb.SCHEMES[scheme](rng, 8, **params) for _ in range(60)] for _ in range(6)]
            ACC, REC, _ = sb.run_users(draws, 8, prng)
            a = ACC[("own_naive", 3)]; b = ACC[("P2", 3)]; c = ACC[("P2@own_naive", 3)]
            theirs = dict(rho=REC["rho"]/REC["sess"], own=a["hits"]/a["offered"], P2=b["hits"]/b["offered"], P2m=c["hits"]/c["offered"])
            mine = summ(evaluate(draws, 8))
            print(scheme, params, seed, "THEIRS", {k: round(v, 6) for k, v in theirs.items()}); print(" "*20, "MINE  ", {k: round(v, 6) for k, v in mine.items()}, flush=True)
