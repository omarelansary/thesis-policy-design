#!/usr/bin/env python3
"""WS35: where each agent's bill goes, offline. Practice tasks: one row per run (ws35/runs.json). 168 used test tasks: averages only, no task is named.  ws35_table.py
Bill = new + 0.08 repeated + 4 output, nothing carried over between tasks (parts() of ws23_analyze.py). Thousand units per task."""
import collections, glob, json, multiprocessing as mp, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import ws31_analyze as C
A = C.A; W = A.R + "inputs/rq/ws35/"; CODE = C.CODE
PR = (("runs-ws24", ("m5_rabk", "m6_tool", "ca")), ("runs-ws28", ("a1_execsearch",)), ("runs-ws31", ("ca_odf", "m7_step")), ("runs-ws32", ("m6_tool", "m6_noexp")), ("runs-ws33", ("ca_odf", "m7_step")))
TE = (("runs-ws34", ("m7_step", "ca_odf")), ("runs-ws25", ("m6_tool", "m5_rabk", "m5_noexp", "ca", "a1")), ("runs-ws27-test", ("a1_strong",)), ("runs-ws28-test", ("a1_execsearch",)))
NAME = {"m5_rabk": "v5", "m6_tool": "v5 + programs", "m6_noexp": "v5 + programs, early choice off", "m5_noexp": "v5, early choice off", "m7_step": "version 6", "ca": "code-only", "ca_odf": "ODFuse", "a1_execsearch": "Executor", "a1": "normal search", "a1_strong": "strong search"}
PARTS = ("prediction", "start text once", "start text repeated", "new text on the way", "that text repeated", "output")


def folder(a):
    st, d = a; m, arm = re.search(r"/sc(\w\w)-g\d-(\w+)-p1", d).groups(); out = []
    if not (os.path.exists(d + "/evaluation.json") and os.path.exists(d + "/stats.json")): return out
    if all(x.get("exception") == "Stop" for x in json.load(open(d + "/stats.json"))["tasks"].values()): return out
    T = collections.defaultdict(list)
    for l in open(d + "/trace/calls.jsonl"):
        r = json.loads(l)
        if r.get("status") == "ok": T[r["task"]].append((r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0, r.get("n_tools") or 0, r.get("reasoning_tokens") or 0))
    for m_, a_, t, P, ok, fail, n, end, exc, X in C.folder(d):
        q = T[t]; code = arm in CODE; pre = [i for i, x in enumerate(q) if not code and x[3] == 0]; s = next((x[0] for i, x in enumerate(q) if i not in pre), 0); b = P[0]
        k = n - len(pre); pi = sum(q[i][0] for i in pre); po = sum(q[i][2] for i in pre); sr = s * max(0, k - 1); v = (pi + 4 * po, s, .08 * sr, b[0] - pi - s, .08 * (b[1] - sr), 4 * (b[2] - po))
        out.append({"set": st, "model": m, "agent": NAME[arm], "task": t, "solved": int(ok), "bill": round(sum(v) / 1e3, 2), "parts": [round(x / 1e3, 3) for x in v], "requests": k, "output tokens": b[2] - po, "of these thinking": sum(x[4] for i, x in enumerate(q) if i not in pre), "ended": end or exc, "failed checks": fail, "counts": X, "folder": d.split("/local/")[1]})
    return out


def read(sets):
    J = [(r, d) for r, arms in sets for a in arms for d in sorted(glob.glob(f"{A.L}{r}/sc*-{a}-p1*"))]
    with mp.get_context("fork").Pool(3) as P: return [x for o in P.imap(folder, J, chunksize=4) for x in o]


def mean(R): n = len(R); return {"runs": n, "solved": sum(r["solved"] for r in R), "bill": round(sum(r["bill"] for r in R) / n, 1), **{p: round(sum(r["parts"][i] for r in R) / n, 1) for i, p in enumerate(PARTS)}, "requests": round(sum(r["requests"] for r in R) / n, 1), "start text, tokens": round(sum(r["parts"][1] for r in R) / n * 1000), "output tokens": round(sum(r["output tokens"] for r in R) / n), "of these thinking": round(sum(r["of these thinking"] for r in R) / n), "searches": round(sum(r["counts"].get("searches", 0) for r in R) / n, 1), "programs": round(sum(r["counts"].get("programs", 0) for r in R) / n, 1), "errors": round(sum(r["counts"].get("errors", 0) for r in R) / n, 1)}


if __name__ == "__main__":
    os.makedirs(W, exist_ok=True); R = read(PR); json.dump(R, open(W + "runs.json", "w"), indent=0); O = {}
    for name, F in (("30 practice tasks", ("runs-ws24", "runs-ws28", "runs-ws31")), ("108 practice tasks", ("runs-ws32", "runs-ws33"))):
        G = collections.defaultdict(list); [G[r["model"], r["agent"]].append(r) for r in R if r["set"] in F]; O[name] = {f"{m} {a}": mean(v) for (m, a), v in sorted(G.items())}
    G = collections.defaultdict(list)
    for r in read(TE): f = r["task"].endswith("_1"); G[r["model"], r["agent"], "all"].append(r); G[r["model"], r["agent"], "first" if f else "later"].append(r)
    O["168 test tasks, totals only"] = {f"{m} {a}, {w}": mean(v) for (m, a, w), v in sorted(G.items())}
    json.dump(O, open(W + "table.json", "w"), indent=1)
    for k, v in O.items():
        print("\n#", k)
        for a, x in v.items():
            if "later" not in a and "first" not in a: print(f"{a:38}", x["runs"], x["solved"], x["bill"], "|", *[x[p] for p in PARTS], "| req", x["requests"], "out", x["output tokens"], "think", x["of these thinking"], "srch", x["searches"], "prog", x["programs"], "err", x["errors"])
