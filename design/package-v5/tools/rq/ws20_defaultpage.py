"""Problem 10/9: a list read WITHOUT a page size comes back exactly full (the tool's default, 5 rows) and is never continued. Offline, stored runs.
Condition fixed before the count (2026-12-26), found on WS20 (gpt-oss, kinds FOUND below): page_limit not given; no text query (a text search returns best matches first, 5 can be enough); rows == default; no later call of the same tool that reads more (next page, page_limit given, or Gather over all pages).
Test: the same task and model, runs with the condition against runs without it; on kinds outside FOUND; WS14, WS15, WS18 (practice and held-out part 1; parts 2 and 3 are not touched)."""
import collections, glob, json, multiprocessing as mp, random, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_states as S, ws17_census as C
D = {k: v["function"] for k, v in json.load(open(C.P + "rq/ws16/live/defs.json")).items()}; L = S.C.L; FOUND = {"df61dc5", "0de03ad", "2a163ab", "692c77d"}
PG = {n: (d["parameters"]["properties"]["page_limit"].get("default") or 5) for n, d in D.items() if "page_limit" in d["parameters"].get("properties", {})}


def rows(q):
    try: v = json.JSONDecoder().raw_decode(q.lstrip())[0]
    except ValueError: return None
    return len(v) if isinstance(v, list) else None


def one(f):
    t = f.split("/tasks/")[1].split("/")[0]; d = f.split("/experiments/")[0]; tag = d.split("/")[-1]; last = None
    try: ok = json.load(open(d + "/evaluation.json"))["individual"][t]["success"]
    except (OSError, KeyError, ValueError): return None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l: last = l
    if not last: return None
    x = json.loads(last); ms = x["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); pend, hit, more, used = {}, {}, set(), set()
    for q in ms[i:]:
        for c in q.get("tool_calls") or []: pend[c["id"]] = c
        if q.get("role") == "tool" and q.get("tool_call_id") in pend:
            c = pend[q["tool_call_id"]]; raw = S.obj(c["function"]["arguments"]); g = c["function"]["name"] == "tools__gather"; n, a = S.inner(c)
            if g: more.add(str(raw.get("name"))); used.add(str(raw.get("name"))); continue
            if n not in PG or not isinstance(a, dict): continue
            used.add(n)
            if a.get("page_limit") or a.get("page_index"): more.add(n) if rows(str(q["content"])) is not None else None; continue
            if not a.get("query") and rows(str(q["content"])) == PG[n]: hit[n] = json.dumps({k: v for k, v in a.items() if k != "access_token"})
    r = re.search(r"-(a1|pol_nocon|pol|m\d_\w+?)-", tag)
    return tag[2:4], r[1] if r else "?", t, bool(ok), sorted(n for n in hit if n not in more), sorted(used), d.split("/")[-2]


if __name__ == "__main__":
    F = [f for r in ("runs-ws14", "runs-ws15", "runs-ws18", "runs-ws20") for f in glob.glob(f"{L}{r}/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
    with mp.get_context("fork").Pool(4) as p: R = [x for x in p.imap_unordered(one, F, chunksize=8) if x]
    json.dump(R, open(C.P + "rq/ws20/defaultpage.json", "w")); print(len(R), "runs; default sizes", collections.Counter(PG.values()))
    for m in ("ds", "gl", "gp"):
        for lab, Q in (("WS20, where it was found", [r for r in R if r[0] == m and r[6] == "runs-ws20"]), ("other runs, other kinds", [r for r in R if r[0] == m and r[6] != "runs-ws20" and r[2].split("_")[0] not in FOUND])):
            a = [r for r in Q if r[4]]; b = [r for r in Q if not r[4]]; print(m, lab, "| with:", len(a), "runs, solved", sum(r[3] for r in a), "| without:", len(b), "solved", sum(r[3] for r in b))
            G = collections.defaultdict(lambda: [[], []]); [G[r[2]][0 if r[4] else 1].append(r[3]) for r in Q]; P = {t: (sum(x) / len(x), sum(y) / len(y)) for t, (x, y) in G.items() if x and y}
            if P:
                ks = collections.defaultdict(list); [ks[t.split("_")[0]].append(v) for t, v in P.items()]; rnd = random.Random(5); f = lambda K: sum(v[0] - v[1] for k in K for v in ks[k]) / sum(len(ks[k]) for k in K); z = sorted(f(rnd.choices(sorted(ks), k=len(ks))) for _ in range(3000)); print("     same task:", len(P), "tasks,", len(ks), "kinds; solved with", round(sum(v[0] for v in P.values()) / len(P), 2), "without", round(sum(v[1] for v in P.values()) / len(P), 2), "difference %.2f [%.2f, %.2f]" % (f(sorted(ks)), z[75], z[2924]))
    T = collections.Counter((n, r[3]) for r in R if r[0] == "gp" and r[6] != "runs-ws20" for n in r[4]); N = {n for n, _ in T}; print("gpt-oss, by tool (failed, solved):", sorted(((n, T[n, False], T[n, True]) for n in N), key=lambda x: -x[1] - x[2])[:14])
