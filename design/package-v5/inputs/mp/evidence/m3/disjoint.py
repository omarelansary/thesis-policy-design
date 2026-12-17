import sys; sys.path.insert(0, "/tmp/claude-1000/s/917952554576/scratchpad/mp/m3")
from sim import *
def pop_B2(rng, U, n, beta, nseed=2):
    usedT = set(); users = []; Fs = [set().union(*[SCEN_NEED[s] for s in rng.sample(SCEN, nseed)]) for _ in range(U)]
    sess = [[] for _ in range(U)]; usedS = [set() for _ in range(U)]
    for i in range(n):                       # round-robin so no user is starved
        for u in rng.sample(range(U), U):
            pool = [s for s in SCEN if s not in usedS[u] and any(t not in usedT for t in SC[s])]
            if not pool: return None
            w = [math.exp(beta * len(SCEN_NEED[s] & Fs[u]) / len(SCEN_NEED[s])) for s in pool]
            s = rng.choices(pool, w)[0]; t = rng.choice([t for t in SC[s] if t not in usedT]); usedT.add(t); usedS[u].add(s); sess[u].append(t)
    return sess
def stats(users):
    rec = prec = full = n = 0; ow = pw = 0; oh = ph = 0
    for ui, ss in enumerate(users):
        for k in range(1, len(ss)):
            need = T[ss[k]]["need"]; u = set().union(*[T[t]["need"] for t in ss[:k]])
            rec += len(need & u) / len(need); n += 1
            o = set(rule_own_top(ss[:k], ss[k], 3)); oh += len(o & need); ow += len(o)
    return rec / n, oh / ow
rng = random.Random(3); out = []
for beta in (0, 4, 8):
    r = []
    for d in range(30):
        pop = pop_B2(rng, 20, 7, beta)
        if pop: r.append(stats(pop))
    print("beta", beta, "disjoint tasks U=20 n=7: feasible %d/30, store recall %.2f, own_top h(m=3) %.2f" % (len(r), statistics.mean(x[0] for x in r), statistics.mean(x[1] for x in r)))
