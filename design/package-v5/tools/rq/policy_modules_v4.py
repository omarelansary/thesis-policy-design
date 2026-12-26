#!/usr/bin/env python3
"""Policy version 4: the five repairs on top of version 3 (AUTH-100; inputs/rq/REPAIRS.md, section 2a). Versions 2 and 3 are frozen and not edited. Pure Python, no request, no grader.
  1 Reach   the description of tools__search lists the other tools of the apps in use (name and arguments), other apps by name; a search gives 10 short lines, an exact name the full definition; an unlisted tool called by its name is run; every refusal says how an unlisted tool is run.
  2 Id      after the refusal of an id the answer names the tools of the app that list this id.
  3 Joined  the remembered list plus a fresh prediction (in the loader, tools/v5_policy_v4.py).
  4 First   a tool that cannot be undone and acts on items its arguments do not name is stopped once if these items were not read in this task; the answer shows them.
  5 Faults  Gather names keys it does not know; a changed page size is reported; a read that meets a server fault is repeated once.
All words that depend on the server's naming are in the class Names. python3 -I tools/rq/policy_modules_v4.py runs the offline tests (those of versions 2 and 3 too)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v2 as M2, policy_modules_v3 as M3

STOP_TEXT = "Not run yet. This call acts on stored items that you have not looked at in this task. {reader} shows now: "      # tested wording (ws17_statefirst.py)
AGAIN = ". Call it again to run it on exactly these."
UNLISTED = "If you meant another tool: a tool that is not in your function list cannot be called by its name; run it with tools__call and its name, or find it with tools__search."      # tested wording (ws17_loopnote.py)
EXISTS = "Every tool listed below exists: never call it unavailable, and go straight to `tools__call` when you see the exact name."      # Hermes Agent (MIT licence), with our helper's name
HITS, EXACT_MAX, ITEMS_MAX = 10, 5, 3000


class Names:
    """The only place that knows how this server names things. For an MCP server: its own readOnlyHint, server name and paging arguments."""
    token, page, size = "access_token", "page_index", "page_limit"
    app = staticmethod(lambda n: n.split("__")[0])
    short = staticmethod(lambda n: n.split("__", 1)[-1])
    reads = staticmethod(lambda n: bool(M2.READS.search(n)))
    login = staticmethod(lambda n: n.endswith("__login"))
    refused_id = re.compile(r"The (?:given )?(.{2,60}?) (?:with id \S+ )?does not (?:exist|belong)")
    fault = r"status code is 5\d\d|timed out|Connection (?:aborted|refused|reset)"

    @staticmethod
    def listers(names, app, ids):
        """Tools of the app that list this kind of id: show_ or search_, and the name ends with the word of the id in the plural (tested rule, ws17_replay_id.py)."""
        return list(dict.fromkeys(d for y in ids for d in sorted(names) if re.search(rf"^{app}__(show|search)_(\w+_)?{y}(s|es)?$", d) and not d.endswith(f"show_{y}")))


SEARCH_DESC = "Search the catalogue of further tools. Keywords give the best matches by name, with arguments and what they do; the exact name of a tool gives its full definition. Run them through {call}."


def signature(d):
    f = d["function"]; p = f.get("parameters") or {}; need = p.get("required") or []
    return f["name"] + "(" + ", ".join(k if k in need else k + "?" for k in p.get("properties") or {} if k != Names.token) + ")"


def first_sentence(t): return re.split(r"(?<=[.!?])\s", " ".join((t or "").split()))[0][:140]


def listing(defs, core, seeds):
    """Text for the description of the search tool; made once per session, so it stays in the cached part. defs = every definition; core = declared names; seeds = the declared names that were chosen for this task."""
    use = {Names.app(n) for n in seeds}; rest = [d for d in defs if d["function"]["name"] not in core]; by = {}
    for d in rest: by.setdefault(Names.app(d["function"]["name"]), []).append(d)
    L = [EXISTS, f"Arguments with ? are optional; {Names.token} is left out here."]
    L += [f"{a}: " + "; ".join(signature(d) for d in sorted(by[a], key=lambda d: d["function"]["name"])) for a in sorted(by) if a in use]
    more = [f"{a} ({len(by[a])} tools)" for a in sorted(by) if a not in use]
    return "\n".join(L + (["Other apps, search them by name or keywords: " + ", ".join(more)] if more else []))


def search(query, names, ranked, frozen, call="tools__call"):
    """(text, names found). An exact name gives the full definition, words give short lines."""
    exact = [n for n in dict.fromkeys(x.replace(".", "__") for x in re.findall(r"\w+?(?:__|\.)\w+", query)) if n in names][:EXACT_MAX]
    if exact: return json.dumps([json.loads(frozen[n]) for n in exact], sort_keys=True), exact
    hits = ranked[:HITS]
    if not hits: return None, []
    return f"{len(hits)} best matches. Run one with {call}; search its exact name for the full definition.\n" + "\n".join(f"{signature(d)}: {first_sentence(d['function'].get('description'))}" for d in (json.loads(frozen[n]) for n in hits)), hits


# Runs in the task's own sandbox: shows the items instead of running the call; if they cannot be read, or there are none, the call runs as usual.
FIRST = '''
def _v4_first(look, before, after, limit):
    import json
    try:
        r = json.loads(json.dumps(look(), default=str))
        r = json.loads(r) if isinstance(r, str) else r
    except Exception:
        return None
    if not r:
        return None
    t = json.dumps(r, ensure_ascii=False, separators=(",", ":"))
    return before + (t if len(t) <= limit else t[:limit] + " ... (cut)") + after
'''


class Modules4(M3.Modules3):
    def __init__(self, on, params=None, stop=None):
        self.stop = stop or {}; super().__init__(on, params)

    def reset(self):
        super().reset(); self.looked, self.stopped, self.size = set(), set(), {}

    def gather(self, a, definition):
        r = super().gather(a, definition)
        if r[0]: self.looked.add(a.get("name"))
        return r

    def gather_note(self, a):
        extra = sorted(set(a) - {"name", "arguments", "for_each", "all_pages", "fields"}) if isinstance(a, dict) else []
        return f"ignored: {', '.join(extra)} (not an argument of {M2.GATHER}; arguments of the reading tool go into \"arguments\")" if extra else ""

    def before_run(self, name, args, props):
        """Called once for every call that is about to run. props = {tool: its argument descriptions}. Returns {"ids", "note", "stop"}."""
        out = {"ids": [k[:-3] for k in args if k.endswith("_id")], "note": "", "stop": None}
        if Names.reads(name) and Names.size in props(name):
            key = name + json.dumps({k: v for k, v in args.items() if k not in (Names.page, Names.size, Names.token)}, sort_keys=True, default=str); n = args.get(Names.size, props(name)[Names.size].get("default", "default")); old = self.size.get(key)
            if args.get(Names.page) and old is not None and old != n: out["note"] = f"Note: earlier pages of this list were read with {Names.size} {old}, this one with {n}, so rows may have been skipped. Use the same {Names.size} for every page."; self.n["F_page_size"] += 1
            else: self.size[key] = n
        r = self.stop.get(name)
        if r and name not in self.stopped and not set(r) & self.looked: self.stopped.add(name); out["stop"] = r[0]; self.n["P_stops"] += 1
        self.looked.add(name)
        return out

    def program(self, name, args, stop, props):
        """The code for one call. A stopped call reads the items first; a read is tried a second time after a server fault."""
        run = f"{name}(**{args!r})"
        if stop: return FIRST + f"_s = _v4_first(lambda: {stop}(**{ {k: v for k, v in args.items() if k in props(stop) and k not in (Names.page, Names.size)}!r}), {STOP_TEXT.format(reader=stop)!r}, {AGAIN!r}, {ITEMS_MAX})\nprint({run} if _s is None else _s)\n"
        if Names.reads(name): return f"try:\n    print({run})\nexcept Exception as _e:\n    if not __import__('re').search({Names.fault!r}, str(_e)):\n        raise\n    print({run})\n"
        return f"print({run})"

    def after(self, inner, text, error, info, names):
        """The line that is added to an answer, or ''."""
        add = [info["note"]] if info.get("note") else []; m = Names.refused_id.search(text) if error else None
        if m and info.get("ids"):
            word = m[1].lower().replace(" ", "_"); ids = [i for i in info["ids"] if i == word] or info["ids"]; L = Names.listers(names, Names.app(inner), ids)[:3]
            if L: add.append(f"The id must come from an earlier answer. Tools of {Names.app(inner)} that list it: {', '.join(L)}."); self.n["W_named"] += 1
        return "\n".join(add)


def test():
    import contextlib, io
    M3.test(); D = lambda n, d="Does it. More.", req=(), **p: {"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": {k: v for k, v in p.items()}, "required": list(req)}}}
    defs = [D("shop__show_cart", access_token={}), D("shop__place_order", "Place an order for all items. Long text.", ("card_id", "access_token"), access_token={}, card_id={}, note={}), D("shop__show_cards", access_token={}), D("shop__show_card", access_token={}, card_id={}), D("mail__show_threads", page_index={}, page_limit={"default": 5}), D("mail__login"), D("shop__login")]
    fz = {d["function"]["name"]: json.dumps(d) for d in defs}; props = lambda n: json.loads(fz[n])["function"]["parameters"]["properties"]
    t = listing(defs, {"mail__login", "shop__login", "shop__show_cart"}, ["shop__show_cart"]); assert "shop__place_order(card_id, note?)" in t and "shop__show_cart(" not in t and "mail (1 tools)" in t and "show_threads" not in t and "login" not in t, t
    t, f = search("place an order", set(fz), ["shop__place_order"], fz); assert f == ["shop__place_order"] and "shop__place_order(card_id, note?): Place an order for all items." in t and "Long text" not in t
    for q in ("shop__place_order", "definition of shop.place_order please"): t, f = search(q, set(fz), [], fz); assert f == ["shop__place_order"] and json.loads(t)[0]["function"]["description"].endswith("Long text.")
    assert search("zzz", set(fz), [], fz) == (None, [])
    S = {"shop__place_order": ["shop__show_cart"]}; m = Modules4("ABK", stop=S); ran = []
    env = {"shop__show_cart": lambda access_token: [{"product": "old lamp"}] if access_token == "T" else 1 / 0, "shop__place_order": lambda **k: ran.append(k) or "ordered"}
    def go(code, e=env):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): exec(code, dict(e))
        return b.getvalue().strip()
    a = {"access_token": "T", "card_id": 3}; i = m.before_run("shop__place_order", a, props); assert i["stop"] == "shop__show_cart" and i["ids"] == ["card"]
    t = go(m.program("shop__place_order", a, i["stop"], props)); assert t == 'Not run yet. This call acts on stored items that you have not looked at in this task. shop__show_cart shows now: [{"product":"old lamp"}]. Call it again to run it on exactly these.' and not ran, t
    i = m.before_run("shop__place_order", a, props); assert i["stop"] is None and go(m.program("shop__place_order", a, None, props)) == "ordered" and ran == [a]
    m = Modules4("ABK", stop=S); m.before_run("shop__show_cart", {"access_token": "T"}, props); assert m.before_run("shop__place_order", a, props)["stop"] is None      # looked before: no stop
    m = Modules4("ABK", stop=S); m.gather({"name": "shop__show_cart", "arguments": {}, "fields": []}, defs[0]); assert m.before_run("shop__place_order", a, props)["stop"] is None
    m = Modules4("ABK", stop=S); b = {**a, "access_token": "wrong"}; assert go(m.program("shop__place_order", b, "shop__show_cart", props)) == "ordered"      # the items cannot be read: the call runs, never blocked
    assert go(m.program("shop__place_order", a, "shop__show_cart", props), {**env, "shop__show_cart": lambda access_token: []}) == "ordered"
    E = "Execution failed. Traceback ...\nException: Response status code is 422:\n{\"message\":\"The card with id 3 does not exist.\"}"; m = Modules4("ABK")
    assert m.after("shop__place_order", E, True, {"ids": ["address", "card"]}, set(fz)) == "The id must come from an earlier answer. Tools of shop that list it: shop__show_cards." and m.after("shop__place_order", "fine", False, {"ids": ["card"]}, set(fz)) == "" and m.after("mail__show_threads", E, True, {"ids": ["card"]}, set(fz)) == ""
    assert "shop__show_cards" in m.after("shop__place_order", E.replace("The card with id 3 does not exist", "The given card does not belong to you, so you cannot access it"), True, {"ids": ["card"]}, set(fz))
    g = lambda **k: m.before_run("mail__show_threads", k, props)["note"]; assert g(page_index=0) == "" and g(page_index=1) == "" and "page_limit 5, this one with 20" in g(page_index=1, page_limit=20) and g(page_index=0, page_limit=20) == "" and g(page_index=1, page_limit=20) == ""
    assert "page_limit" in m.gather_note({"name": "x", "arguments": {}, "fields": [], "page_limit": 3}) and m.gather_note({"name": "x", "arguments": {}, "fields": []}) == ""
    k = []
    def bad(msg, n):
        def f(): k.append(1); return "ok" if len(k) > n else (_ for _ in ()).throw(Exception(msg))
        return f
    c = m.program("mail__show_threads", {}, None, props); assert go(c, {"mail__show_threads": bad("Response status code is 503", 1)}) == "ok" and len(k) == 2
    k.clear()
    try: go(c, {"mail__show_threads": bad("Response status code is 422", 1)}); raise SystemExit("a refusal must not be repeated")
    except Exception as e: assert "422" in str(e) and len(k) == 1
    assert m.program("shop__place_order", a, None, props).startswith("print(")      # a change is never repeated
    print("version 4 module tests ok")


if __name__ == "__main__": test()
