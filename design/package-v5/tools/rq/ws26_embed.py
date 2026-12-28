#!/usr/bin/env python3
"""WS26, replay of stored practice searches (inputs/rq/ws26/PROTOCOL-2026-12-28.md; AUTH-119).
  ws26_embed.py collect            stored searches, needed tools, tool texts -> live/data.json (offline)
  ws26_embed.py ask list|MODEL     through tools/rq/run_launch.py's own way to the server: model list, or rankings of one embedding model -> live/rank-*.json
  ws26_embed.py score              table (offline)"""
import collections, glob, json, os, pathlib, random, re, sys, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; W = PK / "inputs/rq/ws26/live"; sys.path[:0] = [str(HERE), str(PK / "tools/fixed_surface")]
MODELS = {"qwen": "Qwen/Qwen3-Embedding-4B", "gemma": "google/embeddinggemma-2"}; URL = json.load(open(PK / "inputs/rq/ws25/plans/phase-first-gptoss.json"))["base_url"]


def collect():
    import fixed_surface as fs, ws23_memory as Y, ws8_memory as M8
    J = json.load(open(PK / "inputs/rq/ws16/live/defs.json")); D = {k: v for k, v in J.items() if "__" in k and not k.startswith(("tools__", "supervisor__")) and not k.endswith("__login")}; bm = fs.BM25(list(D.values()))
    prac = {t for s in ("dev", "train") for t in json.load(open(PK / f"inputs/rq/ws8/plans/tasks-{s}-source.json"))["tasks"]}; prac |= {t[:-1] + v for t in prac for v in "123"}; test = {t[:-2] for p in ("first", "later") for t in json.load(open(PK / f"inputs/rq/ws23/plans/test-{p}/tasks.json"))["tasks"]}; assert not {t[:-2] for t in prac} & test
    S, runs = collections.defaultdict(list), []
    for r in ("runs-rq-train", "runs-ws8", "runs-ws14", "runs-ws23-trial", "runs-ws24"):
        for d in glob.glob(str(PK / f"inputs/pilot/local/{r}/sc*")):
            if "-ca" in d or not all(os.path.exists(f"{d}/{f}") for f in ("evaluation.json", "events.jsonl", "stats.json")): continue
            E = json.load(open(d + "/evaluation.json"))["individual"]; own = "-a1-" in d
            if own and os.path.exists(d + "/queries.jsonl"):
                for l in open(d + "/queries.jsonl"):
                    x = json.loads(l); q = [s["query"] for s in x["searches"] if s["query"]]
                    if x["task"] in prac and q: runs.append({"m": pathlib.Path(d).name[2:4], "t": x["task"], "ok": E[x["task"]]["success"], "q": q})
            elif not own:
                T = Y.tools(d); [S[t].append(set(T.get(t, []))) for t, x in E.items() if x["success"] and t in prac]
    need = {t: {"all": sorted(set.intersection(*v) & set(D)), "half": sorted(n for n in set.union(*v) & set(D) if sum(n in s for s in v) >= len(v) / 2)} for t, v in S.items() if len(v) >= 2}
    runs = [r for r in runs if r["t"] in need]; Q = sorted({q for r in runs for q in r["q"]}); json.dump({"tools": {n: fs._doc_text(d) for n, d in D.items()}, "need": need, "runs": runs, "queries": Q, "bm25": {q: bm.rank(q)[:100] for q in Q}}, open(W / "data.json", "w"))
    print(len(runs), "runs", dict(collections.Counter(r["m"] for r in runs)), "|", len(Q), "different searches |", len(D), "tools | needed per task", round(sum(len(v["all"]) for v in need.values()) / len(need), 1))


def launch(what):
    p = W / f"phase-{what}.json"; p.write_text(json.dumps({"base_url": URL, "model": MODELS.get(what, "none"), "auth": "AUTH-119"})); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1
    g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}; exec(compile(s.replace('"tools/v5_policy.py"', '"tools/rq/ws26_embed.py"'), "run_launch(ws26)", "exec"), g); g["main"](["--phase-file", str(p), "--", "--what", what])


def ask(what):
    """Runs in the child process the launcher starts; the key comes from its environment and goes nowhere else."""
    import requests, operator, math
    h = {"Authorization": "Bearer " + os.environ.pop("SCADS_API_KEY")}; u = os.environ["SCADS_BASE_URL"].rstrip("/")
    if what == "list":
        r = requests.get(u + "/models", headers=h, timeout=30); print(r.status_code); print(*sorted(x["id"] for x in r.json()["data"]), sep="\n") if r.ok else print(r.text[:200]); return
    X = json.load(open(W / "data.json")); names, Q = list(X["tools"]), X["queries"]; dot = getattr(math, "sumprod", None) or (lambda a, b: sum(map(operator.mul, a, b)))
    if what == "qwen": q = ["Instruct: Given a search for a tool, retrieve the tool descriptions that match it\nQuery: " + x for x in Q]; d = [X["tools"][n] for n in names]
    else: q = ["task: search result | query: " + x for x in Q]; d = ["title: none | text: " + X["tools"][n] for n in names]
    def emb(L):
        o = []
        for i in range(0, len(L), 64):
            for k in range(4):
                r = requests.post(u + "/embeddings", headers=h, json={"model": MODELS[what], "input": L[i:i + 64]}, timeout=60)
                if r.ok: break
                if r.status_code in (400, 401, 403, 404) or k == 3: sys.exit(f"{what}: HTTP {r.status_code} {r.text[:200]}")
                time.sleep(5 * (k + 1))
            for x in sorted(r.json()["data"], key=lambda x: x["index"]): v = x["embedding"]; z = math.sqrt(dot(v, v)); o.append([y / z for y in v])
        return o
    a = time.time(); E, F = emb(d), emb(q); print(what, len(E), "tools,", len(F), "searches,", len(E[0]), "numbers each,", round(time.time() - a), "s"); O = {}
    for x, v in zip(Q, F): s = [dot(v, e) for e in E]; O[x] = [names[i] for i in sorted(range(len(s)), key=lambda i: -s[i])[:100]]
    json.dump(O, open(W / f"rank-{what}.json", "w")); print(what, "ranked in", round(time.time() - a), "s")


def score():
    X = json.load(open(W / "data.json")); R = {"keywords": X["bm25"], **{k: json.load(open(W / f"rank-{k}.json")) for k in MODELS if (W / f"rank-{k}.json").exists()}}
    if "qwen" in R:
        def join(q): c = collections.Counter(); [c.update({n: 1 / (61 + i)}) for k in ("keywords", "qwen") for i, n in enumerate(R[k][q])]; return [n for n, _ in c.most_common(100)]
        R["joined"] = {q: join(q) for q in X["queries"]}
    for what in ("all", "half"):
        print(f"\n### needed = used in {'every' if what == 'all' else 'at least half'} solved run(s) of the other agents")
        for m in ("ds", "gl", "gp"):
            for lab, keep in (("all runs", lambda r: True), ("failed runs", lambda r: not r["ok"])):
                U = [r for r in X["runs"] if r["m"] == m and keep(r) and X["need"][r["t"]][what]]; ks = sorted({r["t"].split("_")[0] for r in U}); g = random.Random(20); C = [g.choices(range(len(ks)), k=len(ks)) for _ in range(4000)]; n = [sum(len(X["need"][r["t"]][what]) for r in U if r["t"].split("_")[0] == k) for k in ks]; row = []
                for k in (3, 5, 10):
                    H = {a: [sum(any(x in v[q][:k] for q in r["q"]) for r in U if r["t"].split("_")[0] == z for x in X["need"][r["t"]][what]) for z in ks] for a, v in R.items()}
                    for a in R:
                        t = f"{100 * sum(H[a]) / sum(n):.0f}"
                        if a != "keywords": v = sorted(100 * sum(H[a][i] - H["keywords"][i] for i in c) / sum(n[i] for i in c) for c in C); t += f" ({100 * (sum(H[a]) - sum(H['keywords'])) / sum(n):+.0f} [{v[100]:.0f}, {v[3899]:.0f}])"
                        row.append(f"{a} {t}")
                    row.append("|")
                print(m, lab, len(U), "runs", sum(n), "needed; first 3 | 5 | 10, %:", *row)


if __name__ == "__main__":
    if "--what" in sys.argv: ask(sys.argv[sys.argv.index("--what") + 1])
    elif sys.argv[1:] == ["collect"]: collect()
    elif sys.argv[1:] == ["score"]: score()
    elif sys.argv[1:2] == ["ask"] and sys.argv[2] in ("list", *MODELS): launch(sys.argv[2])
    else: sys.exit(__doc__)
