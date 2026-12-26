"""Prediction for a leaner version 5 (keep: stop, id help, defects; out: fresh prediction, names always in view). Offline, from stored runs; nothing is built.
 A bill top-down: version 4 minus its extra prediction and its longer start text   B solved: how often the two causes occur in all 279 tasks, how often version 4 solved such tasks   C size of a test that could show it"""
import collections, contextlib, io, json, random, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
with contextlib.redirect_stdout(io.StringIO()): import ws18_repairs as R
import ws17_census as C
BL = R.BL.R; OK = R.OK; MS = ("ds", "gl", "gp"); PARTS = ("new", "cached", "out", "pred new", "pred cached", "pred out"); PR = ("pred new", "pred cached", "pred out")
bill = lambda m, a, t: sum(BL[m, a, t][k] for k in PARTS); IDR = re.compile(r"The given [a-z_ ]+ does not (exist|belong)|with id [^ ]+ does not exist")
def look(ev):
    lk = ""; o = False
    for n, b, _, x, bad in ev:
        if n in R.W.ST and not bad and not any(z in lk for z in ([R.W.ST[n]] if isinstance(R.W.ST[n], str) else R.W.ST[n])): o = True
        lk += " " + n + " " + json.dumps(b)
    return o
print("A. bill per task, 60 tasks")
for m in MS:
    T = sorted(t for (x, a, t) in OK if x == m and a == "m4_rabk"); G = collections.defaultdict(list)
    for t in T:
        z = BL[m, "m4_rabk", t]; w = BL[m, "m3_rabk", t]; cut = sum(z[k] - w[k] for k in PR); st = (z["first prompt"] - w["first prompt"]) * (1 + .08 * (z["steps"] - 1)); G[t.split("_")[0]].append((bill(m, "m4_rabk", t), cut, st, bill(m, "m3_rabk", t)))
    P = [p for v in G.values() for p in v]; f = lambda P: (sum(p[0] - p[1] - p[2] for p in P) / sum(p[3] for p in P) - 1) * 100; r = random.Random(5); ks = sorted(G); b = sorted(f([p for k in r.choices(ks, k=len(ks)) for p in G[k]]) for _ in range(4000)); s3 = sum(p[3] for p in P)
    print(f"   {m}: version 4 {100 * (sum(p[0] for p in P) / s3 - 1):+.1f}% | without extra prediction {100 * (sum(p[0] - p[1] for p in P) / s3 - 1):+.1f}% | also without the start text {f(P):+.1f}% [{b[100]:+.0f}, {b[3899]:+.0f}]")
    for nm, sel in (("refused id in version 3", lambda ev: any(e[4] and IDR.search(e[3]) for e in ev)), ("no look before an action that cannot be undone in version 3", look)):
        S = [t for t in T if (m, "m3_rabk", t) in R.H and sel(R.H[m, "m3_rabk", t][1])]
        if S: print(f"      {nm}: {len(S)} runs, solved 3: {sum(OK[m, 'm3_rabk', t] for t in S)}, 4: {sum(OK[m, 'm4_rabk', t] for t in S)}; bill 4 against 3 {100 * (sum(bill(m, 'm4_rabk', t) for t in S) / sum(bill(m, 'm3_rabk', t) for t in S) - 1):+.0f}%; share of the whole version 3 bill {100 * sum(bill(m, 'm3_rabk', t) for t in S) / s3:.0f}%")
    N = [t for t in T if (m, "m3_rabk", t) in R.H and not look(R.H[m, "m3_rabk", t][1]) and not any(e[4] and IDR.search(e[3]) for e in R.H[m, "m3_rabk", t][1])]; print(f"      neither: {len(N)} runs, solved 3: {sum(OK[m, 'm3_rabk', t] for t in N)}, 4: {sum(OK[m, 'm4_rabk', t] for t in N)}")
print("B. all 279 tasks, version 3's stored runs")
Z = collections.defaultdict(collections.Counter)
for (src, m, t), r in C.S.items():
    if (src, m, t) not in C.ev: continue
    ok = bool(C.ev[src, m, t].get("success")); cs = list(C.calls(r)); lk = ""; blind = False
    for _, n, a, x, bad in cs:
        if n in R.W.ST and not bad and not any(z in lk for z in ([R.W.ST[n]] if isinstance(R.W.ST[n], str) else R.W.ST[n])): blind = True
        lk += " " + n + " " + str(a)
    idr = any(bad and IDR.search(x) for *_, x, bad in cs); z = Z[m]; z["runs"] += 1; z["solved"] += ok
    for k, v in (("blind", blind), ("refused id", idr), ("either", blind or idr)): z[k] += v; z[k + ", failed"] += v and not ok
for m in MS: print("  ", m, dict(Z[m]))
print("C. pairs of tasks needed to show a gain with 80% power, from the share of tasks that flip between two runs of version 3")
for m, fl in (("ds", 6 / 60), ("gl", 7 / 60), ("gp", 14 / 60)): print("  ", m, f"flip {fl:.0%}", {f"+{d} points": round(7.85 * fl / (d / 100) ** 2) for d in (2, 4, 6)})
print("D. chance part removed: tasks where today's version 3 had a refused id or no look; and tasks where its OLD run had one (chosen without today's runs)")
import glob, compare_check as CC
old = {(m, t): bool(C.ev[s, m, t].get("success")) for (s, m, t) in C.S if (s, m, t) in C.ev}; EV = {}; OB = {}
def flags(cs):
    lk = ""; b = i = False
    for n, a, x, bad in cs:
        if n in R.W.ST and not bad and not any(z in lk for z in ([R.W.ST[n]] if isinstance(R.W.ST[n], str) else R.W.ST[n])): b = True
        i |= bool(bad and IDR.search(x)); lk += " " + n + " " + a
    return b, i
for (s, m, t), r in C.S.items():
    if (s, m, t) in C.ev: EV[m, t] = flags([(n, str(a), x, bad) for _, n, a, x, bad in C.calls(r)])
for r in CC.load([f.split("/trace/")[0] for g in ("runs-ws14", "runs-ws15") for f in glob.glob(f"{CC.L}{g}/sc*m3_rabk*/trace/calls.jsonl")]):
    for t, v in r[4].items(): OB[r[0].split("/")[-1][2:4], t] = v[1]
for m in ("gl", "gp"):
    T = [t for (x, a, t) in OK if x == m and a == "m4_rabk"]; now = [t for t in T if any(flags([(n, json.dumps(b), x, bad) for n, b, _, x, bad in R.H[m, "m3_rabk", t][1]]))]; was = [t for t in T if any(EV.get((m, t), (0, 0)))]
    for nm, S in (("today's version 3", now), ("old version 3", was)): print(f"   {m} picked by {nm}: {len(S)} tasks | solved: old 3 {sum(old[m, t] for t in S)}, 3 today {sum(OK[m, 'm3_rabk', t] for t in S)}, version 4 {sum(OK[m, 'm4_rabk', t] for t in S)}")
print("E. share of version 3's bill (even cache, 279 tasks) in runs with a refused id / no look")
for m in MS:
    s = sum(v for (x, t), v in OB.items() if x == m); print("  ", m, "refused id", f"{sum(v for (x, t), v in OB.items() if x == m and EV.get((x, t), (0, 0))[1]) / s:.0%}", "no look", f"{sum(v for (x, t), v in OB.items() if x == m and EV.get((x, t), (0, 0))[0]) / s:.0%}", "tasks", sum(x == m for x, t in OB))
