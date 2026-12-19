"""Shared loaders and the scenario-clustered bootstrap for the WS6 bill-anatomy scripts.
Standard library only. Run with python3 -I. Offline. Reads ws6/data/*.jsonl only."""
import collections, json, math, os, random

ROOT = "/home/omar/Documents/thesis-policy-design/design/package-v5"
DATA = ROOT + "/inputs/rq/ws6/data"
OUT = ROOT + "/inputs/rq/ws6/bill-anatomy"
R_REF, W_REF = 0.08, 4.0
SEED = 20261213
B_DEFAULT = 2000

# feature vector summed per task / scenario
FEATS = ["n", "fresh", "cached", "comp", "reas", "pn", "pfresh", "pcached", "pcomp", "preas",
         "succ", "seconds", "lat", "steps", "prompt"]
FI = {f: i for i, f in enumerate(FEATS)}


def bill_vec(v, r=R_REF, w=W_REF):
    return v[FI["fresh"]] + r * v[FI["cached"]] + w * v[FI["comp"]]


def load():
    tp = {}
    for l in open(DATA + "/taskpasses.jsonl"):
        t = json.loads(l)
        tp[(t["model"], t["arm"], t["task"])] = t
    pred = collections.defaultdict(lambda: [0, 0, 0, 0, 0])   # n, fresh, cached, comp, reas of predictor requests
    calls = collections.defaultdict(list)
    for l in open(DATA + "/calls.jsonl"):
        c = json.loads(l)
        if c["status"] != "ok":
            continue
        k = (c["model"], c["arm"], c["task"])
        calls[k].append(c)
        if c["n_tools"] == 0:
            p = pred[k]
            p[0] += 1; p[1] += c["prompt"] - c["cached"]; p[2] += c["cached"]; p[3] += c["completion"]; p[4] += c["reasoning"] or 0
    for k in calls:
        calls[k].sort(key=lambda c: c["i"])
    feat = {}
    for k, t in tp.items():
        p = pred.get(k, [0, 0, 0, 0, 0])
        feat[k] = [t["n_ok"], t["fresh"], t["cached"], t["completion"], t["reasoning"], p[0], p[1], p[2], p[3], p[4],
                   1 if t["success"] else 0, t["seconds"], t["latency_sum"], t["steps"], t["prompt"]]
    return tp, calls, feat


class Contrast:
    """Matched (model, task) pairs of arm A against arm B, with scenario-clustered bootstrap draws shared by every statistic."""

    def __init__(self, tp, feat, model, A, B, boot=B_DEFAULT, seed=SEED, keep=None):
        self.model, self.A, self.B, self.boot = model, A, B, boot
        tasks = sorted(t for (m, a, t) in tp if m == model and a == A and (model, B, t) in tp)
        if keep is not None:
            tasks = [t for t in tasks if keep(tp[(model, A, t)], tp[(model, B, t)])]
        self.tasks = tasks
        self.tA = [tp[(model, A, t)] for t in tasks]
        self.tB = [tp[(model, B, t)] for t in tasks]
        self.fA = [feat[(model, A, t)] for t in tasks]
        self.fB = [feat[(model, B, t)] for t in tasks]
        scen = sorted({t.split("_")[0] for t in tasks})
        self.scen = scen
        sidx = {s: i for i, s in enumerate(scen)}
        self.sidx = sidx
        self.by_scen = [[] for _ in scen]
        for j, t in enumerate(tasks):
            self.by_scen[sidx[t.split("_")[0]]].append(j)
        nf = len(FEATS)
        self.SA = [[0.0] * nf for _ in scen]
        self.SB = [[0.0] * nf for _ in scen]
        for j, t in enumerate(tasks):
            s = sidx[t.split("_")[0]]
            for i in range(nf):
                self.SA[s][i] += self.fA[j][i]; self.SB[s][i] += self.fB[j][i]
        rnd = random.Random(seed)
        G = len(scen)
        self.draws = [[rnd.randrange(G) for _ in range(G)] for _ in range(boot)]
        self._tot = None

    def tot(self):
        if self._tot is None:
            nf = len(FEATS)
            TA, TB = [], []
            for d in self.draws:
                a = [0.0] * nf; b = [0.0] * nf
                for s in d:
                    sa, sb = self.SA[s], self.SB[s]
                    for i in range(nf):
                        a[i] += sa[i]; b[i] += sb[i]
                TA.append(a); TB.append(b)
            self._tot = (TA, TB)
        return self._tot

    def point(self):
        nf = len(FEATS)
        return ([sum(v[i] for v in self.fA) for i in range(nf)], [sum(v[i] for v in self.fB) for i in range(nf)])

    def stat(self, f):
        """f(totA, totB) -> float for sums over the matched tasks. Returns (estimate, lo, hi) with a scenario-clustered 95% percentile interval."""
        pa, pb = self.point()
        est = f(pa, pb)
        TA, TB = self.tot()
        vs = []
        for a, b in zip(TA, TB):
            try:
                v = f(a, b)
            except ZeroDivisionError:
                continue
            if v == v and abs(v) != float("inf"):
                vs.append(v)
        vs.sort()
        if not vs:
            return (est, float("nan"), float("nan"))
        return (est, vs[int(.025 * len(vs))], vs[max(0, int(.975 * len(vs)) - 1)])

    def task_stat(self, f, subset=None):
        """f(list_of_task_indices) -> float, bootstrapped by resampling scenarios with the stored draws. subset: restrict to these task indices (membership fixed)."""
        sub = None if subset is None else set(subset)
        bs = [[j for j in js if sub is None or j in sub] for js in self.by_scen]
        allj = [j for js in bs for j in js]
        est = f(allj)
        vs = []
        for d in self.draws:
            idx = [j for s in d for j in bs[s]]
            if not idx:
                continue
            try:
                v = f(idx)
            except ZeroDivisionError:
                continue
            if v == v and abs(v) != float("inf"):
                vs.append(v)
        vs.sort()
        return (est, vs[int(.025 * len(vs))], vs[max(0, int(.975 * len(vs)) - 1)]) if vs else (est, float("nan"), float("nan"))

    def bills(self, r=R_REF, w=W_REF):
        return [bill_vec(v, r, w) for v in self.fA], [bill_vec(v, r, w) for v in self.fB]


def fmt(t, d=3):
    e, lo, hi = t
    return f"{e:.{d}f} [{lo:.{d}f}, {hi:.{d}f}]"


def label(e, lo, hi):
    if hi < 1: return "resolved cheaper"
    if lo > 1: return "resolved dearer"
    return "point cheaper, unresolved" if e < 1 else "point dearer, unresolved"


def dump(name, obj):
    json.dump(obj, open(f"{OUT}/{name}", "w"), indent=1, default=float)


def shap3(P0, h0, O0, P1, h1, O1, r=R_REF, w=W_REF):
    """Shapley split of log b1 - log b0 over P (prompt/request), h (cache-hit share), O (output/request); b = P(1-h(1-r)) + wO."""
    import itertools
    b = lambda P, h, O: P * (1 - h * (1 - r)) + w * O
    f0 = (P0, h0, O0); f1 = (P1, h1, O1); tot = [0.0, 0.0, 0.0]
    for perm in itertools.permutations(range(3)):
        cur = list(f0)
        for i in perm:
            before = math.log(b(*cur)); cur[i] = f1[i]; tot[i] += math.log(b(*cur)) - before
    return [t / 6 for t in tot]


def mult_parts(a, b):
    """log-factors of arm-A totals over arm-B totals: requests, prompt, cache, output (main requests), predictor overhead; sum = log bill ratio."""
    def side(x):
        nmain = x[FI["n"]] - x[FI["pn"]]
        fresh = x[FI["fresh"]] - x[FI["pfresh"]]; cached = x[FI["cached"]] - x[FI["pcached"]]; comp = x[FI["comp"]] - x[FI["pcomp"]]
        prompt = fresh + cached
        return nmain, prompt / nmain, cached / prompt, comp / nmain, fresh + R_REF * cached + W_REF * comp, bill_vec(x)
    nA, PA, hA, OA, mbA, tA = side(a); nB, PB, hB, OB, mbB, tB = side(b)
    sP, sh, sO = shap3(PB, hB, OB, PA, hA, OA)
    return {"requests": math.log(nA / nB), "prompt": sP, "cache": sh, "output": sO, "predictor_overhead": math.log((tA / mbA) / (tB / mbB)), "total": math.log(tA / tB)}
