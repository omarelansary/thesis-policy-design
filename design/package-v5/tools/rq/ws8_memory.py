#!/usr/bin/env python3
"""WS8 (AUTH-093): memory added to the exposure policy. Train and dev tasks only; never held-out.
  ws8_memory.py tasks                     task files: source = variant _1, test = variants _2 and _3 of every scenario (the predictor's three demonstration scenarios left out)
  ws8_memory.py gate                      offline: can instruction similarity tell a recurring task from a merely similar one? (leave-nothing-out over the source store)
  ws8_memory.py build MODEL               memory files for pol_mtool, pol_mproc, pol_mwrong from MODEL's completed source runs (deterministic; no model request)
  ws8_memory.py notes MODEL               lessons distilled from the source runs, cross-fitted over two scenario halves (2 model requests), then the pol_mnote file
  ws8_memory.py screen MODEL CAND         predictor-only calls: does memory in the predictor's INPUT improve the prediction?
  ws8_memory.py screenscore               coverage, size and billed units per candidate, paired with the base prediction
MODEL: dsflash | gptoss | glmflash (added 2026-12-22, INT-T-179)."""
import ast, collections, concurrent.futures as cf, glob, hashlib, json, math, os, pathlib, random, re, sys
PK = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "tools/rq"))
import policy_exposure as PE
import ws7_predictor_screen as W7
W8 = PK / "inputs/rq/ws8"
DATA = pathlib.Path.home() / "r3-work/aw-root/data"
DEMO_SCEN = {"82e2fac", "29caf6f", "d0b1f43"}
MODELS = {"dsflash": ("ds", "deepseek-ai/DeepSeek-V4.1-Flash"), "gptoss": ("gp", "openai/gpt-oss-120b"), "glmflash": ("gl", "zai-org/GLM-5.3-Flash")}
RUNS = PK / "inputs/pilot/local/runs-ws8"
STOP = set("a an the of in on to for from with and or my me i is are be as at by it its this that all any have has do not no you your please into if".split())
scen = lambda t: t.split("_")[0]
core = lambda n: n.startswith("supervisor__") or n.endswith("__login")


def ids(split):
    return [t for t in open(DATA / f"datasets/{split}.txt").read().split() if scen(t) not in DEMO_SCEN]


def instr(t):
    return json.load(open(DATA / f"tasks/{t}/specs.json"))["instruction"]


def words(s):
    return [w for w in re.findall(r"[a-z]+", s.lower()) if w not in STOP]


class Sim:
    """TF-IDF cosine over instructions; idf from the store only (deployable: uses no later task)."""
    def __init__(self, store):
        self.store = list(store); df = collections.Counter()
        for t in self.store: df.update(set(words(instr(t))))
        self.idf = lambda w: math.log(1 + (len(self.store) + 1) / (df.get(w, 0) + 1)); self.v = {t: self.vec(instr(t)) for t in self.store}

    def vec(self, s):
        c = collections.Counter(words(s)); v = {w: n * self.idf(w) for w, n in c.items()}; z = math.sqrt(sum(x * x for x in v.values())) or 1
        return {w: x / z for w, x in v.items()}

    def rank(self, t, skip=()):
        q = self.vec(instr(t))
        return sorted(((sum(x * self.v[s].get(w, 0) for w, x in q.items()), s) for s in self.store if scen(s) not in skip), key=lambda z: (-z[0], z[1]))


def tasks():
    (W8 / "plans").mkdir(parents=True, exist_ok=True)
    for sp in ("train", "dev"):
        L = ids(sp)
        for kind, keep in (("source", ("1",)), ("test", ("2", "3"))):
            x = [t for t in L if t.split("_")[1] in keep]
            json.dump({"split": sp, "kind": kind, "rule": "variant _1 is the remembered earlier session; _2 and _3 are later sessions of the same kind of task", "tasks": x}, open(W8 / f"plans/tasks-{sp}-{kind}.json", "w"), indent=1)
            print(sp, kind, len(x))


def gate():
    src = [t for s in ("train", "dev") for t in ids(s) if t.endswith("_1")]; test = [t for s in ("train", "dev") for t in ids(s) if not t.endswith("_1")]
    S = Sim(src); same, other, top = [], [], 0
    for t in test:
        r = S.rank(t); d = {s: v for v, s in r}; same.append(d[scen(t) + "_1"]); other.append(max(v for v, s in r if scen(s) != scen(t))); top += scen(r[0][1]) == scen(t)
    rows = [{"threshold": th, "hit_rate_on_recurring": round(sum(x >= th for x in same) / len(same), 3), "false_fire_on_new": round(sum(x >= th for x in other) / len(other), 3)} for th in (.3, .4, .5, .6, .7, .8, .9)]
    q = lambda v: [round(sorted(v)[int(p * (len(v) - 1))], 3) for p in (0, .05, .25, .5, .75, .95, 1)]
    out = {"n_test": len(test), "store": len(src), "top1_is_same_scenario": round(top / len(test), 3), "same_quantiles": q(same), "best_other_quantiles": q(other), "thresholds": rows,
           "note": "recurring = another variant of the same AppWorld scenario is in the store; new = that variant is removed and the best remaining match is taken"}
    (W8 / "offline").mkdir(exist_ok=True); json.dump(out, open(W8 / "offline/gate.json", "w"), indent=1); print(json.dumps(out, indent=1))


def source_runs(mt):
    """{task: (run dir, stats record)} of the finished source sessions."""
    m = MODELS[mt][0]; out = {}
    for d in sorted(glob.glob(str(RUNS / f"sc{m}-m8s*-pol_nocon-p1-c*"))):
        if not os.path.exists(d + "/stats.json"): continue
        for t, r in json.load(open(d + "/stats.json"))["tasks"].items():
            if r.get("exception") != "Stop": out[t] = (d, r)
    return out


def trace(d, t):
    """[(step, tool, argument names, failed)] from the environment log; no argument values are kept."""
    f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/environment_io.md")[0]; parts = re.split(r"(?m)^### Environment Interaction (\d+)\.?(\d*)\s*\n", open(f, errors="replace").read()); out = []
    for i in range(1, len(parts), 3):
        body = parts[i + 2]; m = re.search(r"print\((\w+__\w+)\(\*\*(\{.*\})\)\)\s*\n```", body, re.S)
        if not m: continue
        try: a = [k for k in ast.literal_eval(m.group(2)) if k != "access_token"]
        except Exception: a = []
        res = body[m.end():]; bad = "Execution failed" in res or "Traceback" in res or re.search(r"Response status code is [45]\d\d", res) is not None
        err = (re.findall(r'(?m)^.*(?:Exception|message|Error).*$', res) or [""])[-1][:220] if bad else ""
        out.append((int(parts[i]), m.group(1), a, bad, err))
    return out


def procedure(t, d, rec):
    agg = collections.OrderedDict()
    for st, n, a, bad, _ in trace(d, t):
        if bad or n.startswith("supervisor__"): continue
        x = agg.setdefault(n, [0, []]); x[0] += 1; x[1] += [k for k in a if k not in x[1]]
    lines = [f"{i}. {n}({', '.join(a)})" + (f"  [{c} calls]" if c > 1 else "") for i, (n, (c, a)) in enumerate([z for z in agg.items() if not z[0].endswith("__login")], 1)]
    apps = [n.split("__")[0] for n in agg if n.endswith("__login")]
    text = ("# Memory from an earlier session\nA task of this kind was completed before: \"" + instr(t).strip() + "\"\n" + (f"Apps logged in to: {', '.join(apps)}.\n" if apps else "")
            + "Tools that worked, in order of first use, with the arguments that were needed:\n" + "\n".join(lines) + "\nToday's task may differ in its details, so take every value from today's instruction and data.")
    return [n for n in agg if not core(n)], text


def build(mt):
    runs = source_runs(mt); store = {t: v for t, v in runs.items() if v[1]["terminated"] == "completed_called"}      # deployable rule: a session is stored if it ended by its own completion; the evaluator is not consulted
    P = {t: procedure(t, *store[t]) for t in store}; S = Sim(sorted(store)); M = {"pol_mtool": {}, "pol_mproc": {}, "pol_mwrong": {}}
    test = [t for s in ("train", "dev") for t in ids(s) if not t.endswith("_1")]
    for t in test:
        s = scen(t) + "_1"
        if s in store and P[s][0]:
            M["pol_mtool"][t] = {"tools": P[s][0], "source": s}; M["pol_mproc"][t] = {"tools": P[s][0], "user_text": P[s][1], "source": s}
        v, w = next((v, w) for v, w in S.rank(t, skip={scen(t)}) if P[w][0]); M["pol_mwrong"][t] = {"tools": P[w][0], "user_text": P[w][1], "source": w, "similarity": round(v, 3)}
    for a, m in M.items(): json.dump(m, open(W8 / f"plans/mem-{mt}-{a}.json", "w"), indent=1); print(mt, a, "tasks with memory", len(m), "of", len(test))
    G = {t: {n for n in W7.gold(t) if not core(n)} for t in test}; rec = lambda a: [len(G[t] & set(M[a][t]["tools"])) / len(G[t]) for t in M[a] if G[t]]
    for a in ("pol_mtool", "pol_mwrong"): r = rec(a); print(a, "coverage of needed tools", round(sum(r) / len(r), 3), "mean list", round(sum(len(x["tools"]) for x in M[a].values()) / len(M[a]), 1))
    print("source sessions", len(runs), "completed", len(store), "example:\n", M["pol_mproc"][sorted(M["pol_mproc"])[0]]["user_text"])


def notes(mt):
    runs = source_runs(mt); S = sorted({scen(t) for t in runs}); random.Random(20261222).shuffle(S); half = {s: i % 2 for i, s in enumerate(S)}; cat = W7.catalogue(); out = {}; log = []
    for h in (0, 1):
        blocks = []
        for t in sorted(runs):
            if half[scen(t)] != h: continue
            d, r = runs[t]; x = trace(d, t); errs = collections.Counter(f"{n}: {e.strip()}" for _, n, _, b, e in x if b)
            blocks.append(f"Task: {instr(t)[:300]}\nEnded: {r['terminated']}, {r['steps']} steps\nCalls: " + ", ".join(f"{n}({','.join(a)})" for _, n, a, b, _ in x if not b)[:1200] + ("\nFailed calls: " + " | ".join(f"{k} (x{v})" for k, v in errs.most_common(5)) if errs else ""))
        prompt = ("Below are logs of earlier sessions of an assistant that completes tasks by calling app functions. Write notes that would help it finish DIFFERENT future tasks with fewer calls and fewer failures. "
                  "Only general lessons about how the functions and the environment behave (arguments that are easily wrong, paging, what to combine in one step, what to check before finishing). Do not mention any specific task, person or value. "
                  "At most 12 notes, one line each, at most 25 words per line. Output only the notes.\n\n" + "\n\n".join(blocks))
        r = W7.post(MODELS[mt][1], [{"role": "user", "content": prompt}], {}); assert not r.get("error"), r
        n = r["content"].strip(); log.append({"half": h, "sessions": len(blocks), "notes": n, **{k: r[k] for k in ("prompt", "cached", "completion", "reasoning")}}); out[h] = "# Notes from earlier sessions (general lessons, not about this task)\n" + n
        print(f"--- learned from half {h} ({len(blocks)} sessions), used on the other half\n{n}\n")
    M = {t: {"tools": None, "system_text": out[1 - half[scen(t)]], "source": f"half {1 - half[scen(t)]}"} for s in ("train", "dev") for t in ids(s) if not t.endswith("_1") and scen(t) in half}
    json.dump(M, open(W8 / f"plans/mem-{mt}-pol_mnote.json", "w"), indent=1); json.dump(log, open(W8 / f"offline/notes-{mt}.json", "w"), indent=1); print("tasks", len(M))


NOTHINK = {"dsflash": {"chat_template_kwargs": {"thinking": False}}}
CANDS = {"base": ("", False), "similar": ("similar", False), "own": ("own", False), "nothink": ("", True), "nothink_similar": ("similar", True)}


def memory_line(kind, t, S, H, users):
    if kind == "similar":      # three most similar past tasks of OTHER scenarios with the tools they needed (train records: what a store of past sessions would hold)
        r = S.rank(t, skip={scen(t)} | DEMO_SCEN)[:3]
        return "\n\nSimilar tasks completed earlier, with the APIs they used:\n" + "\n".join(f"- \"{instr(s).strip()}\": {', '.join(a.replace('__', '.') for a in H[s])}" for _, s in r)
    if kind == "own":          # the constructed returning user of pilot P (strong habits): the tools of this user's earlier sessions, with counts
        if t not in users: return None
        c = collections.Counter(n for s in users[t] for n in W7.gold(s) if not core(n))
        return "\n\nAPIs this user needed in earlier sessions (number of sessions):\n" + "\n".join(f"- {n.replace('__', '.')}: {k}" for n, k in sorted(c.items(), key=lambda z: (-z[1], z[0]))[:15])
    return ""


def pilot_users():
    U = {}
    for u in json.load(open(pathlib.Path.home() / "r3-work/mp-full-manifest-b8.json"))["users"]:
        for i, s in enumerate(u["sessions"]):
            if i and s["task"] not in U: U[s["task"]] = [x["task"] for x in u["sessions"][:i] if x["scenario"] != s["scenario"]]
    return U


def screen(mt, cand):
    kind, nt = CANDS[cand]; hist = json.load(open(W7.HIST)); cat = W7.catalogue(); H = {r["id"]: r["needed"] for r in hist["records"]}; S = Sim(sorted(H)); users = pilot_users()
    of = W8 / f"screen/{mt}-{cand}.jsonl"; of.parent.mkdir(parents=True, exist_ok=True); done = {json.loads(l)["task"] for l in open(of)} if of.exists() else set()
    todo = [t for s in ("dev", "train") for t in ids(s) if t not in done and (kind != "own" or t in users)]

    def one(t):
        m = PE.build_predictor_messages(instr(t), cat, hist); extra = memory_line(kind, t, S, H, users); body = m[-1]["content"]
        if extra: m[-1]["content"] = body.replace("\n\n\nList all APIs", extra + "\n\n\nList all APIs", 1); assert m[-1]["content"] != body
        r = W7.post(MODELS[mt][1], [{"role": "user", "content": PE.render_predictor_prompt(m)}], NOTHINK[mt] if nt else {})
        pred = [] if r.get("error") else PE.parse_predictor_output(r["content"], cat)
        with W7._lock:
            with open(of, "a") as f: f.write(json.dumps({"task": t, "pred": pred, **{k: v for k, v in r.items() if k != "content"}}) + "\n")
        return r.get("error")
    with cf.ThreadPoolExecutor(5) as ex: e = list(ex.map(one, todo))
    print(mt, cand, "sent", len(todo), "errors", sum(x is not None for x in e))


def screenscore():
    out = {}
    for mt in MODELS:
        R = {}
        for c in CANDS:
            f = W8 / f"screen/{mt}-{c}.jsonl"
            if f.exists(): R[c] = {r["task"]: r for r in map(json.loads, open(f)) if not r.get("error")}
        if "base" not in R: continue
        G = {t: {n for n in W7.gold(t) if not core(n)} for t in R["base"]}; cov = lambda r: len(G[r["task"]] & set(r["pred"])) / len(G[r["task"]]); unit = lambda r: r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]; warm = lambda r: .08 * r["prompt"] + 4 * r["completion"]
        for c in R:
            T = [t for t in R[c] if t in R["base"] and G[t]]; g = collections.defaultdict(list)
            for t in T: a, b = R[c][t], R["base"][t]; g[scen(t)].append((cov(a), cov(b), warm(a), warm(b), len([n for n in a["pred"] if not core(n)]), cov(a) == 1, cov(b) == 1))
            L = list(g.values()); rng = random.Random(1); st = lambda X: (sum(x[0] - x[1] for x in X) / len(X), sum(x[2] for x in X) / sum(x[3] for x in X)); bs = [st(sum(rng.choices(L, k=len(L)), [])) for _ in range(2000)]; X = sum(L, []); p = st(X)
            ci = lambda i: [round(sorted(b[i] for b in bs)[k], 4) for k in (49, 1949)]; n = len(X)
            out[f"{mt}/{c}"] = {"tasks": n, "scenarios": len(L), "coverage": round(sum(x[0] for x in X) / n, 4), "base_coverage_same_tasks": round(sum(x[1] for x in X) / n, 4), "diff": round(p[0], 4), "diff_ci": ci(0), "full_lists": round(sum(x[5] for x in X) / n, 3), "base_full_lists": round(sum(x[6] for x in X) / n, 3), "list_size": round(sum(x[4] for x in X) / n, 2), "warm_units": round(sum(x[2] for x in X) / n), "units_ratio": round(p[1], 3), "units_ratio_ci": ci(1)}
            print(mt, c, json.dumps(out[f"{mt}/{c}"]))
    json.dump(out, open(W8 / "screen/score.json", "w"), indent=1)


def compact(mt, threshold=0.5):
    """Amendment 4: one test session per scenario, a store that holds half of the scenarios, the real switch; and the wrong list for the same tasks. No model request."""
    runs = source_runs(mt); done = {t: v for t, v in runs.items() if v[1]["terminated"] == "completed_called"}; rng = random.Random(20261223); full, wrong, tasks_, half = {}, {}, {}, set()
    for sp in ("train", "dev"):
        S = sorted({scen(t) for t in ids(sp)}); half |= set(rng.sample(S, len(S) // 2)); tasks_[sp] = [s + "_" + rng.choice("23") for s in S]
    store = [t for t in sorted(done) if scen(t) in half and procedure(t, *done[t])[0]]; sim = Sim(store); W = json.load(open(W8 / f"plans/mem-{mt}-wronglist.json"))
    for sp, L in tasks_.items():
        json.dump({"split": sp, "kind": "compact", "rule": "one later session per scenario, _2 or _3 by seed 20261223", "tasks": L}, open(W8 / f"plans/tasks-{sp}-compact.json", "w"), indent=1)
        for t in L:
            v, w = sim.rank(t)[0]; wrong[t] = W[t]
            if v >= threshold: full[t] = {"tools": procedure(w, *done[w])[0], "source": w, "similarity": round(v, 3)}
    T = tasks_["train"] + tasks_["dev"]; meta = {"model": mt, "threshold": threshold, "store_scenarios": sorted(half), "returning": [t for t in T if scen(t) in {scen(x) for x in store}], "fired_right": [t for t in full if scen(t) == scen(full[t]["source"])], "fired_wrong": [t for t in full if scen(t) != scen(full[t]["source"])]}
    json.dump(full, open(W8 / f"plans/mem-{mt}-full.json", "w"), indent=1); json.dump(wrong, open(W8 / f"plans/mem-{mt}-wrong46.json", "w"), indent=1); json.dump(meta, open(W8 / f"plans/compact-{mt}.json", "w"), indent=1)
    for sp in ("train", "dev"):
        p = json.load(open(W8 / f"plans/ws8-{mt}-{sp}-test.json")); A = p["arm_args"]["pol_nocon"]; m = lambda x: A + ["--mem-file", f"design/package-v5/inputs/rq/ws8/plans/mem-{mt}-{x}.json"]
        p.update(name=f"ws8-{mt}-{sp}-compact", task_file=f"design/package-v5/inputs/rq/ws8/plans/tasks-{sp}-compact.json", phase_label="m8c" + sp[0], arms=["pol_nocon", "pol_full", "pol_mwrong", "pol_mwchk"], arm_args={"pol_nocon": A, "pol_full": m("full"), "pol_mwrong": m("wrong46"), "pol_mwchk": m("wrong46")}, est_requests_per_task={mt: dict.fromkeys(["pol_nocon", "pol_full", "pol_mwrong", "pol_mwchk"], 22)})
        p["models"][mt].update(phase_file=f"~/.e-probe/ws8c-{mt}-{sp}.json", processes=1); json.dump(p, open(W8 / f"plans/ws8-{mt}-{sp}-compact.json", "w"), indent=1)
    print(mt, "tasks", len(T), "store", len(store), "returning", len(meta["returning"]), "switch fired right", len(meta["fired_right"]), "wrong", len(meta["fired_wrong"]))


if __name__ == "__main__":
    a = sys.argv[1:]; {"tasks": tasks, "gate": gate, "build": build, "notes": notes, "screen": screen, "screenscore": screenscore, "compact": compact}[a[0]](*a[1:])
