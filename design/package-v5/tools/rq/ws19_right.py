"""INT-T-228: were the items of the helper's lists right? Reference = the calls of the same tool in SOLVED stored runs of the same task, any model and version (not the run the step comes from, which may be wrong or cut off). Added after the first count was read, because that count took ~/x and /home/name/x as different and compared with failed runs. Offline.
 done      the item was a successful change in a solved run
 harmless  a solved run tried it and was refused (for example already followed)
 extra     no solved run ever tried it
 missing   successful changes of the solved run closest to the list that the list does not hold"""
import collections, glob, json, pickle, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_ask as A
S = A.S; s = pickle.load(open(A.TMP, "rb")); X = {(m, t): i for m, t, x, a, i in s["equal"]}; T = {t for _, t in X}
KEEP = lambda k: k.endswith("_id") or "path" in k or k in ("email", "user_email", "phone_number", "amount", "comment", "rating")
def key(b): return tuple(sorted((k, re.sub(r"^(~|/home/[^/]+)/", "~/", str(v)).lower()) for k, v in b.items() if KEEP(k) and not isinstance(v, (list, dict))))
SOL = collections.defaultdict(list)
for l in open(S.C.P + "rq/ws16/live/steps.jsonl"):
    r = json.loads(l)
    if not r["ok"] or r["t"] not in T: continue
    g = collections.defaultdict(lambda: (set(), set()))
    for _, n, a, _, b in S.C.calls(r): g[n][bool(b)].add(key(S.obj(a)))
    SOL[r["t"]].append(g)
K = collections.defaultdict(collections.Counter); W = []; own = collections.defaultdict(collections.Counter)
src = [(c, m, t, r) for f in sorted(glob.glob(A.OUT + "test4-*.json")) for (g, m, t, c), r in json.load(open(f)) if g == "equal"]
for c, m, t, r in src:
    if "error" in r: continue
    k = K[c, m]; k["steps"] += 1; h = [S.obj(q["function"]["arguments"]) for q in r["calls"]]; h = [b for b in h if isinstance(b.get("for_each"), list) and b.get("name") and len(b["for_each"]) > 1]
    if not h: continue
    k["lists"] += len(h)
    for b in h:
        ref = [g[b["name"]] for g in SOL.get(t, []) if b["name"] in g and g[b["name"]][0]]
        if not ref: k["no solved run to compare"] += 1; continue
        I = [key({**S.obj(b.get("arguments")), **q}) for q in b["for_each"] if isinstance(q, dict)]; good = set().union(*[z[0] for z in ref]); tried = set().union(*[z[1] for z in ref]) - good; ex = [q for q in I if q not in good and q not in tried]; mi = min(len(z[0] - set(I)) for z in ref)
        k["compared"] += 1; k["items"] += len(I); k["done"] += sum(q in good for q in I); k["harmless"] += sum(q in tried for q in I); k["extra"] += len(ex); k["lists without extra"] += not ex; k["lists without extra and missing"] += not ex and not mi; k["more than 50 items"] += len(b["for_each"]) > 50
        o = "solved" if X[m, t]["ok"] else "failed"; k["items, run itself " + o] += len(I); k["extra, run itself " + o] += len(ex)
        if b["name"] == X[m, t]["tool"]: J = {key(q) for q in X[m, t]["later"]}; own[c, m]["one by one: changes"] += len(J); own[c, m]["one by one: in no solved run"] += len(J - good - tried); own[c, m]["list: items"] += len(set(I)); own[c, m]["list: in no solved run"] += len(set(I) - good - tried)
        if ex or mi: W.append((c, m, t, b["name"].split("__")[1], "items", len(I), "extra", len(ex), "missing", mi, "the run itself", "solved" if X[m, t]["ok"] else "failed", str(ex[:1])[:150]))
for q in sorted(K): print(*q, dict(K[q]), "\n      same steps,", dict(own[q]))
out = collections.defaultdict(dict)
for c, m, t, r in src: out[m, t][c] = r.get("out")
for (g, m, t, c), r in json.load(open(A.OUT + "test1.json")):
    if g == "equal" and c == "auto": out[m, t]["stored tools"] = r.get("out")
for m in ("ds", "gl", "gp"): z = [v for (a, t), v in out.items() if a == m and len(v) == 3 and all(v.values())]; print("output tokens of the step, mean", m, len(z), "steps", {c: round(sum(v[c] for v in z) / len(z)) for c in ("stored tools", "list", "own")})
for w in sorted(W, key=lambda w: (w[1], w[0])): 
    if w[1] == "gp" and w[0] == "list": print("  ", *w)
