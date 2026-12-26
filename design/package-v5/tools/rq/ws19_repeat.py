"""INT-T-228, test 4 of ws19/PROTOCOL-2026-12-26.md: a helper for many equal changes, two forms, on the stored steps of test 1. python3 -I ws19_repeat.py ask gp|ds|gl  or  eval. The answers with the stored tools are those of test 1 (auto)."""
import collections, json, pickle, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_ask as A
S = A.S; R = "tools__repeat"
EACH = {"type": "array", "items": {"type": "object"}, "description": "one object per item with the arguments that differ, for example [{\"note_id\": 1}, {\"note_id\": 2}]; at most 50"}
OWN = {"type": "function", "function": {"name": R, "description": "Change many things in one step. Runs one tool once for every item in for_each and returns what happened to each item. Use it whenever the same change is due for more than one item, for example to add, delete, send or mark many, instead of one call after another. The first item runs alone; if it is refused, nothing else runs.", "parameters": {"type": "object", "properties": {"name": {"type": "string", "description": "exact name of the tool that makes the change"}, "arguments": {"type": "object", "description": "arguments that are the same for every item, for example access_token"}, "for_each": EACH}, "required": ["name", "arguments", "for_each"]}}}
def tools(x, form):
    T = json.loads(json.dumps(x["tools"]))
    for d in T:
        f = d["function"]
        if form == "own" and f["name"] == "tools__gather": f["description"] = f["description"].replace("use tools__call", "use " + R)
        if form == "list" and f["name"] == "tools__call": f["description"] += " It can also make the same change for many items in one step, with any tool, also one from your list: put the items in for_each instead of sending one call after another."; f["parameters"]["properties"]["for_each"] = {**EACH, "description": EACH["description"] + "; leave out for a single call"}
    if form == "own": i = next(k for k, d in enumerate(T) if d["function"]["name"] == "tools__gather"); T.insert(i + 1, OWN)
    return {**x, "tools": T}
if sys.argv[1] == "ask":
    s = pickle.load(open(A.TMP, "rb")); m0 = sys.argv[2]
    A.go([((g, m, t, f), tools(x, f), {}) for g, L in (("equal", s["equal"]), ("plain", [q for q in s["plain"] if q[0] == m0][:40])) for m, t, x, a, i in L if m == m0 for f in ("own", "list")], f"test4-{m0}.json", 6)
else:
    s = pickle.load(open(A.TMP, "rb")); X = {(g, m, t): (x, a, i) for g in ("equal", "plain") for m, t, x, a, i in s[g]}; import glob, ws19_eval12 as E
    T = collections.defaultdict(collections.Counter); C = collections.defaultdict(list); W = []
    for f in sorted(glob.glob(A.OUT + "test4-*.json")):
        for (g, m, t, c), r in json.load(open(f)):
            x, a, i = X[g, m, t]; k = T[g, m, c]; k["requests"] += 1
            if "error" in r: k["errors"] += 1; continue
            z = [(q["function"]["name"], S.obj(q["function"]["arguments"])) for q in r["calls"]]; h = [b for n, b in z if n == R or (n == "tools__call" and b.get("for_each"))]; k["helper used"] += bool(h); k["other calls 2 or more"] += not h and len(z) > 1; k["cut off"] += r["finish"] == "length"
            for b in h:
                L = b.get("for_each") if isinstance(b.get("for_each"), list) else []; I = [{**S.obj(b.get("arguments")), **q} for q in L if isinstance(q, dict)]; I = [{p: v for p, v in q.items() if p != "access_token"} for q in I]; k["with 2 or more items"] += len(I) > 1; k["with one item or none"] += len(I) < 2
                if g == "equal":
                    ok = [E.same(q, i["later"]) for q in I] if b.get("name") == i["tool"] else []; k["items, tool of the group"] += len(ok); k["items right"] += sum(ok); k["for another tool"] += b.get("name") != i["tool"]; k["steps, all items right"] += bool(ok) and all(ok)
                    if ok: C[g, m, c].append(sum(E.same(q, I) for q in i["later"]) / len(i["later"]))
                    if (ok and not all(ok)) or b.get("name") != i["tool"]: W.append((m, t, c, b.get("name"), i["tool"], f"{sum(ok)} of {len(I)}", str(I[:2])[:170], "run did", str(i["later"][:2])[:150], "solved" if i["ok"] else "failed"))
                else: W.append((g, m, t, c, b.get("name"), len(I), str(I[:2])[:140]))
    for q in sorted(T): v = C[q]; print(*q, dict(T[q]), f"| share of the run's changes covered by the list: mean {sum(v) / len(v):.0%}" if v else "")
    for w in W[:45]: print("  ", *w)
