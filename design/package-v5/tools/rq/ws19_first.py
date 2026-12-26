"""INT-T-228, test 5 of ws19/PROTOCOL-2026-12-26.md (exploratory): the first step of the 58 gpt-oss runs that never searched; old text, new text, version 4's visible names. python3 -I ws19_first.py ask | eval"""
import collections, json, pickle, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_ask as A, policy_modules_v4 as M4
S = A.S; s = pickle.load(open(A.TMP, "rb")); F = {}
for m, t, x, a, i in s["giveup"]:
    if t not in F or len(x["messages"]) < len(F[t][0]["messages"]): F[t] = (x, i["missing"])
D = list(json.load(open(S.C.P + "rq/ws16/live/defs.json")).values()); D = [d if "function" in d else {"type": "function", "function": d} for d in D]
def names(x):
    T = json.loads(json.dumps(x["tools"])); core = {d["function"]["name"] for d in T}
    for d in T:
        if d["function"]["name"] == "tools__search": d["function"]["description"] = M4.SEARCH_DESC.format(call="tools__call") + "\n" + M4.listing([d for d in D if not d["function"]["name"].startswith("tools__")], core, [n for n in core if not n.endswith("__login") and not n.startswith(("supervisor__", "tools__"))])
    return {**x, "tools": T}
def short(x):
    y = names(x)
    for d in y["tools"]:
        if d["function"]["name"] == "tools__search": h, sep, b = d["function"]["description"].partition("Arguments with ? are optional; access_token is left out here.\n"); assert sep; d["function"]["description"] = h + re.sub(r"\([^()]*\)(?=;|\n|$)", "", b.split("\nOther apps")[0]) + ("\nOther apps" + b.split("\nOther apps")[1] if "\nOther apps" in b else "")
    return y
if __name__ == "__main__":
    if sys.argv[1] == "show": print(next(d for d in short(F[sorted(F)[0]][0])["tools"] if d["function"]["name"] == "tools__search")["function"]["description"][:900]); sys.exit()
    if sys.argv[1] == "short": A.WHY = 20000; A.go([((t, "short"), short(x), {"seed": 101}) for t, (x, _) in sorted(F.items())], "test6.json", 6); sys.exit()
    if sys.argv[1] == "ask": A.WHY = 20000; A.go([((t, c), f(x), {"seed": 101}) for t, (x, _) in sorted(F.items()) for c, f in (("old", lambda x: x), ("new", A.newtext), ("names", names))], "test5.json", 5)
    else:
        K = collections.defaultdict(collections.Counter); EX = []
        for (t, c), r in json.load(open(A.OUT + "test5.json")) + json.load(open(A.OUT + "test6.json")):
            k = K[c]; k["requests"] += 1
            if "error" in r: k["errors"] += 1; continue
            w = r["why"] + " " + r["text"]; z = [S.inner(q) for q in r["calls"]]; sc = any(n == "tools__search" for n, _ in z); pl = bool(re.search(r"tools__search|tools\.search|search (?:for )?(?:a |the |more |other |additional |further )?(?:tool|api|function)s?\b|use search tool|search catalogue", w, re.I)); miss = [n for n in F[t][1] if n in w or n.split("__")[1] in w or any(n == a for a, _ in z)]
            gone = bool(re.search(r"there(?:'s| is) no\b[^.]{0,60}(?:api|function|tool)|no (?:direct |explicit |such )?api\b|not (?:provided|listed)\b|not in (?:the )?list", w, re.I))
            k["searches"] += sc; k["plans or makes a search"] += sc or pl; k["names a missing tool"] += bool(miss); k["names every missing tool"] += len(miss) == len(F[t][1]); k["says there is no tool"] += gone; k["says so and plans no search"] += gone and not (sc or pl); EX.append((t, c, sc, pl, bool(miss), w[-240:].replace("\n", " ")))
        for c in ("old", "new", "names", "short"): print(c, dict(K[c]))
        if len(sys.argv) > 2: [print("  ", *e) for e in EX if e[1] == sys.argv[2]][:0]
