#!/usr/bin/env python3
"""Initial tool exposure for the RQ programme (WS2; interface version 1, PROGRAMME-2026-12-13 section 3).

    initial_exposure(instruction, catalogue, history, params, predictor=None)
        -> {"declare": [tool names], "predictor_used": bool, "why": str}
    build_history(train_dir) -> dict             (JSON-serialisable; built from the TRAIN split only)
    history_from_records(records) -> dict        (same, from [{"id","instruction","needed"}] records; used for cross-validation)
    build_predictor_messages(instruction, catalogue, history) -> list of chat messages (AppWorld's api_predictor prompt, byte-identical)
    render_predictor_prompt(messages) -> str     (the single string handed to `predictor`)
    parse_predictor_output(text, catalogue) -> list of tool names (AppWorld's rule: valid app.api lines, complete_task first, unique, at most 20)

Pure Python 3, standard library only, no network, deterministic.  Declared names are `app__api` (the catalogue's names), never core
tools (supervisor.* and <app>.login are always declared by the harness) and never the helper tools (tools__search / tools__call).

Inputs available at the decision point only: the instruction, the catalogue, the train-split history, an optional predictor answer.
`build_history` reads `datasets/train.txt` of a data root (or, given a directory of task folders, every task folder in it) and, per
task, only `specs.json` (instruction) and `ground_truth/required_apis.json`.  It refuses any task id listed in dev.txt, test_normal.txt
or test_challenge.txt when those files are present.  It never reads evaluator output, api_calls.json, or any other task file.

Variants (params["variant"]; default "none"):
  none        declare nothing: reproduces A1 (the fixed 17-tool surface, discovery by search).
  model       the predictor's valid non-core answer, as the staged hybrid H declared it (needs `predictor`).
  model_plus  model + history companions (tools that train tasks needed together with a predicted tool) + history-triggered tools
              (naive-Bayes posterior from instruction words); recall-favouring; params: companion_conf, companion_min_scen, trigger_p, max_declared.
  core        no model: the `core_m` tools most often needed in the train scenarios, declared for every task (a fixed core extension).
  hist        no model: history-triggered tools and companions of the app-level seeds only (cheap fixed-core extension).
  retrieve    no model: BM25 of the instruction against the catalogue fused with the history prior; top `k`.
  retrieve_plus  retrieve top `k` united with the model answer when a predictor is given.
params["exclude_scenarios"] (contract v1.1) drops those scenarios from the history before use (leave-one-scenario-out).
Unseen apps (no train task needs them, e.g. Amazon and Gmail): history-based parts (core, hist, companions, prior and naive-Bayes terms) cannot
propose their tools; `retrieve` falls back to BM25 for them (no prior penalty); `model` is unaffected (the predictor reads the catalogue).
If a variant needs a predictor and none is given (or its answer has no valid line) the rule falls back to params["fallback"]
(default "none") and says so in `why`.
"""
import collections
import json
import math
import os
import re

CONTRACT_VERSION = 1
HELPER_TOOLS = ("tools__search", "tools__call")
MAX_PREDICTED = 20          # AppWorld's APIPredictor.max_predicted_apis; H applied it to the whole answer, core lines included

PREDICTOR_SYSTEM = ("You are an AI Assistant. Your task is to analyze a given complex user request and determine which available APIs "
                    "would be useful to accomplish it autonomously on behalf of the user (supervisor).")
PREDICTOR_TASK = ("# Task Instruction\n{instruction}\n\n\nList all APIs that may be needed to complete this task. If you are unsure whether a certain "
                  "API is useful, include it (prioritize high recall). However, do not include APIs that are clearly irrelevant or unrelated.\n\n"
                  "Only generate one API per line in the output. Each line should be in the format <app_name>.<api_name>. Example:\n\n"
                  "spotify.login\nspotify.search_songs\n\nNow, list the APIs for the above task.")
# the three demonstration tasks of the stored predictor prompt (train tasks; instruction text identifies them)
DEMO_INSTRUCTIONS = (
    "What is the title of the most-liked song in my Spotify playlists.",
    "Christopher has asked for my movie recommendations via phone text message. Reply to them with a list of comma-separated movie titles "
    "from my Simple Note account as per their request.",
    "How much money have I sent to my roommates on venmo since 1st Jan of this year?")
APP_ORDER = ("supervisor", "amazon", "phone", "file_system", "spotify", "venmo", "gmail", "splitwise", "simple_note", "todoist")   # order of the stored prompt

DEFAULTS = {
    "variant": "none", "fallback": "none",
    "k": 14,                          # retrieve: declared count
    "w_bm25": 1.0, "w_prior": 0.1, "w_nb": 0.2,
    "nb_gamma": 0.3, "nb_min_df": 3.0,
    "trigger_p": 0.6,                 # hist / model_plus: declare a tool whose naive-Bayes posterior reaches this
    "companion_conf": 0.7, "companion_min_scen": 3.0,
    "max_declared": 14,
    "core_m": 2,                      # core: how many of the most frequently needed train tools to declare for every task
}


# ---------------------------------------------------------------- catalogue helpers
def is_core(name):
    app, _, api = name.partition("__")
    return app == "supervisor" or api == "login"


def _norm_catalogue(catalogue):
    """[{name, app, api, description, params}] in the given order; accepts plain and function-calling shapes; drops api_docs."""
    out = []
    for c in catalogue:
        f = c.get("function", c)
        name = f["name"]
        app, _, api = name.partition("__")
        if app == "api_docs" or name in HELPER_TOOLS:
            continue
        props = list(((f.get("parameters") or {}).get("properties") or {}).keys())
        out.append({"name": name, "app": c.get("app", app), "api": api, "description": f.get("description", "") or "", "params": [p for p in props if p != "access_token"]})
    return out


_STOP = frozenset("a an the of to in on for and or my me i is are was were be been it its that this with from by at as all any each have has had do does did not no "
                  "your you our their his her them they we what which who whom how when where why can could should would will shall may might must than then so if "
                  "into over under up down out off about after before between during per via".split())


def _stem(w):
    for s in ("ing", "ed", "es", "s"):
        if len(w) > len(s) + 3 and w.endswith(s):
            return w[:-len(s)]
    return w


def tokens(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return [_stem(w) for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in _STOP]


def _doc_tokens(c):
    return tokens(c["app"].replace("_", " ") + " " + c["api"].replace("_", " ") + " " + c["api"].replace("_", " ") + " " + c["description"] + " " + " ".join(p.replace("_", " ") for p in c["params"]))


class _BM25:
    def __init__(self, docs, k1=1.2, b=0.75):
        self.docs, self.N, self.k1, self.b = docs, len(docs), k1, b
        self.avg = sum(len(d) for d in docs) / max(1, self.N)
        df = collections.Counter()
        for d in docs:
            df.update(set(d))
        self.idf = {w: math.log(1 + (self.N - n + 0.5) / (n + 0.5)) for w, n in df.items()}
        self.tf = [collections.Counter(d) for d in docs]

    def scores(self, query):
        q = set(query)
        out = []
        for i, d in enumerate(self.docs):
            s, L = 0.0, len(d)
            for w in q:
                f = self.tf[i].get(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * L / self.avg))
            out.append(s)
        return out


_CACHE = {}


def _bm25_for(cat):
    key = tuple(c["name"] for c in cat)
    if key not in _CACHE:
        if len(_CACHE) > 8:
            _CACHE.clear()
        _CACHE[key] = _BM25([_doc_tokens(c) for c in cat])
    return _CACHE[key]


# ---------------------------------------------------------------- predictor: prompt and parsing (AppWorld api_predictor format)
def _descriptions(cat):
    apps = collections.OrderedDict()
    for c in cat:
        apps.setdefault(c["app"], []).append(c)
    order = [a for a in APP_ORDER if a in apps] + [a for a in apps if a not in APP_ORDER]
    # the supervisor app is core but still described (the stored prompt lists it); the module's catalogue view drops only api_docs and helpers
    return "App-wise API Descriptions:\n" + "\n".join(a + ":\n" + "\n".join("  %s: %s" % (c["api"], c["description"]) for c in apps[a]) for a in order)


def build_predictor_messages(instruction, catalogue, history=None, demos=None):
    """AppWorld's api_predictor chat messages: header (system + app-wise descriptions + 'Understood.'), three demonstrations, the task.
    `catalogue` must include the supervisor and login definitions (the stored prompt lists them).  `demos`: [(instruction, [app.api, ...])];
    default: the three train tasks of the stored prompt, resolved from the history (fallback: the first three train records)."""
    cat = _norm_catalogue(catalogue)
    if demos is None:
        demos = _history_demos(history)
    msgs = [{"role": "system", "content": PREDICTOR_SYSTEM},
            {"role": "user", "content": _descriptions(cat)},
            {"role": "assistant", "content": "Understood."}]
    for ins, apis in demos:
        msgs.append({"role": "user", "content": PREDICTOR_TASK.format(instruction=ins)})
        msgs.append({"role": "assistant", "content": "\n".join(apis)})
    msgs.append({"role": "user", "content": PREDICTOR_TASK.format(instruction=instruction)})
    return msgs


def _history_demos(history):
    if not history:
        return []
    by_ins = {r["instruction"]: r for r in history.get("records", [])}
    recs = [by_ins[i] for i in DEMO_INSTRUCTIONS if i in by_ins] or history.get("records", [])[:3]
    return [(r["instruction"], list(r["all_apis"])) for r in recs]


def render_predictor_prompt(messages):
    """One string for a text-in/text-out predictor callable: role-tagged turns separated by blank lines."""
    return "\n\n".join("[%s]\n%s" % (m["role"], m["content"]) for m in messages)


def parse_predictor_output(text, catalogue):
    """AppWorld's predicted_output_to_apis, in `app__api` names: keep lines that are exactly a catalogue app.api (case-insensitive),
    insert supervisor.complete_task first if absent, unique, first 20 (the cap counts core lines, as in the stored H runs)."""
    allowed = {c["name"].replace("__", ".") for c in _norm_catalogue(catalogue)}
    lines = [x.strip().lower() for x in (text or "").strip().splitlines() if x.strip() and x.strip().lower() in allowed]
    if not lines:
        return []
    if "supervisor.complete_task" not in lines:
        lines.insert(0, "supervisor.complete_task")
    seen, out = set(), []
    for x in lines:
        if x not in seen:
            seen.add(x)
            out.append(x.replace(".", "__"))
    return out[:MAX_PREDICTED]


class ReplayPredictor:
    """Offline replay of stored predictor outputs: {instruction: text}; the prompt's last user turn identifies the task."""

    def __init__(self, answers):
        self.answers = answers
        self.calls = 0

    def __call__(self, prompt):
        self.calls += 1
        last = prompt.rsplit("# Task Instruction\n", 1)[-1].split("\n\n\nList all APIs", 1)[0]
        return self.answers.get(last, "")


# ---------------------------------------------------------------- history (train split only)
def _read_ids(path):
    return [l.strip() for l in open(path) if l.strip()] if os.path.exists(path) else None


def build_history(train_dir, exclude_scenarios=None):
    """Statistics from the train split's instructions and required APIs.  `train_dir`: an AppWorld data root (with datasets/train.txt and tasks/)
    or a directory of task folders.  Reads specs.json and ground_truth/required_apis.json only."""
    root = train_dir
    ids = _read_ids(os.path.join(root, "datasets", "train.txt"))
    tasks_dir = os.path.join(root, "tasks") if ids is not None else root
    if ids is None:
        ids = sorted(d for d in os.listdir(tasks_dir) if os.path.isdir(os.path.join(tasks_dir, d)))
    banned = set()
    for sp in ("dev", "test_normal", "test_challenge"):
        banned |= set(_read_ids(os.path.join(root, "datasets", sp + ".txt")) or [])
    bad = [t for t in ids if t in banned]
    if bad:
        raise ValueError("history refuses non-train tasks: %s" % bad[:3])
    records = []
    for t in ids:
        spec = json.load(open(os.path.join(tasks_dir, t, "specs.json")))
        apis = json.load(open(os.path.join(tasks_dir, t, "ground_truth", "required_apis.json")))
        records.append({"id": t, "instruction": spec["instruction"], "all_apis": list(apis),
                        "needed": sorted(a.replace(".", "__") for a in apis if not is_core(a.replace(".", "__")))})
    return history_from_records(records, exclude_scenarios)


def history_from_records(records, exclude_scenarios=None):
    """Scenario-weighted counts: every scenario (task id before '_') counts once; its tasks share the weight.
    exclude_scenarios (contract v1.1): scenarios whose tasks are left out (leave-one-scenario-out history for train pilots)."""
    ex = set(exclude_scenarios or [])
    records = [r for r in records if r["id"].split("_")[0] not in ex]
    by = collections.OrderedDict()
    for r in records:
        by.setdefault(r["id"].split("_")[0], []).append(r)
    F = collections.Counter()
    C = collections.defaultdict(collections.Counter)
    D = collections.Counter()
    W = collections.defaultdict(collections.Counter)
    app_need = collections.Counter()
    for s, L in by.items():
        w = 1.0 / len(L)
        for r in L:
            needed = set(r["needed"])
            words = set(tokens(r["instruction"]))
            for a in needed:
                F[a] += w
            for a in needed:
                for b in needed:
                    if a != b:
                        C[a][b] += w
            for x in words:
                D[x] += w
                for a in needed:
                    W[x][a] += w
            for ap in {a.split("__")[0] for a in needed}:
                app_need[ap] += w
    h = {"version": CONTRACT_VERSION, "n_tasks": len(records), "n_scenarios": len(by),
         "F": {k: round(v, 6) for k, v in F.items()},
         "C": {a: {b: round(v, 6) for b, v in d.items()} for a, d in C.items()},
         "D": {k: round(v, 6) for k, v in D.items()},
         "W": {x: {a: round(v, 6) for a, v in d.items()} for x, d in W.items()},
         "app_needed": {k: round(v, 6) for k, v in app_need.items()},
         "records": [{"id": r["id"], "instruction": r["instruction"], "all_apis": r["all_apis"], "needed": r["needed"]} for r in records]}
    return h


_EXCL = {}


def _without(history, scenarios):
    key = (id(history), tuple(sorted(scenarios)))
    if key not in _EXCL:
        if len(_EXCL) > 64:
            _EXCL.clear()
        _EXCL[key] = (history, history_from_records(history["records"], scenarios))   # keeps `history` alive so the id stays unique
    return _EXCL[key][1]


# ---------------------------------------------------------------- scoring pieces
def _posterior(h, tool, words, gamma, min_df):
    """Naive-Bayes posterior that `tool` is needed given instruction words (scenario units; shrunk; word evidence tempered by gamma)."""
    N = float(h["n_scenarios"])
    n = h["F"].get(tool, 0.0)
    p = (n + 0.2) / (N + 0.4)
    lo = math.log(p / (1 - p))
    ev = 0.0
    W = h["W"]
    for w in words:
        d = h["D"].get(w, 0.0)
        if d < min_df:
            continue
        pw = d / N
        c = W.get(w, {}).get(tool, 0.0)
        beta = 2.0
        pw_t = (c + beta * pw) / (n + beta)
        pw_n = (d - c + beta * pw) / (N - n + beta)
        pw_t = min(max(pw_t, 1e-3), 1 - 1e-3)
        pw_n = min(max(pw_n, 1e-3), 1 - 1e-3)
        ev += math.log(pw_t / pw_n)        # presence evidence only
    ev = max(-6.0, min(6.0, ev))
    z = lo + gamma * ev
    return 1.0 / (1.0 + math.exp(-z))


def _apps_with_history(h):
    return {a for a, v in h.get("app_needed", {}).items() if v > 0}


def _companions(h, tool, conf, min_scen):
    n = h["F"].get(tool, 0.0)
    if n < min_scen:
        return []
    return [b for b, v in h["C"].get(tool, {}).items() if v / n >= conf]


def _bm25_norm(cat, instruction):
    s = _bm25_for(cat).scores(tokens(instruction))
    m = max(s) or 1.0
    return [x / m for x in s]


def _retrieve_scores(cat, instruction, h, P):
    b = _bm25_norm(cat, instruction)
    words = set(tokens(instruction))
    seen = _apps_with_history(h) if h else set()
    out = []
    for i, c in enumerate(cat):
        s = P["w_bm25"] * b[i]
        if h and c["app"] in seen:
            pr = (h["F"].get(c["name"], 0.0) + 0.1) / (h["n_scenarios"] + 1.0)
            s += P["w_prior"] * math.log(pr / 0.01)
            if P["w_nb"]:
                lift = math.log(max(1e-6, _posterior(h, c["name"], words, 1.0, P["nb_min_df"]) / max(1e-6, pr)))
                s += P["w_nb"] * max(-3.0, min(3.0, lift))
        out.append(s)
    return out


def _rank(cat, scores):
    return [cat[i]["name"] for i in sorted(range(len(cat)), key=lambda i: (-scores[i], cat[i]["name"]))]


def _history_triggers(cat, instruction, h, P):
    words = set(tokens(instruction))
    names = {c["name"] for c in cat}
    out = []
    for t, n in h["F"].items():
        if t in names and n >= P["companion_min_scen"] and _posterior(h, t, words, P["nb_gamma"], P["nb_min_df"]) >= P["trigger_p"]:
            out.append(t)
    return sorted(out)


# ---------------------------------------------------------------- the rule
def initial_exposure(instruction, catalogue, history, params, predictor=None):
    P = dict(DEFAULTS)
    P.update(params or {})
    variant = P["variant"]
    if history and P.get("exclude_scenarios"):       # contract v1.1: rebuild the statistics without those scenarios
        history = _without(history, P["exclude_scenarios"])
    cat = [c for c in _norm_catalogue(catalogue) if not is_core(c["name"])]
    names = {c["name"] for c in cat}
    h = history or None

    def result(declare, used, why):
        seen, out = set(), []
        for t in declare:
            if t in names and t not in seen:
                seen.add(t)
                out.append(t)
        return {"declare": out, "predictor_used": used, "why": why}

    if variant == "none":
        return result([], False, "none: A1 surface, discovery by search")
    if variant in ("model", "model_plus", "retrieve_plus"):
        full_cat = _norm_catalogue(catalogue)
        answer = []
        if predictor is not None:
            msgs = build_predictor_messages(instruction, catalogue, h)
            answer = parse_predictor_output(predictor(render_predictor_prompt(msgs)), catalogue)
        model_set = [t for t in answer if not is_core(t) and t in names]
        used = predictor is not None
        if not model_set:
            fb = P.get("fallback", "none")
            if fb == variant or fb in ("model", "model_plus", "retrieve_plus"):
                fb = "none"
            r = initial_exposure(instruction, catalogue, history, dict(P, variant=fb), None)
            r["predictor_used"] = used
            r["why"] = "%s: %s; fell back to %s (%s)" % (variant, "no predictor" if predictor is None else "no valid predictor line", fb, r["why"])
            return r
        if variant == "model":
            return result(model_set, True, "model: %d predicted non-core tools declared" % len(model_set))
        if variant == "retrieve_plus":
            top = _rank(cat, _retrieve_scores(cat, instruction, h, P))[:int(P["k"])]
            return result(model_set + top, True, "retrieve_plus: model %d plus retrieval top %d" % (len(model_set), int(P["k"])))
        # model_plus
        if h is None:
            return result(model_set, True, "model_plus without history: model only")
        add, why = [], []
        for t in model_set:
            for b in _companions(h, t, P["companion_conf"], P["companion_min_scen"]):
                if b not in model_set and b not in add:
                    add.append(b)
        trig = [t for t in _history_triggers(cat, instruction, h, P) if t not in model_set and t not in add]
        extra = add + trig
        room = max(0, int(P["max_declared"]) - len(model_set))
        post = {t: _posterior(h, t, set(tokens(instruction)), P["nb_gamma"], P["nb_min_df"]) for t in extra}
        extra = sorted(extra, key=lambda t: (-post[t], t))[:room]
        return result(model_set + extra, True, "model_plus: model %d, companions/triggers %d (cap %d)" % (len(model_set), len(extra), int(P["max_declared"])))
    if variant == "core":
        if h is None:
            return result([], False, "core without history: none")
        top = sorted(h["F"], key=lambda t: (-h["F"][t], t))
        top = [t for t in top if t in names][:int(P["core_m"])]
        return result(top, False, "core: the %d most frequently needed train tools" % len(top))
    if variant == "hist":
        if h is None:
            return result([], False, "hist without history: none")
        trig = _history_triggers(cat, instruction, h, P)
        seeds = list(trig)
        for t in trig:
            for b in _companions(h, t, P["companion_conf"], P["companion_min_scen"]):
                if b not in seeds:
                    seeds.append(b)
        return result(seeds[:int(P["max_declared"])], False, "hist: %d history-triggered tools plus companions" % len(seeds))
    if variant == "retrieve":
        top = _rank(cat, _retrieve_scores(cat, instruction, h, P))[:int(P["k"])]
        return result(top, False, "retrieve: BM25 plus history prior, top %d" % int(P["k"]))
    raise ValueError("unknown variant %r" % variant)


def variant_names():
    return ["none", "model", "model_plus", "core", "hist", "retrieve", "retrieve_plus"]
