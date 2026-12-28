#!/usr/bin/env python3
"""Code writing in the policy (AUTH-117; inputs/rq/ws24/PROTOCOL-2026-12-28.md). Two versions, both on top of version 5, which is frozen and not edited. No request of its own except the known predictor's.
  tool   our agent gets tools__program: the model writes a short program in which every tool is a function. It replaces tools__gather and the for_each of tools__call. Everything else of version 5 stays.
  code   the benchmark's code-writing agent gets our early choice: calls, arguments and return shapes of the tools chosen beforehand stand in its first message, with the names of the other tools of these apps.
Shared: Guard sits around the tool functions themselves, so what cannot be undone is held back once inside programs too (same list, same words as version 5).
python3 -I tools/rq/policy_modules_code.py   runs the offline tests."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v4 as M4, policy_modules_v5 as M5

PROGRAM, MARK, OUT_MAX, MODE, MOD, RET, CFG = "tools__program", "# program", 8000, None, None, {}, {}
Names = M5.Names
PROGRAM_TEXT = ("Run a short Python program in which every tool, listed or not, is a function under its exact name, for example page = shop__show_orders(access_token=shop_token, page_index=0). "
                "Use it for whatever takes more than one or two calls: read all pages in a loop; join, filter, sort and count; make the same change for many items. "
                "You get back only what the program prints, so print just the facts you need. Variables stay for later programs; after a login the variable <app>_token holds the access token. "
                "A refused call raises an exception and ends the program; what ran before it stays done.")
STOPPED = " The program ended at this call; what ran before it stays done."
_ns = {}; exec(M5.STOP, _ns); first = _ns["_v5_first"]


def shape(x):
    """An example answer as field names only: [{song_id, title, artists: [{id, name}]}]"""
    if isinstance(x, dict): return "{" + ", ".join(k + (": " + shape(v) if isinstance(v, (dict, list)) and v else "") for k, v in x.items()) + "}"
    if isinstance(x, list): return "[" + (shape(x[0]) if x else "") + "]"
    return type(x).__name__


def returns(doc): return shape((doc.get("response_schemas") or {}).get("success"))


def describe(doc):
    """One tool for the code-writing agent: call, purpose, arguments that need a word, answer."""
    P = doc.get("parameters") or []; arg = lambda p: p["name"] if p.get("required") else f"{p['name']}={p.get('default')!r}"
    L = [f"apis.{doc['app_name']}.{doc['api_name']}({', '.join(arg(p) for p in P)})", "  " + " ".join(str(doc.get("description") or "").split())]
    for p in P:
        if p["name"] in (Names.token, Names.page): continue
        c = "; ".join(p.get("constraints") or []); L.append(f"  {p['name']} ({p.get('type')}): " + " ".join(str(p.get("description") or "").split()) + (f" [{c}]" if c else ""))
    return "\n".join(L + ["  returns " + returns(doc)])


def first_message(docs, chosen):
    """The text added to the task of the code-writing agent. docs = {tool: standard description}; chosen = the tools of the early choice."""
    use = list(dict.fromkeys(Names.app(n) for n in chosen)); by = {}
    for n in sorted(docs):
        if n not in chosen and not n.endswith("__login"): by.setdefault(Names.app(n), []).append(n.split("__", 1)[1])
    L = ["# APIs chosen for this task beforehand", "These specifications are complete, so call these APIs without looking them up. They are a guess from the task: others may be needed, and not all of these are.", ""]
    L += [describe(docs[n]) for a in use for n in ([a + "__login"] if a + "__login" in docs else []) + [c for c in chosen if Names.app(c) == a]]
    L += ["", "Other APIs of these apps, names only (look one up with apis.api_docs.show_api_doc before you use it):"] + [f"{a}: " + ", ".join(by.get(a, [])) for a in use]
    return "\n".join(L)


class Guard:
    """Around every tool function. Does nothing while no program runs, so single calls of version 5 are as before."""
    def __init__(self, mod): self.mod, self.on, self.calls, self.read, self.stops = mod, False, [], set(), 0

    def wrap(self, name, fn, peer):
        def tool(*a, **k):
            if not self.on: return fn(*a, **k)
            m = self.mod; k = m.real(k); r = m.stop.get(name)
            if r and name not in m.stopped and not set(r) & m.looked:
                m.stopped.add(name); look = r[0]; t = first(lambda: peer(look)(**{x: v for x, v in k.items() if x == Names.token}), name, look, sorted(m.mine), M4.ITEMS_MAX); self.read.add(look)
                if t: self.stops += 1; self.calls.append([name, "held back"]); raise RuntimeError(t + STOPPED)
            self.read.add(name)
            try: out = fn(*a, **k)
            except Exception: self.calls.append([name, "refused"]); raise
            self.calls.append([name, "ok"]); tok = out.get("access_token") if isinstance(out, dict) else None
            if Names.login(name):
                if isinstance(tok, str): m.tok[Names.app(name) + "_token"] = tok
            elif not Names.reads(name): m.mine.update(str(v) for x, v in k.items() if Names.is_id(x))
            return out
        tool.__name__ = name; return tool

    def run(self, execute, code):
        """execute = the environment's own function. What a program has read counts as looked at only once the program is over, because only then the model can have seen it."""
        self.on, self.calls, self.read = True, [], set()
        try: return execute(code)
        finally: self.on = False; self.mod.looked |= self.read


def arguments(text):
    """The arguments of a call. A complete object followed only by closing marks (brackets, a quote), and plain line breaks inside a text, are read; anything else fails as before."""
    text = text.strip(); o, end = json.JSONDecoder(strict=False).raw_decode(text)
    if text[end:].strip(" \n\t}])\""): raise ValueError("more than closing marks after the arguments")
    return o


def surface(Base):
    class SurfaceProgram(Base):
        def __init__(self, definitions, core_names, *a, **k):
            super().__init__(definitions, core_names, *a, **k); full = lambda f: f["description"].rstrip(" .") + "." + (f" Returns {RET[f['name']]}." if RET.get(f["name"]) else ""); L = []
            for d in json.loads(self.tools_json):
                f = d["function"]
                if f["name"] == "tools__gather": continue
                if f["name"] == self.call_name: f["description"] = f["description"].replace(M5.LIST_TEXT, ""); f["parameters"]["properties"].pop("for_each")
                elif f["name"] not in self.core_fixed(): f["description"] = full(f)
                L.append(d)
            for n, t in self._frozen.items(): d = json.loads(t); d["function"]["description"] = full(d["function"]); self._frozen[n] = json.dumps(d, sort_keys=True)
            L.append({"type": "function", "function": {"name": PROGRAM, "description": PROGRAM_TEXT, "parameters": {"type": "object", "properties": {"code": {"type": "string", "description": "the Python program"}}, "required": ["code"]}}})
            import hashlib
            self.tools_json = json.dumps(L, sort_keys=True, separators=(",", ":")); self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest()

        def core_fixed(self): return {self.search_name, *(n for n in self.core if n.startswith("supervisor__") or Names.login(n))}

        def plan(self, name, arguments):
            if name != PROGRAM: return super().plan(name, arguments)
            self.assert_unchanged(); code = arguments.get("code") if isinstance(arguments, dict) else None
            if not isinstance(code, str) or not code.strip(): self.bad_args += 1; return dict(kind="text", text=f"error: {PROGRAM} needs the program as text in \"code\"")
            m = re.search(r"```(?:python)?\n(.*?)```", code, re.S); code = m[1] if m else code; self.called.append(PROGRAM); MOD.n["X_programs"] += 1
            return dict(kind="run", inner=PROGRAM, args={"code": code}, text=None, v4={"ids": [], "note": "", "stop": None, "code": code})
    return SurfaceProgram


def runner(old): return lambda p: MARK + "\n" + p["v4"]["code"] if p["v4"].get("code") else old(p)


def setup(mode, mod, **cfg):
    global MODE, MOD
    MODE, MOD = mode, mod; CFG.update(cfg)
    if mode == "tool":      # a result line of the search shows what the tool returns
        old = M5.signature; M5.signature = lambda d: old(d) + (f" -> {RET[d['function']['name']][:200]}" if RET.get(d["function"]["name"]) else "")


def docs_of(world): return {f"{a}__{n}": json.loads(json.dumps(d)) for a, x in dict(world.task.api_docs).items() if a != "api_docs" and isinstance(x, dict) for n, d in dict(x).items() if isinstance(d, dict)}


def install(agent, world, H):
    """At the start of every task. H = the harness's own names."""
    docs = docs_of(world); RET.clear(); RET.update({n: returns(d) for n, d in docs.items()}); g = Guard(MOD); ns, execute, cur = world.shell.user_ns, world.execute, H["CUR"]
    if MODE == "code": MOD.reset(); MOD.n = type(MOD.n)()
    peer = lambda n: world.apis[n.split("__", 1)[0]][n.split("__", 1)[1]]
    for app, info in world.apis.items():
        if app == "api_docs": continue
        for api in list(info.keys()):
            n = f"{app}__{api}"; info[api] = g.wrap(n, info[api], peer)
            if n in ns: ns[n] = info[api]

    def run(code):
        if MODE == "tool" and not code.startswith(MARK): return execute(code)
        if MODE == "tool": ns.update(MOD.tok)
        out = g.run(execute, code); H["event"]({"type": "program", "calls": g.calls, "chars": len(out)})
        if MODE == "tool": cur["called"].extend(n for n, how in g.calls if how != "held back"); out = out if len(out) <= OUT_MAX else out[:OUT_MAX] + f"\n... (cut, {len(out) - OUT_MAX} more characters; print less)"
        if g.stops: H["policy_event"]({"kind": "module", "module": "P", "in_program": True, "stops": g.stops}); g.stops = 0
        return out
    world.execute = run
    if MODE == "code": early(agent, world, H, docs)


def early(agent, world, H, docs):
    """The early choice of version 5 (reused list or the predictor's one request) in front of the code-writing agent."""
    import run_hooks
    cur, task = H["CUR"], H["CUR"]["task"]; mem = (CFG["mem"].get(task) or {}).get("tools"); core = lambda n: n.startswith("supervisor__") or Names.login(n); names = set(docs); fixed = {n for n in names if core(n)}
    if mem is not None: chosen, why = [n for n in dict.fromkeys(mem) if n in names - fixed][:12], "memory hit"
    else:
        F = [d["function"] for d in world.task.api_docs.function_calling() if not d["function"]["name"].startswith("api_docs__")]; par = json.loads(json.dumps(CFG["params"]))
        cat = [{"name": f["name"], "app": f["name"].split("__")[0], "description": f.get("description", ""), "parameters": json.loads(json.dumps(f.get("parameters", {})))} for f in F]
        if CFG["loo"]: par["exclude_scenarios"] = [task.rsplit("_", 1)[0]]

        def ask(prompt):
            out = agent.language_model.generate([{"role": "user", "content": str(prompt)}])
            if out.get("error"): raise H["Stop"]("the exposure predictor call failed; a failed predictor must not count as a finished task (AU5)")
            return out.get("content") or ""
        chosen, _ = run_hooks.check_exposure(CFG["exposure"].initial_exposure(world.task.instruction, cat, json.loads(json.dumps(CFG["history"])), par, ask), names, fixed, 12); why = "predicted"
    H["policy_event"]({"kind": "exposure", "declared": chosen, "why": why, "predictor_used": why == "predicted"}); cur["seeds"] = chosen
    if chosen: agent.messages[-1]["content"] = agent.messages[-1]["content"].rstrip() + "\n\n" + first_message(docs, chosen) + "\n\n"


def mock(ckw):
    """--mock only: programs that log in, page through, hide the token, fail, and are held back before an order."""
    P = lambda c: (PROGRAM, {"code": c})
    return [P("pw = {a['account_name']: a['password'] for a in supervisor__show_account_passwords()}; me = supervisor__show_profile()\nr = amazon__login(username=me['email'], password=pw['amazon'])\nprint(r)"),
            P("rows = []\ni = 0\nwhile True:\n    page = amazon__show_orders(access_token=amazon_token, page_index=i)\n    if not page: break\n    rows += page; i += 1\nprint(len(rows), 'orders on', i, 'pages')"), P("print(len(rows)); amazon__show_product(product_id=-5)"),
            P("import os; os.system('ls')"), P("print('x' * 20000)"), P("print(amazon__add_product_to_cart(access_token='amazon_token', product_id=1, quantity=1))"), P("print(amazon__place_order(access_token=amazon_token, address_id=999991, payment_card_id=999992))"),
            P("print(amazon__place_order(access_token=amazon_token, address_id=999991, payment_card_id=999992))"), ("amazon__show_cart", {"access_token": "amazon_token"}), (PROGRAM, {}), ("tools__search", {"query": "show orders"}), ("tools__search", {"query": "amazon__show_orders"})]


def test():
    D = {"app_name": "shop", "api_name": "show_orders", "description": "List orders.", "parameters": [{"name": "access_token", "required": True, "type": "string"}, {"name": "page_index", "required": False, "default": 0, "type": "integer"}, {"name": "sort", "required": False, "default": "-id", "type": "string", "description": "Order.", "constraints": ["a or b"]}], "response_schemas": {"success": [{"order_id": 1, "items": [{"id": 1, "name": "x"}], "tags": []}]}}
    assert returns(D) == "[{order_id, items: [{id, name}], tags}]" and shape("x") == "str"
    t = describe(D); assert t.startswith("apis.shop.show_orders(access_token, page_index=0, sort='-id')\n  List orders.\n  sort (string): Order. [a or b]\n  returns [{order_id") and "access_token (" not in t
    docs = {"shop__show_orders": D, "shop__login": {**D, "api_name": "login"}, "shop__add_x": D, "mail__send": D}; t = first_message(docs, ["shop__show_orders"]); assert "apis.shop.login(" in t and t.endswith("shop: add_x") and "mail" not in t
    m = M5.Modules5("ABK", stop={"shop__place_order": ["shop__show_cart"]}); m.reset(); ran = []; cart = [{"product_id": 7, "name": "lamp"}]
    env = {"shop__show_cart": lambda access_token: cart, "shop__place_order": lambda **k: ran.append(k) or {"message": "ordered"}, "shop__login": lambda **k: {"access_token": "T" * 30}, "shop__add_x": lambda **k: 1 / 0 if k["product_id"] == 0 else {"message": "added"}}
    g = Guard(m); w = {}; w.update({n: g.wrap(n, f, lambda x: env[x]) for n, f in env.items()}); go = lambda c: g.run(lambda s: exec(s, w), c)
    w["shop__place_order"](access_token="x"); assert len(ran) == 1 and not g.calls      # no program running: nothing changes
    go("t = shop__login(username='u', password='p')['access_token']"); assert m.tok == {"shop_token": "T" * 30} and g.calls == [["shop__login", "ok"]]
    try: go("shop__add_x(access_token='shop_token', product_id=7)\nshop__place_order(access_token=t, card_id=1)"); raise SystemExit("the stop did not hold")
    except RuntimeError as e: assert "Everything in it was added by you" in str(e) and str(e).endswith(STOPPED)
    assert len(ran) == 1 and g.calls[-1] == ["shop__place_order", "held back"]; go("shop__place_order(access_token='shop_token', card_id=1)"); assert ran[-1]["access_token"] == "T" * 30      # once only; the name stands for the token
    m.reset(); go("c = shop__show_cart(access_token='x')"); go("shop__place_order(access_token='x')"); assert len(ran) == 3      # looked at in an earlier program: not held back
    m.reset()
    try: go("c = shop__show_cart(access_token='x')\nshop__place_order(access_token='x')"); raise SystemExit("the stop did not hold")
    except RuntimeError as e: assert "Not added by you in this task: lamp" in str(e)      # read in the same program: the model has not seen it yet
    m.reset(); cart.clear(); go("shop__place_order(access_token='x')"); assert len(ran) == 4      # nothing stored: runs
    try: go("shop__add_x(product_id=0)")
    except ZeroDivisionError: assert g.calls == [["shop__add_x", "refused"]] and not g.on
    assert arguments('{"code": "a\\nb"}\n }') == {"code": "a\nb"} == arguments('{"code": "a\nb"}')
    for bad in ('{"code": "a', '{"a": 1} {"b": 2}', ""):
        try: arguments(bad); raise SystemExit("bad arguments were read")
        except ValueError: pass
    print("code modules: tests ok")


if __name__ == "__main__": test()
