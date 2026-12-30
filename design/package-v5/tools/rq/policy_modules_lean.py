#!/usr/bin/env python3
"""Version 6, the lean start (AUTH-128; inputs/rq/ws31/PROTOCOL-2026-12-30.md), on top of version 5 with programs (policy_modules_code.py). Nothing older is edited.
  Lines      the chosen tools, the logins and the account tools stand as one short line each (arguments with their limits, what comes back, purpose) in the description of tools__search; the tool that ends the task with its full text. Declared are the three helpers only.
  One door   every tool is run through tools__call or in a program, and the worked examples show it so. Reason (fault check of 30 December): a server may allow only declared names in a call; GLM wanted supervisor__show_profile and was made to write supervisor__complete_task, the only declared name that begins alike.
  Open       an exact name in tools__search gives the full definition, also of a listed tool; up to eight names at once.
  Shortlist  the prediction reads the 160 best tools of a word search joined with the training history, not all 469; no model is asked for this. The same for the check of version 5 that predicts after an early search; opening a listed tool is not such a search.
  Step       second variant only: ODFuse's rule for the size of a step (arXiv 2612.28010, rule 9 of its published prompt, shortened, its words for code put into words for our tools).
python3 -I tools/rq/policy_modules_lean.py   runs the offline tests."""
import collections, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v4 as M4, policy_modules_v5 as M5, policy_modules_code as MC

DONE, KEEP, OPEN_MAX, STEP = "supervisor__complete_task", 160, 8, False
Names = M5.Names
HEAD = ("Tools expected for this task, one line each: arguments (? = optional), what comes back, purpose. They are ready: run one with tools__call, or use it in a program. "
        "If an argument, a limit or a format is not clear from the line, search the exact names first, several at once; that opens the full descriptions.")
UNLISTED = "Every tool is run with tools__call and its exact name, or in a program. If you meant another tool, find it with tools__search."
OWN = ("Already in your own list, call directly by name:", "Already in the list above, run with tools__call:")
STEP_TEXT = (" Plan each step in two phases. An operation is one tool call or one calculation on values already seen. Phase 1, select: put into this step every operation for which you already have (i) all you need to decide whether it should run, (ii) all values for its arguments, and (iii) the state and limits the app may check. "
             "For every operation that is not ready, fetch in this same step what is missing. The step holds exactly these: not fewer, which wastes steps, and not more, which acts on things you have not seen. Phase 2, print: print only what the next decision has to read; if it depends on the meaning of a free text, print the text; values that are only passed on stay in variables.")


def shortlist(cat, instruction, history, params, exclude, X, keep=KEEP):
    """The part of the catalogue the prediction reads: everything always loaded, and the best `keep` others, in the old order. X = policy_exposure."""
    P = {**X.DEFAULTS, **(params or {})}; h = X._without(history, exclude) if history and exclude else history or None; C = [c for c in X._norm_catalogue(cat) if not X.is_core(c["name"])]
    top = set(X._rank(C, X._retrieve_scores(C, instruction, h, P))[:keep]); return [c for c in cat if X.is_core(c["name"]) or c["name"] in top]


def limits(v):
    """What the schema itself says about allowed values, in a few words."""
    m = v.get("maximum"); L = [f"at most {m}"] if isinstance(m, (int, float)) and m < 10 ** 6 else []
    return "; ".join(L + ([f"one of {', '.join(map(str, v['enum']))}"] if v.get("enum") else []) + ([str(v["format"])] if v.get("format") else []))


def line(d):
    s, P = M5.signature(d), (d["function"].get("parameters") or {}).get("properties") or {}; a, z = s.split("(", 1); args, rest = z.split(")", 1); out = []
    for k in [x for x in args.split(", ") if x]: t = limits(P.get(k.rstrip("?")) or {}); out.append(f"{k} ({t})" if t else k)
    return f"{a}({', '.join(out)}){rest}: {M4.first_sentence(d['function'].get('description'))}"


def logins(defs):
    """Logins that take the same arguments with the same meaning share a line."""
    by = collections.OrderedDict()
    for d in defs:
        f = d["function"]; P = (f.get("parameters") or {}).get("properties") or {}; by.setdefault(tuple((k, " ".join(str(v.get("description") or "").split()).rstrip(".")) for k, v in P.items()), []).append(Names.app(f["name"]))
    return [f"<app>__login({', '.join(f'{k} = {t}' if t else k for k, t in key)}) -> access_token; <app> = {', '.join(sorted(a))}" for key, a in by.items()]


def lines(defs):
    """defs = the definitions of everything that was loaded before the task."""
    n = lambda d: d["function"]["name"]; D = sorted(defs, key=n)
    full = lambda d: M5.signature(d) + ": " + " ".join(d["function"]["description"].split()) + "".join(f" {k}: " + " ".join(str(v.get("description") or "").split()) + (f" One of {', '.join(map(str, v['enum']))}." if v.get("enum") else "") for k, v in ((d["function"].get("parameters") or {}).get("properties") or {}).items())
    return "\n".join([HEAD] + [full(d) for d in D if n(d) == DONE] + logins([d for d in D if Names.login(n(d))]) + [line(d) for d in D if n(d).startswith("supervisor__") and n(d) != DONE] + [line(d) for d in D if not Names.login(n(d)) and not n(d).startswith("supervisor__")])


def examples(messages):
    """The worked examples with every call through tools__call. Changes nothing in what the examples do."""
    k = 0
    for m in messages:
        for c in m.get("tool_calls") or []:
            f = c["function"]
            if not f["name"].startswith("tools__"): f["arguments"], f["name"] = json.dumps({"name": f["name"], "arguments": json.loads(f["arguments"] or "{}")}), "tools__call"; k += 1
        if m.get("role") == "tool" and not str(m.get("name", "tools__")).startswith("tools__"): m["name"] = "tools__call"
    return k


def surface(Base):
    class SurfaceLean(Base):
        def __init__(self, definitions, core_names, *a, **k):
            super().__init__(definitions, core_names, *a, **k); self.lined, self.opened = set(self.core), False; L = []
            for d in json.loads(self.tools_json):
                f = d["function"]
                if f["name"] in self.lined: continue
                if f["name"] == self.search_name: a_, b_ = f["description"].split("\n", 1); f["description"] = a_ + "\n" + lines([json.loads(self._frozen[n]) for n in self.lined]) + "\n" + b_
                if f["name"] == MC.PROGRAM and STEP: f["description"] += STEP_TEXT
                L.append(d)
            self.tools_json = json.dumps(L, sort_keys=True, separators=(",", ":")); self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest(); self.n_tools = len(L)

        def _search(self, arguments):
            q = arguments.get("query", "") if isinstance(arguments, dict) else ""
            if not isinstance(q, str): return super()._search(arguments)
            ranked = [n for n in self.every.rank(q) if n in self.names]; text, names, mine = M5.search(q, self.names, set(), ranked, self._frozen, self.call_name); exact = bool(text) and "[{" in text; self.opened = exact and set(names) <= self.lined
            if exact: MC.MOD.n["O_opened"] += len(names); MC.MOD.n["O_opened_listed"] += len(set(names) & self.lined)
            else: text, names, mine = M5.search(q, self.names - self.lined, self.lined, ranked, self._frozen, self.call_name); text = text and text.replace(*OWN)
            self.searches.append((q, tuple(names))); self.shown.update(names); MC.MOD.n["R_search_exact" if exact else "R_search_words"] += 1; MC.MOD.n["R_own_named"] += bool(mine)
            if not names and not mine: self.no_matches += 1
            return text or self.no_match_text
    return SurfaceLean


def setup(step):
    global STEP
    STEP = bool(step); M4.EXACT_MAX, M4.UNLISTED = OPEN_MAX, UNLISTED


def mock(ckw):
    """--mock only: the script of the program tool, then a listed tool opened, a listed and an unlisted tool called by name, several names opened at once."""
    t = {"access_token": "amazon_token"}
    return MC.mock(ckw) + [("tools__search", {"query": "amazon__login supervisor__show_profile"}), ("supervisor__show_profile", {}), ("supervisor__show_addresses", {}), ("amazon__show_wish_list", t), ("tools__search", {"query": "amazon__show_wish_list, amazon__show_cart and amazon__show_orders"}), ("tools__search", {"query": "wish list"}), ("no_such__tool", {})]


def test():
    MC.test(); D = lambda n, req=(), desc="Does it. More words.", **p: {"type": "function", "function": {"name": n, "description": desc, "parameters": {"type": "object", "properties": p, "required": list(req)}}}; T = {"type": "string"}
    defs = [D("shop__login", ("username", "password"), username={**T, "description": "Your account email."}, password={**T, "description": "Your account password."}), D("mail__login", ("username", "password"), username={**T, "description": "Your account email."}, password={**T, "description": "Your account password."}), D("phone__login", ("username", "password"), username={**T, "description": "Your account phone_number."}, password={**T, "description": "Your account password."}),
            D("supervisor__show_profile"), D(DONE, answer={}), D("shop__show_cart", ("access_token",), access_token=T, page_limit={"type": "integer", "maximum": 20, "description": "the size"}, order={**T, "enum": ["up", "down"]}), D("shop__add_x", ("access_token",), access_token=T), D("mail__send")]
    t = lines([d for d in defs if d["function"]["name"] not in (DONE, "shop__add_x")]).split("\n"); assert t[0] == HEAD and "<app> = mail, shop" in t[1] and "username = Your account email" in t[1] and "<app> = phone" in t[2] and t[3].startswith("supervisor__show_profile()") and "shop__show_cart(access_token, page_limit? (at most 20), order? (one of up, down))" in "\n".join(t) and "More words" not in "\n".join(t), t

    class Base:      # the parts of the stacked surface that are used here
        search_name, call_name, no_match_text = "tools__search", "tools__call", "no_match"
        def __init__(self, definitions, core): self.core = sorted(core); self._frozen = {d["function"]["name"]: json.dumps(d) for d in definitions}; self.names = set(self._frozen); self.searches, self.shown, self.no_matches = [], set(), 0; self.every = type("R", (), {"rank": lambda s, q: [n for n in sorted(self.names) if any(w in n for w in q.split())]})(); self.tools_json = json.dumps([json.loads(self._frozen[n]) for n in self.core] + [D("tools__search", desc="Search.\nEvery tool listed below exists."), D("tools__call"), D("tools__program", desc="Run.")])
    old = MC.MOD, STEP, M4.EXACT_MAX, M4.UNLISTED; MC.MOD = type("M", (), {"n": collections.Counter()})(); setup(True); core = ["shop__login", "mail__login", "phone__login", "supervisor__show_profile", DONE, "shop__show_cart"]; s = surface(Base)(defs, core); A = {d["function"]["name"]: d["function"]["description"] for d in json.loads(s.tools_json)}
    assert set(A) == {"tools__search", "tools__call", "tools__program"} and s.n_tools == 3 and A["tools__search"].startswith("Search.\n" + HEAD) and A["tools__search"].endswith("Every tool listed below exists.") and A["tools__program"].endswith("stay in variables.") and s.tools_hash == hashlib.sha256(s.tools_json.encode()).hexdigest()
    r = s._search({"query": "shop__show_cart"}); assert "the size" in r and MC.MOD.n["O_opened_listed"] == 1      # a listed tool opens
    r = s._search({"query": "shop__show_cart, shop__add_x and mail__send"}); assert len(json.loads(r)) == 3 and s.searches[-1][1] == ("mail__send", "shop__add_x", "shop__show_cart")
    r = s._search({"query": "add cart"}); assert "Already in the list above, run with tools__call: shop__show_cart" in r and not s.opened and "shop__add_x(access_token): Does it." in r and "the size" not in r, r
    assert s._search({"query": "zzz"}) == "no_match" and "Does it. More words." in s._search({"query": DONE}) and s.opened and DONE + "(answer?): Does it. More words. answer: " in A["tools__search"]
    m = [{"role": "assistant", "tool_calls": [{"id": "1", "function": {"name": "shop__login", "arguments": "{\"username\": \"u\"}"}}]}, {"role": "tool", "name": "shop__login", "tool_call_id": "1", "content": "x"}, {"role": "user", "content": "t"}]
    assert examples(m) == 1 and json.loads(m[0]["tool_calls"][0]["function"]["arguments"]) == {"name": "shop__login", "arguments": {"username": "u"}} and m[1]["name"] == "tools__call" and examples(m) == 0
    setup(False); assert "two phases" not in surface(Base)(defs, core).tools_json; MC.MOD, M4.EXACT_MAX, M4.UNLISTED = old[0], old[2], old[3]
    import policy_exposure as X
    C = [{"name": n, "app": n.split("__")[0], "description": x, "parameters": {}} for n, x in (("shop__login", "Login"), ("shop__show_cart", "Show the cart"), ("shop__show_orders", "Show all orders"), ("mail__send", "Send a mail"), (DONE, "done"))]
    assert [c["name"] for c in shortlist(C, "send a mail to my friend", None, {}, [], X, keep=1)] == ["shop__login", "mail__send", DONE]
    print("lean start: tests ok")


if __name__ == "__main__": test()
