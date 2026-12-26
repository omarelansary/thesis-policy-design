#!/usr/bin/env python3
"""Are two sets of stored runs comparable? Must be run before any bill or solved count of one is set against the other (RESEARCH-PRINCIPLES rule 13; made after the held-out savings of version 3 were reported from runs of different days, WD-215).
  compare_check.py inventory                         dates and cache loss of every stored arm
  compare_check.py A='<glob of run dirs>' B='<glob>'  the check; exit 1 if something is not comparable
Checks: same days; same share of already sent text billed as new (server cache); same tasks; each task once; same model. Prints the bill ratio on the common tasks as measured and with an even cache (text already in the request counts as cached from the third request on), and in addition with nothing carried over from other tasks or earlier runs (first request of a task all new; added after WS20, where version 3 found its start texts in the cache from its own older runs, WD-232)."""
import collections, glob, json, multiprocessing as mp, os, re, sys
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"


def one(d):
    T = collections.defaultdict(list); ts = []; mod = set()
    for l in open(d + "/trace/calls.jsonl"):
        try: r = json.loads(l)
        except ValueError: continue
        if r.get("status") == "ok": T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0)); ts.append(r.get("ts", "")); mod.add(r.get("model"))
    out = {}
    for t, q in T.items():
        a = b = sent = lost = z = fp = fc = 0
        for i, (p, c, o, n) in enumerate(q):
            a += p - c + .08 * c + 4 * o; e = max(c, min(p, q[i - 1][0])) if i >= 2 else c; b += p - e + .08 * e + 4 * o
            if i == 0 or n == 0 or q[i - 1][3] == 0: fp += p; fc += c; e = 0
            z += p - e + .08 * e + 4 * o
            if i: sent += q[i - 1][0]; lost += max(0, min(p, q[i - 1][0]) - c)
        out[t] = (a, b, sent, lost, z, fp, fc)
    return d, min(ts, default=""), max(ts, default=""), sorted(map(str, mod)), out


def load(ds):
    with mp.get_context("fork").Pool(4) as p: return p.map(one, ds, chunksize=8)


def check(A, B):
    bad = []; S = {}
    for n, g in (A, B):
        R = load([d for d in sorted(glob.glob(g if g.startswith("/") else L + g)) if os.path.exists(d + "/trace/calls.jsonl")]); X = {}; tw = []
        for r in R:
            for t, v in r[4].items(): tw += [t] if t in X else []; X[t] = v
        if not X: sys.exit(f"{n}: no runs under {g}")
        se = sum(v[2] for v in X.values()); S[n] = dict(first=min(r[1] for r in R if r[1])[:10], last=max(r[2] for r in R)[:10], model={m for r in R for m in r[3]}, X=X, lost=100 * sum(v[3] for v in X.values()) / max(1, se), start=100 * sum(v[6] for v in X.values()) / max(1, sum(v[5] for v in X.values()))); print(f"{n}: {len(R)} dirs, {len(X)} tasks, {S[n]['first']} to {S[n]['last']}, already sent text billed as new {S[n]['lost']:.1f}%, start text already cached {S[n]['start']:.0f}%, model {sorted(S[n]['model'])}")
        if tw: bad.append(f"{n}: {len(tw)} tasks run more than once")
    a, b = S[A[0]], S[B[0]]; K = set(a["X"]) & set(b["X"])
    if a["model"] != b["model"]: bad.append("different models")
    if a["first"] > b["last"] or b["first"] > a["last"]: bad.append("no common day")
    if abs(a["lost"] - b["lost"]) > 1.5: bad.append(f"cache loss differs by {abs(a['lost'] - b['lost']):.1f} points")
    if len(K) < max(len(a["X"]), len(b["X"])): print(f"note: {len(K)} common tasks, only in {A[0]} {len(a['X']) - len(K)}, only in {B[0]} {len(b['X']) - len(K)}")
    if K:
        r = [sum(a["X"][t][j] for t in K) / sum(b["X"][t][j] for t in K) - 1 for j in (0, 1, 4)]; print(f"bill {A[0]} against {B[0]} on {len(K)} tasks: measured {r[0]:+.1%}, even cache {r[1]:+.1%}, even cache and nothing carried over from other tasks {r[2]:+.1%}")
        if abs(r[0] - r[1]) > .03: bad.append(f"the server's cache moves the result by {100 * abs(r[0] - r[1]):.0f} points: report both")
        if abs(a["start"] - b["start"]) > 10: bad.append(f"start text found in the cache {a['start']:.0f}% against {b['start']:.0f}%: earlier runs of the same text help one side; report the bill with nothing carried over")
    print("COMPARABLE" if not bad else "NOT COMPARABLE AS IT IS: " + "; ".join(bad)); return not bad


def inventory():
    G = {}
    for d, a, b, m, X in load([f.split("/trace/")[0] for f in glob.glob(L + "runs*/*/trace/calls.jsonl")]):
        if not a: continue
        r, x = d.split("/")[-2:]; k = (r, x[:4], next((z for z in x.split("-") if re.match(r"(a|m|v)\d|pol|slim", z)), "other")); g = G.setdefault(k, ["9", "", 0, 0, 0]); g[0] = min(g[0], a[:10]); g[1] = max(g[1], b[:10]); g[2] += len(X); g[3] += sum(v[2] for v in X.values()); g[4] += sum(v[3] for v in X.values())
    for k in sorted(G): g = G[k]; print(*k, g[0], "to", g[1], "runs", g[2], f"lost {100 * g[4] / max(1, g[3]):.1f}%")


if __name__ == "__main__":
    if sys.argv[1:] == ["inventory"]: inventory()
    elif len(sys.argv) == 3: sys.exit(0 if check(*[a.split("=", 1) for a in sys.argv[1:]]) else 1)
    else: sys.exit(__doc__)
