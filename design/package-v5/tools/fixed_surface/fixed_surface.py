"""Benchmark-agnostic fixed tool surface (V5-R′ arm A1; AUTH-037 Stage 0 implementation preparation).

The model sees a CONSTANT tools array for the whole session: the core definitions, `search_tools` and `call_tool`. A search returns the
full definitions of the best matches as TEXT; the model then calls any tool, core or discovered, through `call_tool` (name + arguments).
Nothing here knows a benchmark: it takes OpenAI-style definitions and an `executor(name, arguments) -> str` supplied by an adapter.

Invariants (V5-R02 and V5-R12), checked by `assert_unchanged()` and the tests: the serialized array is byte-identical on every request, its
order is fixed (core sorted by name, then the two surface tools), and no operation of this class edits it.
Bookkeeping for the recall diagnostic (`18`, section 10): which searchable tools were shown, which tools were called, and which calls went to a
tool that had not been shown (the model guessed or knew it).
Not here, deliberately: the V5-R17 stop (a secondary, unvalidated arm), memory seeding, any benchmark adapter, any model client.
"""
import hashlib
import json
import math
import re

SEARCH_NAME, CALL_NAME = "search_tools", "call_tool"   # defaults; an adapter may rename them (AppWorld needs one "__" in a tool name)


def _words(s):
    return [w for w in re.split(r"[^a-z0-9]+", s.lower().replace("__", " ").replace("_", " ")) if w]


def _doc_text(d):
    fn = d["function"]
    props = fn.get("parameters", {}).get("properties", {})
    return " ".join([fn["name"], fn.get("description", "")] + list(props) + [str(v.get("description", "")) for v in props.values()])


class BM25:
    """Okapi BM25 (k1 = 1.2, b = 0.75) over names, descriptions, parameter names and parameter descriptions: the ranker of P1 and P3."""

    def __init__(self, docs, k1=1.2, b=0.75):
        self.docs = docs
        self.tf = [_words(_doc_text(d)) for d in docs]
        self.avg = sum(map(len, self.tf)) / max(len(self.tf), 1)
        df = {}
        for t in self.tf:
            for w in set(t):
                df[w] = df.get(w, 0) + 1
        n = len(docs)
        self.idf = {w: math.log(1 + (n - c + 0.5) / (c + 0.5)) for w, c in df.items()}
        self.k1, self.b = k1, b

    def rank(self, query):
        q = _words(query)
        scores = []
        for i, t in enumerate(self.tf):
            s = 0.0
            for w in q:
                f = t.count(w)
                if f:
                    s += self.idf[w] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * len(t) / self.avg))
            if s > 0:
                scores.append((s, i))
        scores.sort(key=lambda x: (-x[0], x[1]))
        return [self.docs[i]["function"]["name"] for _, i in scores]


def _tool(name, description, props, required):
    return {"type": "function", "function": {"name": name, "description": description,
            "parameters": {"type": "object", "properties": props, "required": required}}}


def surface_defs(search_name=SEARCH_NAME, call_name=CALL_NAME):
    """The two surface tools; their descriptions name each other so the model knows how to use a result."""
    search = _tool(search_name, "Search the catalogue of further tools by keywords. Returns the full definitions of the best matches; "
                   f"call them through {call_name}.", {"query": {"type": "string", "description": "keywords describing the tool you need"}},
                   ["query"])
    call = _tool(call_name, "Run a tool from the catalogue (or a core tool) by its exact name.",
                 {"name": {"type": "string", "description": "exact tool name"},
                  "arguments": {"type": "object", "description": "arguments of that tool, as in its definition"}}, ["name", "arguments"])
    return search, call


SEARCH_DEF, CALL_DEF = surface_defs()


class FixedSurface:
    """See the module docstring. Definitions are copied on construction (a later mutation of the caller's dicts changes nothing); what the model
    sees is built only from those frozen copies. The harness should verify the array it actually sends with `assert_request_tools(tools)`."""

    def __init__(self, definitions, core_names, executor=None, k=3, ranker=None, no_match_text="no_match",
                 search_name=SEARCH_NAME, call_name=CALL_NAME):
        if not isinstance(k, int) or k < 1:
            raise ValueError("k must be an integer >= 1")
        frozen = {}
        for d in definitions:
            n = d["function"]["name"]
            if n in frozen:
                raise ValueError(f"duplicate definition {n}")
            if n in (search_name, call_name):
                raise ValueError(f"a catalogue definition may not be called {n}")
            frozen[n] = json.dumps(d, sort_keys=True)          # immutable text; every output is re-parsed from it
        core_names = list(dict.fromkeys(core_names))
        missing = [n for n in core_names if n not in frozen]
        if missing:
            raise ValueError(f"core names not in the catalogue: {missing[:3]}")
        self._frozen, self.core = frozen, sorted(core_names)
        self.names = set(frozen)
        searchable = [json.loads(frozen[n]) for n in frozen if n not in set(core_names)]
        self.ranker = ranker or BM25(searchable)
        self.executor, self.k, self.no_match_text = executor, k, no_match_text
        self.search_name, self.call_name = search_name, call_name
        search_def, call_def = surface_defs(search_name, call_name)
        self.tools_json = json.dumps([json.loads(frozen[n]) for n in self.core] + [search_def, call_def], sort_keys=True, separators=(",", ":"))
        self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest()
        # bookkeeping for the diagnostics promised in 18, section 10
        self.shown, self.called, self.undiscovered_calls, self.searches = set(), [], [], []
        self.no_matches = self.direct_attempts = self.unknown_calls = self.bad_args = self.executor_errors = 0
        self.routes = []   # (route, name): "call_tool" or "direct" (a core tool called by its own name)

    def tools(self):
        """The constant tools array (a fresh parsed copy; the serialized form never changes)."""
        return json.loads(self.tools_json)

    @staticmethod
    def _body_hash(tools):
        return hashlib.sha256(json.dumps(tools, sort_keys=True, separators=(",", ":")).encode()).hexdigest()

    def assert_unchanged(self):
        """Internal consistency of the surface's own serialization (catches accidental assignment only)."""
        if hashlib.sha256(self.tools_json.encode()).hexdigest() != self.tools_hash:
            raise AssertionError("the tools array changed within the session (V5-R02)")

    def assert_request_tools(self, tools):
        """The real guard (V5-R12): the harness passes the tools array it is about to SEND on every request; it must hash to the constant."""
        if self._body_hash(tools) != self.tools_hash:
            raise AssertionError("the tools array in the request differs from the constant surface (V5-R02, V5-R12)")

    def _search(self, arguments):
        query = arguments.get("query", "")
        if not isinstance(query, str):
            self.bad_args += 1
            return "error: query must be a string"
        names = [n for n in self.ranker.rank(query) if n in self.names][: self.k]
        self.searches.append((query, tuple(names)))
        if not names:
            self.no_matches += 1
            return self.no_match_text
        self.shown.update(names)
        return json.dumps([json.loads(self._frozen[n]) for n in names], sort_keys=True)

    def _run(self, route, name, arguments):
        self.called.append(name)
        self.routes.append((route, name))
        return dict(kind="run", inner=name, args=arguments, text=None)

    def _call_plan(self, arguments):
        name, args = arguments.get("name", ""), arguments.get("arguments", {})
        if isinstance(args, str):
            try:
                args = json.loads(args)
            except ValueError:
                args = False          # unparsable: an error to the model, not a silent call without arguments
        if args is None:
            args = {}
        if not isinstance(name, str) or not isinstance(args, dict):
            self.bad_args += 1
            return dict(kind="text", text=f"error: {self.call_name} needs a string name and an object of arguments")
        if name not in self.names:
            self.unknown_calls += 1
            return dict(kind="text", text=f"error: unknown tool {name!r}; use {self.search_name} to find tools")
        if name not in self.core and name not in self.shown:
            self.undiscovered_calls.append(name)
        return self._run("call_tool", name, args)

    def plan(self, name, arguments):
        """Decide what one tool call of the model means and do all bookkeeping, without executing anything. Returns a dict:
        kind 'search' or 'text' (a result text to show the model), or kind 'run' (execute `inner` with `args` in the benchmark's
        environment and show its output). Never raises on model-driven input."""
        self.assert_unchanged()
        if not isinstance(arguments, dict):
            self.bad_args += 1
            return dict(kind="text", text="error: arguments must be a JSON object")
        if name == self.search_name:
            return dict(kind="search", text=self._search(arguments))
        if name == self.call_name:
            return self._call_plan(arguments)
        if name in self.core:
            return self._run("direct", name, arguments)
        if name in self.names:   # a discovered tool called by its own name: the likeliest wrapper failure
            self.direct_attempts += 1
            return dict(kind="text", text=f"error: {name!r} is not a direct tool; call it as {self.call_name}(name={name!r}, arguments={{...}})")
        self.unknown_calls += 1
        return dict(kind="text", text=f"error: {name!r} is not an offered tool")

    def handle(self, name, arguments):
        """plan() plus execution through `executor(name, arguments) -> str` (for adapters whose environment is a Python callable)."""
        p = self.plan(name, arguments)
        if p["kind"] != "run":
            return p["text"]
        try:
            return self.executor(p["inner"], p["args"])
        except Exception as e:  # noqa: BLE001 - a tool failing is the tool's result, not the harness's crash
            self.executor_errors += 1
            return f"error: {p['inner']} raised {type(e).__name__}: {str(e)[:200]}"

    def failure_counts(self):
        """Counts for the pilot's wrapper-failure share: calls that did not reach an executor because of the wrapper, and executor errors."""
        return dict(direct_attempts=self.direct_attempts, unknown_calls=self.unknown_calls, bad_args=self.bad_args,
                    executor_errors=self.executor_errors, undiscovered_calls=len(self.undiscovered_calls),
                    reached_executor=len(self.called))

    def recall(self, needed):
        """Share of the needed non-core tools that search showed (the pre-specified diagnostic), and how many of them were called."""
        needed = set(needed) - set(self.core)
        if not needed:
            return dict(needed=0, shown=0, called=0, recall=float("nan"))
        return dict(needed=len(needed), shown=len(needed & self.shown), called=len(needed & set(self.called)),
                    recall=len(needed & self.shown) / len(needed))
