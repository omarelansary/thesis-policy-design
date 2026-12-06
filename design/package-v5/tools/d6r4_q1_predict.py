"""D6 round 4, Q1 and calibration: how much of the between-session variation of session length L, distinct tools called U, the unused share of the exposed catalogue, the definitions share of the bill, the hindsight saving share and the number of definition-change events is explained by variables known at the START of a session, out of sample.
Unit: top-level session records of FreeInference (per-provider null policy). Targets on the log scale where counts (ln L, ln(1+U), ln(1+events)); the others as shares.
Predictor sets (all known before the first request is answered; names are cumulative):
  M0 train mean | M1 harness | M2 + first model, provider | M3 + first-request catalogue and context (ln D0, ln exposed names, ln user tokens, ln system tokens, ln prompt, cached share of the first request) | M4 + clock (hour, weekday) and idle time since the account's previous session | M5 + account history (running means over the account's EARLIER sessions of ln L, ln(1+U), unused share, definitions share; number of earlier sessions)
Splits: TIME (train: first 12 weekly files, test: last 4), ACCOUNT (train: accounts with even sha256('r4|'+uid), test: odd; all weeks), BOTH (train: early weeks and train accounts; test: late weeks and held-out accounts). Parameters, ridge penalty (fixed 1.0), and residual quantiles come from the training sessions only; account history for a test session uses only earlier sessions of that account (information available at its start).
Reports per target, split, model: out-of-sample R2 against the train mean (account-bootstrap 95% interval over test accounts), coverage of the 80% prediction interval (train residual quantiles) and its median width as a ratio (log scale: exp(width)).
Run: python3 -I design/package-v5/tools/d6r4_q1_predict.py   (needs numpy: the isolated environment)"""
import hashlib
import math
import sys

import numpy as np

sys.path.insert(0, "design/package-v5/tools")
from d6r4_common import load

TRAIN_WK = 12


def acc_half(u):
    return int(hashlib.sha256(("r4|" + u).encode()).hexdigest(), 16) % 2


def features(rows):
    """add start-of-session features and running account history; rows are top-level sessions sorted by start"""
    rows.sort(key=lambda r: r["start"])
    hist = {}
    last_end = {}
    for r in rows:
        u = r["uid"]
        h = hist.setdefault(u, {"n": 0, "lL": 0.0, "lU": 0.0, "un": 0.0, "dshare": 0.0})
        r["h_n"] = h["n"]
        r["h_lL"] = h["lL"] / h["n"] if h["n"] else None
        r["h_lU"] = h["lU"] / h["n"] if h["n"] else None
        r["h_un"] = h["un"] / h["n"] if h["n"] else None
        r["h_ds"] = h["dshare"] / h["n"] if h["n"] else None
        r["gap_h"] = max(0.0, (r["start"] - last_end[u]) / 3.6e6) if u in last_end and r["start"] and last_end[u] else None
        # outcomes
        r["y_lL"] = math.log(r["L"])
        r["y_lU"] = math.log1p(r["U"])
        r["y_un"] = (r["Nu"] / r["Nx"]) if r["Nx"] else None
        r["y_ds"] = (r["defbill"] / r["bill"]) if r["bill"] > 0 else None
        r["y_t1"] = (r["S_static"] / r["bill"]) if r["bill"] > 0 else None
        r["y_ev"] = math.log1p(r["evn"])
        h["n"] += 1
        h["lL"] += r["y_lL"]
        h["lU"] += r["y_lU"]
        h["un"] += r["y_un"] if r["y_un"] is not None else 0.0
        h["dshare"] += r["y_ds"] if r["y_ds"] is not None else 0.0
        if r["end"]:
            last_end[u] = max(last_end.get(u, 0), r["end"])
    return rows


def design(rows, tr, level):
    """design matrix for model level 0..5 (levels cumulative). Categorical levels learned on tr."""
    cols = []
    names = []

    def cat(key, minn=30):
        from collections import Counter
        c = Counter(r[key] for r in tr)
        keep = [k for k, v in c.items() if v >= minn]
        for k in sorted(keep, key=str):
            cols.append(np.array([1.0 if r[key] == k else 0.0 for r in rows]))
            names.append(f"{key}={k}")

    cols.append(np.ones(len(rows)))
    names.append("const")
    if level >= 1:
        cat("harness")
    if level >= 2:
        cat("model")
        cat("prov")
    if level >= 3:
        mean_cs = np.mean([r["cs0"] for r in tr if r["cs0"] is not None])
        for key in ("D0", "n0", "user0", "sys0", "p0"):
            cols.append(np.array([math.log1p(r[key] or 0) for r in rows]))
        cols.append(np.array([r["cs0"] if r["cs0"] is not None else mean_cs for r in rows]))
        cols.append(np.array([1.0 if r["cs0"] is None else 0.0 for r in rows]))
    if level >= 4:
        import datetime
        hr = np.array([(datetime.datetime.fromtimestamp((r["start"] or 0) / 1000, datetime.timezone.utc).hour) for r in rows], dtype=float)
        wd = np.array([(datetime.datetime.fromtimestamp((r["start"] or 0) / 1000, datetime.timezone.utc).weekday()) for r in rows], dtype=float)
        cols += [np.sin(2 * np.pi * hr / 24), np.cos(2 * np.pi * hr / 24), (wd >= 5).astype(float)]
        mg = np.mean([math.log1p(r["gap_h"]) for r in tr if r["gap_h"] is not None])
        cols.append(np.array([math.log1p(r["gap_h"]) if r["gap_h"] is not None else mg for r in rows]))
        cols.append(np.array([1.0 if r["gap_h"] is None else 0.0 for r in rows]))
    if level >= 5:
        for key in ("h_lL", "h_lU", "h_un", "h_ds"):
            m = np.mean([r[key] for r in tr if r[key] is not None])
            cols.append(np.array([r[key] if r[key] is not None else m for r in rows]))
        cols.append(np.array([math.log1p(r["h_n"]) for r in rows]))
        cols.append(np.array([1.0 if r["h_n"] == 0 else 0.0 for r in rows]))
    X = np.column_stack(cols)
    return X


def fit_predict(rows_tr, rows_te, ytr, level):
    allr = rows_tr + rows_te
    X = design(allr, rows_tr, level)
    Xtr, Xte = X[: len(rows_tr)], X[len(rows_tr):]
    mu = Xtr.mean(0)
    sd = Xtr.std(0)
    sd[sd == 0] = 1
    mu[0], sd[0] = 0, 1
    Z = lambda A: (A - mu) / sd
    A = Z(Xtr)
    lam = np.eye(A.shape[1]) * 1.0
    lam[0, 0] = 0
    beta = np.linalg.solve(A.T @ A + lam, A.T @ ytr)
    return Z(Xtr) @ beta, Z(Xte) @ beta


def evaluate(rows, target, split, models=(0, 1, 2, 3, 4, 5), B=300):
    use = [r for r in rows if r[target] is not None and r["bill"] > 0]
    if split == "TIME":
        tr = [r for r in use if r["wk"] < TRAIN_WK]
        te = [r for r in use if r["wk"] >= TRAIN_WK]
    elif split == "ACCOUNT":
        tr = [r for r in use if acc_half(r["uid"]) == 0]
        te = [r for r in use if acc_half(r["uid"]) == 1]
    else:
        tr = [r for r in use if r["wk"] < TRAIN_WK and acc_half(r["uid"]) == 0]
        te = [r for r in use if r["wk"] >= TRAIN_WK and acc_half(r["uid"]) == 1]
    ytr = np.array([r[target] for r in tr])
    yte = np.array([r[target] for r in te])
    base = ytr.mean()
    accs = sorted({r["uid"] for r in te})
    idx = {a: i for i, a in enumerate(accs)}
    ai = np.array([idx[r["uid"]] for r in te])
    out = []
    rng = np.random.default_rng(1)
    for lv in models:
        ptr, pte = fit_predict(tr, te, ytr, lv)
        res_tr = ytr - ptr
        q10, q90 = np.quantile(res_tr, [0.1, 0.9])
        sse = (yte - pte) ** 2
        sst = (yte - base) ** 2
        s1 = np.bincount(ai, weights=sse, minlength=len(accs))
        s0 = np.bincount(ai, weights=sst, minlength=len(accs))
        r2 = 1 - s1.sum() / s0.sum()
        bs = []
        for _ in range(B):
            pick = rng.integers(0, len(accs), len(accs))
            bs.append(1 - s1[pick].sum() / s0[pick].sum())
        lo, hi = np.quantile(bs, [0.025, 0.975])
        cov = np.mean((yte - pte >= q10) & (yte - pte <= q90))
        out.append((lv, r2, lo, hi, cov, q90 - q10))
    return len(tr), len(te), len({r["uid"] for r in tr}), len(accs), out


def main():
    rows = [r for r in load() if r["top"]]
    rows = features(rows)
    print(f"top-level sessions {len(rows)}; accounts {len({r['uid'] for r in rows})}; train weeks < {TRAIN_WK}")
    print("D0 against the session's own definition tokens: share of sessions whose definition tokens never change (Dmin = Dmax): %.3f; share with at least one definition-change event: %.3f; median ln(Dmax/Dmin): %.3f; correlation of ln D0 with ln session-median D: %.3f" % (
        np.mean([r["Dmin"] == r["Dmax"] for r in rows if r["Dmax"] > 0]), np.mean([r["evn"] > 0 for r in rows]), np.median([math.log(r["Dmax"] / r["Dmin"]) for r in rows if r["Dmin"] > 0]),
        np.corrcoef([math.log(r["D0"]) for r in rows if r["D0"] > 0 and r["Dmed"] > 0], [math.log(r["Dmed"]) for r in rows if r["D0"] > 0 and r["Dmed"] > 0])[0, 1]))
    labels = {0: "M0 mean", 1: "M1 harness", 2: "M2 +model,prov", 3: "M3 +first request", 4: "M4 +clock,idle", 5: "M5 +account history"}
    tl = {"y_lL": "ln L (requests per session)", "y_lU": "ln(1+U) (distinct tools called)", "y_un": "unused share of exposed names", "y_ds": "definitions share of the session bill", "y_t1": "hindsight static-subset saving, share of session bill", "y_ev": "ln(1+definition-change events)"}
    for t, lab in tl.items():
        print(f"\n== target: {lab} ==")
        for sp in ("TIME", "ACCOUNT", "BOTH"):
            ntr, nte, atr, ate, out = evaluate(rows, t, sp)
            print(f"  split {sp}: train sessions {ntr} ({atr} accounts), test sessions {nte} ({ate} accounts)")
            for lv, r2, lo, hi, cov, w in out:
                wtxt = f"{math.exp(w):.1f}x" if t in ("y_lL", "y_lU", "y_ev") else f"{w:.2f}"
                print(f"    {labels[lv]}: R2 {r2:+.3f} ({lo:+.3f} to {hi:+.3f}); 80% interval coverage {cov:.2f}; median width {wtxt}")
    # in-sample between-account share of variance
    print("\n== in-sample: share of the variance of each target that lies between accounts, and between harness x account cells (one-way ANOVA R2, all top-level sessions) ==")
    for t, lab in tl.items():
        use = [r for r in rows if r[t] is not None and r["bill"] > 0]
        for keyf, kn in ((lambda r: r["uid"], "account"), (lambda r: (r["uid"], r["harness"]), "account x harness")):
            import collections
            g = collections.defaultdict(list)
            for r in use:
                g[keyf(r)].append(r[t])
            y = np.array([r[t] for r in use])
            ssw = sum(((np.array(v) - np.mean(v)) ** 2).sum() for v in g.values())
            sst = ((y - y.mean()) ** 2).sum()
            k = len(g)
            adj = 1 - (ssw / (len(y) - k)) / (sst / (len(y) - 1))
            print(f"  {lab} | {kn}: {len(g)} groups; R2 {1 - ssw / sst:.3f}, adjusted {adj:.3f}")


if __name__ == "__main__":
    main()
