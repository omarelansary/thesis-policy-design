#!/usr/bin/env python3
"""Search by keywords and meaning, joined (WS27; AUTH-120). One part for the search agent and for the policy. It gives an order of ALL tools for a query; what is printed stays the caller's business.
Keywords: the BM25 of fixed_surface, unchanged. Meaning: Qwen3-Embedding-4B on the university route, tool vectors stored beforehand, one request per new query. Joined by reciprocal rank, constant 60, first 100 of each, as measured in WS26.
If the server does not answer after TRIES attempts, this one query is ranked by keywords alone and counted (event "search", how "keywords only").
  policy_modules_search.py vectors     the stored tool vectors (needs the server)
  policy_modules_search.py test        offline checks"""
import array, collections, json, math, operator, os, pathlib, sys, time
HERE = pathlib.Path(__file__).resolve().parent; PK = HERE.parents[1]; F = PK / "inputs/rq/ws27"; MODEL, TRIES = "Qwen/Qwen3-Embedding-4B", 6
sys.path[:0] = [p for p in (str(HERE), str(PK / "tools/fixed_surface")) if p not in sys.path]
dot = getattr(math, "sumprod", None) or (lambda a, b: sum(map(operator.mul, a, b))); INSTR = "Instruct: Given a search for a tool, retrieve the tool descriptions that match it\nQuery: "
S = {"ask": None, "event": lambda r: None, "names": None, "vec": None, "seen": {}}


def unit(v): z = math.sqrt(dot(v, v)); return [x / z for x in v]


def client(url, key):
    """The key stays inside this function; it is never written or printed."""
    import requests
    h = {"Authorization": "Bearer " + key}; u = url.rstrip("/") + "/embeddings"
    def ask(texts):
        r = requests.post(u, headers=h, json={"model": MODEL, "input": texts}, timeout=30); r.raise_for_status(); j = r.json()
        return [unit(x["embedding"]) for x in sorted(j["data"], key=lambda x: x["index"])], (j.get("usage") or {}).get("prompt_tokens")
    return ask


def setup(ask, event=None):
    m = json.load(open(F / "tool-vectors.json")); a = array.array("f"); a.frombytes((F / "tool-vectors.f32").read_bytes()); d = m["size"]; assert len(a) == d * len(m["names"]) and m["model"] == MODEL
    S.update(ask=ask, names=m["names"], vec=[a[i * d:(i + 1) * d].tolist() for i in range(len(m["names"]))]); S["text"] = m["texts_sha256"]
    if event: S["event"] = event


def meaning(q):
    if q in S["seen"]: return S["seen"][q]
    for k in range(TRIES if S["ask"] else 0):
        try: v, n = S["ask"]([INSTR + q]); break
        except Exception as e:  # noqa: BLE001 - the search must answer; the failure is counted
            err = type(e).__name__
            if k < TRIES - 1: time.sleep(min(30, 2 ** k))
    else: S["event"]({"type": "search_rank", "how": "keywords only", "error": err if S["ask"] else "no server"}); return None
    s = [dot(v[0], x) for x in S["vec"]]; S["seen"][q] = [S["names"][i] for i in sorted(range(len(s)), key=lambda i: -s[i])[:100]]; S["event"]({"type": "search_rank", "how": "joined", "tokens": n}); return S["seen"][q]


class Joined:
    """Stands in place of BM25(docs); rank(query) gives every tool either way found among its first 100."""
    def __init__(self, docs):
        import fixed_surface as fs
        self.bm = fs.BM25(docs); self.have = {d["function"]["name"] for d in docs}; miss = self.have - set(S["names"])
        if miss: raise ValueError(f"no stored vector for {sorted(miss)[:3]}")

    def rank(self, q):
        kw = self.bm.rank(q); m = meaning(q) if q.strip() else None
        if m is None: return kw
        c = collections.Counter()
        for L in (kw[:100], [n for n in m if n in self.have]):
            for i, n in enumerate(L): c[n] += 1 / (61 + i)
        return [n for n, _ in c.most_common()]


def search_surface(Base, M4, M5):
    """The search agent's surface with this order and version 5's short answer: ten lines, the exact name gives the full definition. Nothing else changes; the tool's description says what it now returns."""
    class Strong(Base):
        def __init__(self, definitions, core_names, *a, **k):
            super().__init__(definitions, core_names, *a, **k); L = json.loads(self.tools_json)
            for d in L:
                if d["function"]["name"] == self.search_name: d["function"]["description"] = M4.SEARCH_DESC.format(call=self.call_name)
            import hashlib
            self.tools_json = json.dumps(L, sort_keys=True, separators=(",", ":")); self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest(); self.every = Joined([json.loads(x) for x in self._frozen.values()])

        def _search(self, arguments):
            q = arguments.get("query", "")
            if not isinstance(q, str): return super()._search(arguments)
            own = set(self.core); text, names, mine = M5.search(q, self.names - own, own, [n for n in self.every.rank(q) if n in self.names], self._frozen, self.call_name); self.searches.append((q, tuple(names))); self.shown.update(names)
            if not names and not mine: self.no_matches += 1
            return text or self.no_match_text
    return Strong


def docs(): return json.load(open(F / "catalogue.json"))      # all 469 tools, as the environment gives them


def vectors():
    """Child process of the launcher."""
    import fixed_surface as fs, hashlib
    D = docs(); N = sorted(D); T = [fs._doc_text(D[n]) for n in N]; ask = client(os.environ["SCADS_BASE_URL"], os.environ.pop("SCADS_API_KEY")); V = []
    for i in range(0, len(T), 64): V += ask(T[i:i + 64])[0]
    a = array.array("f", [x for v in V for x in v]); (F / "tool-vectors.f32").write_bytes(a.tobytes()); json.dump({"model": MODEL, "size": len(V[0]), "names": N, "texts_sha256": hashlib.sha256("\n".join(T).encode()).hexdigest()}, open(F / "tool-vectors.json", "w")); print(len(V), "tools,", len(V[0]), "numbers each")


def test():
    import policy_modules_v4 as M4, policy_modules_v5 as M5, fixed_surface as fs
    log = []; setup(None, log.append); D = docs(); J = Joined(list(D.values())); q = "spotify follow artist"; assert J.rank(q) == J.bm.rank(q) and log[-1]["how"] == "keywords only"
    O = json.load(open(PK / "inputs/rq/ws26/live/rank-qwen.json")); i = S["names"].index("spotify__follow_artist"); S["ask"] = lambda t: ([S["vec"][i]], 5); r = J.rank(q); assert r[0] == "spotify__follow_artist" and log[-1] == {"type": "search_rank", "how": "joined", "tokens": 5}; n = len(log); J.rank(q); assert len(log) == n      # asked once
    core = [n for n in D if n.endswith("__login") or n.startswith("supervisor__")]; X = search_surface(fs.FixedSurface, M4, M5)(list(D.values()), core, None, k=3, search_name="tools__search", call_name="tools__call"); assert X._search({"query": q}).startswith("[{"); t = X._search({"query": "follow a singer on spotify"}); assert t.count("\n") == 10 and "spotify__follow_artist(" in t and "access_token" in t, t
    X.assert_unchanged(); assert len(X.searches[-1][1]) == 10; f = X._search({"query": "spotify__follow_artist"}); assert '"parameters"' in f and X._search({"query": 3}).startswith("error"); assert X.plan("tools__call", {"name": "spotify__follow_artist", "arguments": {"artist_id": 1}})["kind"] == "run"
    old = fs.FixedSurface(list(D.values()), core, None, k=3, search_name="tools__search", call_name="tools__call"); a, b = json.loads(old.tools_json), json.loads(X.tools_json); assert [x["function"]["name"] for x in a] == [x["function"]["name"] for x in b] and sum(x != y for x, y in zip(a, b)) == 1      # only the search tool's description differs
    print("search module: tests ok;", len(D), "tools,", len(core), "always there")


if __name__ == "__main__":
    if "--price" in sys.argv: vectors()
    elif sys.argv[1:] == ["test"]: test()
    elif sys.argv[1:] == ["vectors"]:
        p = F / "live/phase-vectors.json"; p.write_text(json.dumps({"base_url": json.load(open(PK / "inputs/rq/ws25/plans/phase-first-gptoss.json"))["base_url"], "model": MODEL, "auth": "AUTH-120"})); s = (HERE / "run_launch.py").read_text(); assert s.count('"tools/v5_policy.py"') == 1
        g = {"__name__": "launch", "__file__": str(HERE / "run_launch.py")}; exec(compile(s.replace('"tools/v5_policy.py"', '"tools/rq/policy_modules_search.py"'), "run_launch(ws27)", "exec"), g); g["main"](["--phase-file", str(p), "--"])
    else: sys.exit(__doc__)
