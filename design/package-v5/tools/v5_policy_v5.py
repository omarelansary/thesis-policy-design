#!/usr/bin/env python
"""Loader for policy version 5 (WS20; AUTH-105). Nothing older is edited: version 4's loader is checked by its hash, its text is taken from memory, and version 5 takes the place of version 4 in it.
Runs m5_rabk (version 5) and m3_rabk (version 3) in one program and one environment; m3_rabk is the same as through version 4's loader.
Held-out tasks: only the frozen selection from part 1 (already read, counts as practice), hash in inputs/rq/ws20/plans/part1.sha256."""
import hashlib, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; V4F, SHA = HERE / "v5_policy_v4.py", "368688212beb3fe2"
sys.path.insert(0, str(HERE / "rq"))
import policy_modules_v5 as M5  # noqa: E402,F401
raw = V4F.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != SHA: sys.exit("version 4's loader has changed; nothing was run")
t = raw.decode()


def put5(old, new, n=1):
    global t
    if t.count(old) != n: sys.exit(f"version 5 does not fit ({t.count(old)} places for {old[:70]!r}); nothing was run")
    t = t.replace(old, new)


ADD5 = '''
class Surface5(Surface4):
    """Version 5: names without arguments, tools__call with a list, new words of the stop."""

    def __init__(self, definitions, core_names, *a, **k):
        super().__init__(definitions, core_names, *a, **k); L = json.loads(self.tools_json); D = [json.loads(x) for x in self._frozen.values()]
        text = M5.listing(D, set(self.core), [n for n in self.core if not n.endswith("__login") and not n.startswith("supervisor__")], self.call_name)
        for d in L:
            f = d["function"]
            if f["name"] == self.search_name: f["description"] = M4.SEARCH_DESC.format(call=self.call_name) + "\\\\n" + text
            if f["name"] == self.call_name: f["description"] += M5.LIST_TEXT; f["parameters"]["properties"]["for_each"] = M5.EACH
        self.tools_json = json.dumps(L, sort_keys=True, separators=(",", ":")); self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest(); MOD.n["R_listing_chars"] = len(text)

        self.every = type(self.ranker)(D)      # version 3's ranking, over every tool, so that the agent's own are found too

    def _search(self, arguments):
        q = arguments.get("query", "")
        if not isinstance(q, str): return super()._search(arguments)
        own = {n for n in self.core if n not in (self.search_name, self.call_name)}; text, names, mine = M5.search(q, self.names - own, own, [n for n in self.every.rank(q) if n in self.names], self._frozen, self.call_name)
        self.searches.append((q, tuple(names))); self.shown.update(names); MOD.n["R_search_exact" if text and "[{" in text else "R_search_words"] += 1; MOD.n["R_own_named"] += bool(mine)
        if not names and not mine: self.no_matches += 1
        return text or self.no_match_text

    def plan(self, name, arguments):
        if QUIET or name != self.call_name or not isinstance(arguments, dict) or "for_each" not in arguments: return super().plan(name, arguments)
        each, a = arguments["for_each"], {k: v for k, v in arguments.items() if k != "for_each"}; inner = a.get("name")
        if not each or not isinstance(inner, str) or inner not in self.names: return super().plan(name, a)
        calls, err = MOD.list_args(arguments, self.props(inner))
        if err: self.assert_unchanged(); self.bad_args += 1; MOD.n["L_errors"] += 1; return dict(kind="text", text=err)
        if len(calls) == 1: return super().plan(name, {"name": inner, "arguments": calls[0][1]})
        if M5.Names.reads(inner):      # a list of readings: the same program as tools__gather, every field
            fixed = {k: v for k, v in calls[0][1].items() if k not in calls[0][0]}; prog, no = MOD.gather({"name": inner, "arguments": fixed, "for_each": [s for s, _ in calls], "fields": []}, json.loads(self._frozen[inner]))
            if no: return dict(kind="text", text=no)
            p = self.plan_for_gather(self.call_name, {"name": inner, "arguments": {}}); MOD.n["L_reads"] += 1; p["v4"] = {"prog": prog}; return p
        p = super(Surface4, self).plan(name, {"name": inner, "arguments": calls[0][1]})
        if p["kind"] == "run": info = MOD.before_run(inner, p["args"], self.props); p["v4"] = {**info, "stop": None, "each": [(s, MOD.real(c)) for s, c in calls]}
        return p


def run5(p): return p["v4"]["prog"] if p["v4"].get("prog") else MOD.list_program(p["inner"], p["v4"]["each"]) if p["v4"].get("each") else MOD.program(p["inner"], p["args"], p["v4"]["stop"], G["CUR"]["surface"].props)


def on_outputs5(outputs, names, event):
    info = {}
    for o in outputs or []:
        i = o.metadata.get("id"); inner, x = names.get(i, (o.metadata.get("function_name"), "")); x = x if isinstance(x, dict) else {}; k = None; stopped = bool(x.get("stop")) and (getattr(o, "content", "") or "").startswith(M5.CHECK)
        if stopped: names[i] = (x["stop"], x); MOD.looked.add(x["stop"]); event({"kind": "module", "module": "P", "tool": inner, "shown": x["stop"], "chars": len(o.content), "foreign": "Not added by you" in o.content})      # what came back is a reading
        if x.get("prog"):
            o.content, k0 = MOD.result(M2.GATHER, o.content or "")
            event({"kind": "module", "module": "L", "tool": inner, "reading": True, **(k0 or {"broken": o.content[:300]})})
        if x.get("each"):
            o.content, k = MOD.list_result(o.content or "")
            event({"kind": "module", "module": "L", "tool": inner, **({**k, "done": len(k["done"])} if k else {"broken": (o.content or "")[:300]})})
        info[i] = (inner, x, stopped, k)
    R = on_outputs(outputs, names, event)
    for o, r in zip(outputs or [], R):
        inner, x, stopped, k = info[o.metadata.get("id")]
        if k: MOD.mine.update(str(v) for j in k["done"] for q, v in x["each"][j][1].items() if M5.Names.is_id(q))
        elif not r[4] and not stopped and not (o.content or "").startswith("Not run"): MOD.mine.update(x.get("mine") or [])
        line = MOD.after(inner, o.content or "", r[4] or bool(k and k["refused"]), x, G["CUR"]["surface"].names if G["CUR"]["surface"] else set())
        if line: o.content = (o.content or "").rstrip() + "\\\\n" + line; event({"kind": "module", "module": "W" if "must come from" in line else "F", "tool": inner, "line": line[:300]})
    return R


def mock5(ckw):
    """--mock only: version 4's script, then lists (cart items of which some do not exist; none exists) and a list of readings, twice; at the end a search for a tool of its own list."""
    S = mock4(ckw); t = {"access_token": "amazon_token"}
    return S + [("tools__call", {"name": "amazon__add_product_to_cart", "arguments": {**t, "quantity": 1}, "for_each": [{"product_id": 1}, {"product_id": 99999991}, {"product_id": 2}]}), ("tools__call", {"name": "amazon__add_product_to_cart", "arguments": t, "for_each": [{"product_id": 99999990 + i} for i in range(5)]}),
                ("tools__call", {"name": "amazon__show_orders", "arguments": t, "for_each": [{"page_index": 0}, {"page_index": 1}]}), ("tools__call", {"name": "amazon__show_orders", "arguments": t, "for_each": [{"page_index": 0}, {"page_index": 1}]}), ("amazon__show_cart", t), ("tools__call", {"name": "amazon__show_cart", "arguments": t}), ("tools__search", {"query": "get_current_date_and_time"}), ("tools__search", {"query": "remove product from cart"}), ("tools__search", {"query": "delete_product_from_cart"}), ("phone__get_current_date_and_time", {})]


'''
a, z = t.index('patch("""            declared = [n for n in dict.fromkeys(MEM'), t.index("'''\nif IS4:")      # version 4's joined list goes; the clock comes
t = t[:a] + '''patch("                seeds = self._policy_exposure(cleaned, set(names), set(core))\\\\n", "                seeds = V5_CLOCK(self._policy_exposure(cleaned, set(names), set(core)), set(names), set(core))\\\\n")
''' + t[z:]
put5('if ARM not in ("m4_rabk", "m3_rabk")', 'if ARM not in ("m5_rabk", "m3_rabk")'); put5('IS4 = ARM == "m4_rabk"', 'IS4 = ARM == "m5_rabk"'); put5('W = HERE.parent / "inputs/rq/ws18/plans"', 'W = HERE.parent / "inputs/rq/ws20/plans"')
put5('patch(\'"m3_rvbk"], help="pol\', \'"m3_rvbk", "m4_rabk"], help="pol\')', 'patch(\'"m3_rvbk"], help="pol\', \'"m3_rvbk", "m5_rabk"], help="pol\')')
put5("""put("'m3_rvbk')", "'m3_rvbk', 'm4_rabk')")""", """put("'m3_rvbk')", "'m3_rvbk', 'm5_rabk')")""")
put5("policy_modules_v3 as M3, policy_modules_v4 as M4,\")", "policy_modules_v3 as M3, policy_modules_v4 as M4, policy_modules_v5 as M5,\")")
put5('("m2_r", "m3_r", "m4_r")', '("m2_r", "m3_r", "m5_r")'); put5('M4.Modules4("ABK", stop=json.load(open({str(W / "stop-tools.json")!r}))["stop"]) if ARM == "m4_rabk"', 'M5.Modules5("ABK", stop=json.load(open({str(HERE.parent / "inputs/rq/ws18/plans/stop-tools.json")!r}))["stop"]) if ARM == "m5_rabk"')
put5("_FS.FixedSurface = Surface2\\n', ADD + 'if", "_FS.FixedSurface = Surface2\\n', ADD.split('# harness, version 4 only')[0] + ADD5 + '# harness, version 5 only' + ADD.split('# harness, version 4 only')[1] + 'if"); put5("_FS.FixedSurface = Surface4\\n'", "_FS.FixedSurface = Surface5\\n'")
put5('"V2_OUT": on_outputs4, "V4_RUN": run4,', '"V2_OUT": on_outputs5, "V4_RUN": run5, "V5_CLOCK": M5.with_clock,'); put5('"V2_MOCK": mock4,', '"V2_MOCK": mock5,'); put5('"M4.__file__")', '"M5.__file__")')
t = t.replace("if IS4:\n", "ADD5 = " + repr(ADD5.replace("\\\\n", "\\n")) + "\nif IS4:\n", 1)
if __name__ == "__main__": exec(compile(t, "<v5_policy_v4 with version 5>", "exec"), {"__name__": "__main__", "__file__": str(V4F)})
