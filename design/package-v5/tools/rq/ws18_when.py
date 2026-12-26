"""AUTH-101: when could the names of other tools be shown, what would it cost, which missing tools would it have covered? Simulation on version 3's stored runs (279 tasks per model, WS14 and WS15). Offline.
Ways:  S names at the start (apps of the start list)   L names of an app in the answer of its login   R after the first refusal of a call   F after the first search   D end: when the agent wants to finish
Cost = tokens of the names, new once and cached afterwards, output none; 4 characters per token. Covered = a needed tool, not in the list and never used, whose name would have been shown."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, compare_check as CC
NEED = {t: s for t, (s, n) in C.need().items()}; ALL = collections.defaultdict(set)
for (s, m, t), r in C.S.items():
    for n in r["dec"]: ALL[n.split("__")[0]].add(n)
    for x in r["steps"]:
        for q in x["res"]:
            for n in q.get("shown") or []: ALL[n.split("__")[0]].add(n)
for k in ("supervisor", "tools"): ALL.pop(k, None)
print("tools known per app", {k: len(v) for k, v in ALL.items()}); BILL = {}
for r in CC.load([f.split("/trace/")[0] for g in ("runs-ws14", "runs-ws15") for f in glob.glob(f"{CC.L}{g}/sc*m3_rabk*/trace/calls.jsonl")]):
    for t, v in r[4].items(): BILL[r[0].split("/")[-1][2:4], t] = v[1]
size = lambda apps, dec: sum(len(n) + 2 for a in apps for n in ALL.get(a, ()) if n not in dec) / 4
for m in ("ds", "gl", "gp"):
    B = miss = runs = 0; cost = collections.Counter(); cov = collections.Counter(); covr = collections.defaultdict(set); mr = set(); fired = collections.Counter()
    for (s, mm, t), r in C.S.items():
        if mm != m or (m, t) not in BILL: continue
        runs += 1; B += BILL[m, t]; dec = set(r["dec"]); n = len(r["steps"]); cs = list(C.calls(r)); used = {C.opened(z, a) for _, z, a, _, b in cs if not b}
        apps0 = {x.split("__")[0] for x in dec if not x.endswith("__login")} & set(ALL); login = [(i, z.split("__")[0]) for i, z, a, _, b in cs if z.endswith("__login") and not b]; ref = next((i for i, z, a, _, b in cs if b), None); sea = next((i for i, z, *_ in cs if z == "tools__search"), None)
        upto = lambda i: {z.split("__")[0] for j, z, *_ in cs if j <= i} & set(ALL)
        W = {"S": [(0, apps0)], "L": [(i, {a}) for i, a in {a: (i, a) for i, a in reversed(login)}.values()], "R": [(ref, upto(ref))] if ref is not None else [], "F": [(sea, upto(sea))] if sea is not None else [], "D": [(n - 1, upto(n))]}
        gone = {x for x in NEED.get(t, ()) if x not in dec and x not in used}; miss += len(gone); mr |= {t} if gone else set()
        for k, v in W.items():
            fired[k] += bool(v); sh = set()
            for i, a in v: cost[k] += size(a, dec) * (1 + .08 * max(0, n - 1 - i)); sh |= {x for y in a for x in ALL[y]}
            cov[k] += len(gone & sh); covr[k] |= {t} if gone & sh else set()
    print(f"{m}: {runs} runs, needed tools never reached {miss} in {len(mr)} runs")
    for k, w in (("S", "at the start"), ("L", "at the login of an app"), ("R", "after the first refused call"), ("F", "after the first search"), ("D", "when it wants to finish")): print(f"     {w:30} shown in {fired[k]:3} runs | cost {100 * cost[k] / B:4.1f}% of the bill | would show {cov[k]:3} of {miss} missing tools, in {len(covr[k])} runs")
