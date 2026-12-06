"""D6 round 4, selection without predicting session length (mandate 2b) and Q2: an observational analogue of the lead's selection analysis on FreeInference, with the three splits (time, account, both).
Arms (bill units of the proxy; per-provider null policy): EXPOSE = what was logged; DEFER = append-only exposure of the same trajectory: each exposed name's definition is paid from the request of its first call onward (S_append in the session table = the definitions bill saved), plus a discovery overhead of k request-bills per distinct exposed tool called (k x Ue x mean request bill of the session), k in {0.25, 0.5, 1, 2, 4}. The overhead constant is NOT measured in these logs; the results are shown as a function of k and as break-even k*. The trajectory (calls, requests, output) is held fixed: the arms differ only in the definition and discovery terms; accuracy and behaviour effects are not in this analogue (they are the lead's and need runs).
Net_i(k) = S_append_i - k Ue_i bbar_i. Oracle = sum of max(0, Net_i) (hindsight per session). Rules (decided from information available when they are applied; parameters from training sessions only):
  DIST-GLOBAL: one arm for all sessions: DEFER iff the training mean Net > 0.
  DIST-HARNESS: per harness (the deployment-level unit here): DEFER iff the harness's training mean Net > 0 (fallback: global).
  DIST-HARNESS-CAUTIOUS: DEFER iff the lower 90% account-bootstrap bound of the harness's training mean Net/bbar-normalised saving is > 0 (conservative default = EXPOSE).
  ACCOUNT-HISTORY: DEFER iff the mean Net over the account's EARLIER sessions (any time before this session) > 0; first sessions use DIST-HARNESS.
  SESSION-PREDICT: ridge regression of Net_i/bill_i on the start-of-session features of d6r4_q1_predict (M3 = harness, model, first-request catalogue and context; M5 adds account history); DEFER iff the prediction is > 0.
Fixed arms: ALWAYS-EXPOSE (0), ALWAYS-DEFER. All savings are shares of the test sessions' total bill; account bootstrap over test accounts (300) for the 95% interval of rule minus best fixed arm (hindsight best on the same test set) and rule minus ALWAYS-EXPOSE.
Run: python3 -I design/package-v5/tools/d6r4_selection.py   (numpy: the isolated environment)"""
import collections
import math
import sys

import numpy as np

sys.path.insert(0, "design/package-v5/tools")
from d6r4_common import load
from d6r4_q1_predict import features, fit_predict, acc_half, TRAIN_WK

KS = (0.25, 0.5, 1.0, 2.0, 4.0)


def prep(rows):
    out = []
    for r in rows:
        if r["bill"] <= 0 or r["n"] < 1:
            continue
        r["bbar"] = r["bill"] / r["n"]
        r["Ue"] = r["Nx"] - r["Nu"]
        out.append(r)
    return out


CORE_K = int(sys.argv[1]) if len(sys.argv) > 1 else 0


def net(r, k):
    """CORE_K = 0: every called exposed tool is discovered (overhead k request-bills each). CORE_K > 0: the account's CORE_K most used tools in EARLIER sessions of the same harness are always exposed (no discovery overhead, no saving on them)."""
    if CORE_K == 0:
        return r["S_append"] - k * r["Ue"] * r["bbar"]
    return r["core_S"] - k * r["core_O"] * r["bbar"]


def SS(r):
    return r["S_append"] if not CORE_K else r["core_S"]


def OO(r):
    return r["Ue"] * r["bbar"] if not CORE_K else r["core_O"] * r["bbar"]


def add_core(rows, K):
    hist = collections.defaultdict(lambda: collections.defaultdict(lambda: collections.defaultdict(int)))
    for r in sorted(rows, key=lambda r: r["start"]):
        H = hist[r["uid"]][r["harness"]]
        core = {t for _, t in sorted(((v, t) for t, v in H.items()), reverse=True)[:K]}
        called = set(r["names"]) & set(r["exposed"])
        r["core_S"] = sum(v for t, v in r["pre"].items() if t not in core)
        r["core_O"] = len(called - core)
        for t in r["names"]:
            H[t] += 1


def split(rows, which):
    if which == "TIME":
        return [r for r in rows if r["wk"] < TRAIN_WK], [r for r in rows if r["wk"] >= TRAIN_WK]
    if which == "ACCOUNT":
        return [r for r in rows if acc_half(r["uid"]) == 0], [r for r in rows if acc_half(r["uid"]) == 1]
    return [r for r in rows if r["wk"] < TRAIN_WK and acc_half(r["uid"]) == 0], [r for r in rows if r["wk"] >= TRAIN_WK and acc_half(r["uid"]) == 1]


def boot_diff(te, dec_a, dec_b, k, B=300):
    """95% interval of (saving of decisions a - saving of decisions b) as a share of the test bill, account bootstrap"""
    accs = sorted({r["uid"] for r in te})
    ix = {a: i for i, a in enumerate(accs)}
    d = np.zeros(len(accs))
    tot = np.zeros(len(accs))
    for r, a, b in zip(te, dec_a, dec_b):
        n = net(r, k)
        d[ix[r["uid"]]] += (n if a else 0.0) - (n if b else 0.0)
        tot[ix[r["uid"]]] += r["bill"]
    rng = np.random.default_rng(1)
    bs = []
    for _ in range(B):
        p = rng.integers(0, len(accs), len(accs))
        bs.append(d[p].sum() / tot[p].sum())
    return d.sum() / tot.sum(), np.quantile(bs, 0.025), np.quantile(bs, 0.975)


def main():
    rows = prep(features([r for r in load() if r["top"]]))
    if CORE_K:
        add_core(rows, CORE_K)
        print(f"CORE of the account's {CORE_K} most used earlier tools (same harness) always exposed; overhead only for called tools outside it")
    tb = sum(r["bill"] for r in rows)
    print(f"top-level sessions with a bill: {len(rows)}; accounts {len({r['uid'] for r in rows})}")
    print(f"pooled (all sessions): hindsight static-subset saving {100 * sum(r['S_static'] for r in rows) / tb:.2f}% of the bill; deferral saving before overhead {100 * sum(SS(r) for r in rows) / tb:.2f}%; overhead per unit k {100 * sum(OO(r) for r in rows) / tb:.2f}% of the bill; break-even k* (pooled) {sum(SS(r) for r in rows) / sum(OO(r) for r in rows):.2f}")
    # break-even k by harness, in train/test halves: persistence of the regime variable
    print("\n== break-even k* = sum S_append / sum(Ue bbar) by harness (harnesses with >= 300 sessions): first 12 weeks | last 4 weeks | train accounts | held-out accounts ==")
    byh = collections.Counter(r["harness"] for r in rows)
    for h, n in byh.most_common():
        if n < 300:
            continue
        v = []
        for f in (lambda r: r["wk"] < TRAIN_WK, lambda r: r["wk"] >= TRAIN_WK, lambda r: acc_half(r["uid"]) == 0, lambda r: acc_half(r["uid"]) == 1):
            s = [r for r in rows if r["harness"] == h and f(r)]
            den = sum(OO(r) for r in s)
            v.append(f"{sum(SS(r) for r in s) / den:.2f} (n={len(s)})" if den > 0 and s else "n/a")
        print(f"  {h}: " + " | ".join(v))
    # rank persistence
    hs = [h for h, n in byh.items() if n >= 300]
    def kstar(h, f):
        s = [r for r in rows if r["harness"] == h and f(r)]
        den = sum(OO(r) for r in s)
        return sum(SS(r) for r in s) / den if den > 0 else None
    a = [(kstar(h, lambda r: r["wk"] < TRAIN_WK), kstar(h, lambda r: r["wk"] >= TRAIN_WK)) for h in hs]
    a = [x for x in a if x[0] and x[1]]
    b = [(kstar(h, lambda r: acc_half(r["uid"]) == 0), kstar(h, lambda r: acc_half(r["uid"]) == 1)) for h in hs]
    b = [x for x in b if x[0] and x[1]]
    rc = lambda xs: float(np.corrcoef([math.log(x[0]) for x in xs], [math.log(x[1]) for x in xs])[0, 1])
    print(f"  correlation of ln k* across harnesses ({len(a)}): early vs late weeks {rc(a):.2f}; train vs held-out accounts {rc(b):.2f}")
    print("\n== dispersion of k* across accounts (accounts with >= 20 sessions) ==")
    byacc = collections.defaultdict(list)
    for r in rows:
        byacc[r["uid"]].append(r)
    ak = []
    for u, v in byacc.items():
        if len(v) >= 20:
            den = sum(OO(r) for r in v)
            if den > 0:
                ak.append((sum(SS(r) for r in v) / den, sum(r["bill"] for r in v)))
    ks_ = sorted(x[0] for x in ak)
    q = lambda p: ks_[int(p * (len(ks_) - 1))]
    tbill = sum(x[1] for x in ak)
    print(f"  accounts {len(ak)}: k* p10 {q(.1):.2f}, p25 {q(.25):.2f}, median {q(.5):.2f}, p75 {q(.75):.2f}, p90 {q(.9):.2f}; share of these accounts' bill held by accounts with k* above 0.5: {sum(x[1] for x in ak if x[0] > 0.5) / tbill:.2f}, above 1: {sum(x[1] for x in ak if x[0] > 1) / tbill:.2f}, above 2: {sum(x[1] for x in ak if x[0] > 2) / tbill:.2f}")
    print("\n== k* and saving share by first-request definition tokens D0 (all sessions | first 12 weeks | last 4 | train accounts | held-out accounts) ==")
    bins = [(0, 5000), (5000, 10000), (10000, 20000), (20000, 26000), (26000, 10 ** 9)]
    for a, b in bins:
        out = []
        for f in (lambda r: True, lambda r: r["wk"] < TRAIN_WK, lambda r: r["wk"] >= TRAIN_WK, lambda r: acc_half(r["uid"]) == 0, lambda r: acc_half(r["uid"]) == 1):
            sub = [r for r in rows if a <= r["D0"] < b and f(r)]
            den = sum(OO(r) for r in sub)
            tb_ = sum(r["bill"] for r in sub)
            out.append(f"k* {sum(SS(r) for r in sub) / den:.2f}, saving {100 * sum(SS(r) for r in sub) / tb_:.1f}% (n={len(sub)}, {len({r['uid'] for r in sub})} acc)" if den > 0 and sub else "n/a")
        print(f"  D0 {a}-{b if b < 10 ** 8 else 'inf'}: " + " | ".join(out))
    for which in ("TIME", "ACCOUNT", "BOTH"):
        tr, te = split(rows, which)
        tbt = sum(r["bill"] for r in te)
        print(f"\n===== split {which}: train {len(tr)} sessions ({len({r['uid'] for r in tr})} accounts), test {len(te)} ({len({r['uid'] for r in te})} accounts); test sessions' bill {tbt:.3e} =====")
        # ridge predictors
        for lv, lab in ((3, "M3"), (5, "M5")):
            pass
        ytr = np.array([[net(r, k) / r["bill"] for k in KS] for r in tr])
        preds = {}
        for lv in (3, 5):
            cols = []
            for j in range(len(KS)):
                _, pte = fit_predict(tr, te, ytr[:, j], lv)
                cols.append(pte)
            preds[lv] = np.column_stack(cols)
        hist = collections.defaultdict(lambda: [0, 0.0])  # account -> [n earlier sessions, sum net per k] computed in time order below
        te_sorted = sorted(te, key=lambda r: r["start"])
        for j, k in enumerate(KS):
            tn = {r["harness"]: 0.0 for r in tr}
            sumn = collections.defaultdict(float)
            for r in tr:
                sumn[r["harness"]] += net(r, k)
            gl = sum(net(r, k) for r in tr)
            # cautious: account bootstrap lower bound per harness
            caut = {}
            for h in {r["harness"] for r in tr}:
                accsum = collections.defaultdict(lambda: [0.0, 0.0])
                for r in tr:
                    if r["harness"] == h:
                        accsum[r["uid"]][0] += net(r, k)
                        accsum[r["uid"]][1] += r["bill"]
                ks_ = list(accsum)
                rng = np.random.default_rng(1)
                vals = []
                for _ in range(200):
                    p = [ks_[i] for i in rng.integers(0, len(ks_), len(ks_))]
                    vals.append(sum(accsum[a][0] for a in p) / max(1e-9, sum(accsum[a][1] for a in p)))
                caut[h] = np.quantile(vals, 0.05) > 0
            # account history on test sessions (earlier sessions of the account from the full table, time-ordered)
            allrows = sorted([r for r in rows], key=lambda r: r["start"])
            run = collections.defaultdict(lambda: [0, 0.0])
            acc_dec = {}
            for r in allrows:
                st = run[r["uid"]]
                acc_dec[id(r)] = (st[1] / st[0] > 0) if st[0] > 0 else None
                st[0] += 1
                st[1] += net(r, k)
            dec = {"ALWAYS-DEFER": [True] * len(te), "ALWAYS-EXPOSE": [False] * len(te)}
            dec["DIST-GLOBAL"] = [gl > 0] * len(te)
            dec["DIST-HARNESS"] = [(sumn[r["harness"]] > 0) if r["harness"] in sumn else gl > 0 for r in te]
            dec["DIST-HARNESS-CAUTIOUS"] = [caut.get(r["harness"], False) for r in te]
            dec["ACCOUNT-HISTORY"] = [acc_dec[id(r)] if acc_dec[id(r)] is not None else dec["DIST-HARNESS"][i] for i, r in enumerate(te)]
            best_t, best_v = None, -1e30
            for tau in (0, 2000, 5000, 10000, 15000, 20000, 26000, 40000):
                v = sum(net(r, k) for r in tr if r["D0"] >= tau)
                if v > best_v:
                    best_t, best_v = tau, v
            dec["THRESHOLD-D0 (tau from train)"] = [r["D0"] >= best_t for r in te]
            thr_note = best_t
            dec["SESSION-PREDICT (M3)"] = list(preds[3][:, j] > 0)
            dec["SESSION-PREDICT (M5)"] = list(preds[5][:, j] > 0)
            sav = lambda d: sum(net(r, k) for r, x in zip(te, d) if x) / tbt
            orc = sum(max(0.0, net(r, k)) for r in te) / tbt
            best_fixed = "ALWAYS-DEFER" if sav(dec["ALWAYS-DEFER"]) > 0 else "ALWAYS-EXPOSE"
            fr = np.mean([net(r, k) > 0 for r in te])
            print(f"  k = {k}: sessions where DEFER is cheaper in hindsight {100 * fr:.0f}%; hindsight oracle saving {100 * orc:.2f}% of the test bill; best fixed arm ({best_fixed}) {100 * sav(dec[best_fixed]):.2f}%")
            for name in ("ALWAYS-DEFER", "DIST-GLOBAL", "DIST-HARNESS", "DIST-HARNESS-CAUTIOUS", "ACCOUNT-HISTORY", "THRESHOLD-D0 (tau from train)", "SESSION-PREDICT (M3)", "SESSION-PREDICT (M5)"):
                d = dec[name]
                p, lo, hi = boot_diff(te, d, dec[best_fixed], k)
                p2, lo2, hi2 = boot_diff(te, d, dec["ALWAYS-EXPOSE"], k)
                print(f"     {name}{' tau=' + str(thr_note) if name.startswith('THRESHOLD') else ''}: saving {100 * sav(d):+.2f}%; share of sessions deferred {100 * np.mean(d):.0f}%; minus best fixed {100 * p:+.2f} ({100 * lo:+.2f} to {100 * hi:+.2f}); minus always-expose {100 * p2:+.2f} ({100 * lo2:+.2f} to {100 * hi2:+.2f}); regret to oracle {100 * (orc - sav(d)):.2f} points")


if __name__ == "__main__":
    main()
