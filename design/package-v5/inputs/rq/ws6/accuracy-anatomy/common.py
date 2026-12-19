import json, random, math, collections, os
HERE = os.path.dirname(os.path.abspath(__file__))
WS6 = os.path.dirname(HERE)
PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
D = os.path.join(WS6, 'data')
RUNS = os.path.join(PKG, 'inputs', 'pilot', 'local', 'runs-rq-heldout')


def load():
    return [json.loads(l) for l in open(os.path.join(D, 'taskpasses.jsonl'))]


def load_calls():
    return [json.loads(l) for l in open(os.path.join(D, 'calls.jsonl'))]


def by_arm(rows):
    d = collections.defaultdict(dict)
    for r in rows:
        d[(r['model'], r['arm'])][r['task']] = r
    return d


def frac(r):
    n = r['num_tests']
    return len(r['tests_passed']) / n if n else float('nan')


def wilson(k, n, z=1.96):
    if n == 0:
        return (float('nan'),) * 2
    p = k / n
    dd = 1 + z * z / n
    c = (p + z * z / (2 * n)) / dd
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / dd
    return (round(c - h, 3), round(c + h, 3))


def paired_ci(A, B, keys, f, boot=2000, seed=20261213):
    """mean of f(A[k]) - f(B[k]) over keys; scenario-clustered percentile bootstrap."""
    keys = sorted(keys)
    if not keys:
        return None
    sc = collections.defaultdict(list)
    for k in keys:
        sc[A[k]['scen']].append(f(A[k]) - f(B[k]))
    return _boot(sc, boot, seed)


def mean_ci(rows, f, boot=2000, seed=20261213):
    """clustered CI for a mean of f over rows (each has 'scen')."""
    sc = collections.defaultdict(list)
    for r in rows:
        sc[r['scen']].append(f(r))
    return _boot(sc, boot, seed)


def _boot(sc, boot, seed):
    cl = sorted(sc)
    rnd = random.Random(seed)

    def est(cs):
        s = n = 0
        for c in cs:
            s += sum(sc[c])
            n += len(sc[c])
        return s / n
    e = est(cl)
    bs = sorted(est([rnd.choice(cl) for _ in cl]) for _ in range(boot))
    mu = sum(bs) / len(bs)
    sd = math.sqrt(sum((x - mu) ** 2 for x in bs) / (len(bs) - 1))
    return dict(n=sum(len(v) for v in sc.values()), G=len(cl), est=round(e, 4),
                lo=round(bs[int(.025 * boot)], 4), hi=round(bs[int(.975 * boot) - 1], 4), sd=round(sd, 4))


def ratio_ci_sum(items, boot=2000, seed=20261213):
    """items: list of (scen, num, den). ratio of sums, clustered bootstrap."""
    sc = collections.defaultdict(lambda: [0.0, 0.0])
    for s, a, b in items:
        sc[s][0] += a
        sc[s][1] += b
    cl = sorted(sc)
    rnd = random.Random(seed)

    def est(cs):
        a = sum(sc[c][0] for c in cs)
        b = sum(sc[c][1] for c in cs)
        return a / b if b else float('nan')
    e = est(cl)
    bs = sorted(x for x in (est([rnd.choice(cl) for _ in cl]) for _ in range(boot)) if x == x)
    return dict(est=round(e, 4), lo=round(bs[int(.025 * len(bs))], 4), hi=round(bs[int(.975 * len(bs)) - 1], 4))


def matched(d, m, a, b):
    A, B = d[(m, a)], d[(m, b)]
    return sorted(set(A) & set(B)), A, B
