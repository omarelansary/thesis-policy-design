#!/usr/bin/env python
"""Loader for policy version 4 (WS18; AUTH-100). Nothing older is edited: the comparison loader is checked by its hash, the program it builds is taken from memory, and version 4 is added only for the arm m4_rabk.
m3_rabk (version 3) runs through the same loader unchanged, so that both versions share one program and one environment.
Held-out tasks: only the frozen selection from part 1 (already read), and only for these two arms (hash in inputs/rq/ws18/plans/part1.sha256)."""
import hashlib, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve().parent; W = HERE.parent / "inputs/rq/ws18/plans"
CMP, CMP_SHA, V3F, V2F = HERE / "v5_policy_cmp.py", "acce39fb876eea77", HERE / "v5_policy_v3.py", HERE / "v5_policy_v2.py"
sys.path.insert(0, str(HERE / "rq"))
import policy_modules_v4 as M4  # noqa: E402
raw = CMP.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != CMP_SHA: sys.exit("the comparison loader has changed; nothing was run")
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""
ARM = arg("--arm")
if ARM not in ("m4_rabk", "m3_rabk"): sys.exit("this loader runs m4_rabk and m3_rabk only; nothing was run")
IS4 = ARM == "m4_rabk"
if arg("--split") == "test_challenge" and arg("--task-file-sha256") != (W / "part1.sha256").read_text().strip(): sys.exit("held-out tasks: only the frozen selection from part 1; nothing was run")
g = {"__name__": "cmp", "__file__": str(CMP)}; exec(compile(raw.decode(), "<v5_policy_cmp>", "exec"), g)      # builds version 3's loader text, runs nothing
h = {"__name__": "v3", "__file__": str(V3F)}; exec(compile(g["t"], "<v5_policy_v3>", "exec"), h); s = h["s"]      # builds version 2's loader text with the repairs, runs nothing


def put(old, new, n=1):
    global s
    if s.count(old) != n: sys.exit(f"version 4 does not fit ({s.count(old)} places for {old[:70]!r}); nothing was run")
    s = s.replace(old, new)


if arg("--split") == "test_challenge":      # the two locks, as in v5_policy_heldout1.py
    OLD = "if MEM_ARM != bool(args.mem_file) or (MEM_ARM and HELDOUT):"
    put('if "test_challenge" in sys.argv: sys.exit("version 2 is not authorised on held-out tasks; nothing was run")', f'src = src.replace("{OLD}", "if MEM_ARM != bool(args.mem_file):") if src.count("{OLD}") == 1 else sys.exit("the unlock does not fit the harness; nothing was run")')

ADD = '''
class Surface4(Surface2):
    """Version 4: names of the other tools in the description of the search tool, search in two levels, unlisted tools run when called by name, one stop before what cannot be undone."""

    def __init__(self, definitions, core_names, *a, **k):
        super().__init__(definitions, core_names, *a, **k); L = json.loads(self.tools_json); D = [json.loads(x) for x in self._frozen.values()]
        seeds = [n for n in self.core if not n.endswith("__login") and not n.startswith("supervisor__")]; text = M4.listing(D, set(self.core), seeds)
        for d in L:
            if d["function"]["name"] == self.search_name: d["function"]["description"] = M4.SEARCH_DESC.format(call=self.call_name) + "\\n" + text
        self.tools_json = json.dumps(L, sort_keys=True, separators=(",", ":")); self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest(); MOD.n["R_listing_chars"] = len(text)

    def props(self, n): return json.loads(self._frozen[n])["function"].get("parameters", {}).get("properties", {}) if n in self._frozen else {}

    def _search(self, arguments):
        q = arguments.get("query", "")
        if not isinstance(q, str): return super()._search(arguments)
        text, names = M4.search(q, self.names, [n for n in self.ranker.rank(q) if n in self.names], self._frozen, self.call_name)
        self.searches.append((q, tuple(names))); self.shown.update(names); MOD.n["R_search_exact" if text and text.startswith("[") else "R_search_words"] += 1
        if not names: self.no_matches += 1
        return text or self.no_match_text

    def plan(self, name, arguments):
        if QUIET: return super().plan(name, arguments)
        if name in self.names and name not in self.core and isinstance(arguments, dict): MOD.n["R_direct"] += 1; name, arguments = self.call_name, {"name": name, "arguments": arguments}
        p = super().plan(name, arguments)
        if p["kind"] == "text": MOD.n["R_refusals"] += 1; return {**p, "text": p["text"] + "\\n" + M4.UNLISTED}
        if p["kind"] == "run": p["v4"] = MOD.before_run(p["inner"], p["args"], self.props)
        return p


def run4(p): return MOD.program(p["inner"], p["args"], p["v4"]["stop"], G["CUR"]["surface"].props)


def on_outputs4(outputs, names, event):
    info = {}
    for o in outputs or []:
        i = o.metadata.get("id"); inner, x = names.get(i, (o.metadata.get("function_name"), "")); x = x if isinstance(x, dict) else {}; info[i] = (inner, x)
        if x.get("stop") and (getattr(o, "content", "") or "").startswith(M4.STOP_TEXT.split("{")[0]): names[i] = (x["stop"], x); MOD.looked.add(x["stop"]); event({"kind": "module", "module": "P", "tool": inner, "shown": x["stop"], "chars": len(o.content)})      # what came back is a reading
    R = on_outputs(outputs, names, event)
    for o, r in zip(outputs or [], R):
        inner, x = info[o.metadata.get("id")]; line = MOD.after(inner, o.content or "", r[4], x, G["CUR"]["surface"].names if G["CUR"]["surface"] else set())
        if line: o.content = (o.content or "").rstrip() + "\\n" + line; event({"kind": "module", "module": "W" if "must come from" in line else "F", "tool": inner, "line": line[:300]})
    return R


def mock4(ckw):
    """--mock only: the scripted model uses every new part once."""
    def last(name):
        for m in reversed(ckw.get("messages") or []):
            if m.get("role") == "tool" and m.get("name") == name:
                try: return json.loads(m["content"])
                except ValueError: pass
        return None
    pw = {a["account_name"]: a["password"] for a in last("supervisor__show_account_passwords") or [] if isinstance(a, dict)}; me = G.setdefault("_me", {}).setdefault(G["CUR"]["task"], {}); p = last("tools__call"); me.update(p if isinstance(p, dict) and "email" in p else {})
    order = {"name": "amazon__place_order", "arguments": {"access_token": "amazon_token", "address_id": 999991, "payment_card_id": 999992}}
    return [("supervisor__show_account_passwords", {}), ("supervisor__show_profile", {}), ("amazon__login", {"username": me.get("email", ""), "password": pw.get("amazon", "")}), ("tools__search", {"query": "order everything in the cart"}), ("tools__search", {"query": "amazon__place_order"}),
            ("tools__call", order), ("tools__call", order), ("amazon__show_orders", {"access_token": "amazon_token"}), ("tools__call", {"name": "amazon__show_orders", "arguments": {"access_token": "amazon_token"}}), ("tools__call", {"name": "no_such__tool", "arguments": {}}),
            ("tools__gather", {"name": "amazon__show_orders", "arguments": {"access_token": "amazon_token"}, "all_pages": True, "fields": [], "page_limit": 3})]


# harness, version 4 only
patch('"m3_rvbk"], help="pol', '"m3_rvbk", "m4_rabk"], help="pol')
patch('CUR["v2_names"][ei.metadata["id"]] = (p.get("inner") or name, "")', 'CUR["v2_names"][ei.metadata["id"]] = (p.get("inner") or name, p.get("v4") or "")')
patch('CUR["v2_names"][ei.metadata["id"]] = (str(g_.get("name")), "")', 'CUR["v2_names"][ei.metadata["id"]] = (str(g_.get("name")), {"note": V2.gather_note(g_)})')
patch("""ei.content = f"print({inner}(**{p['args']!r}))\\"""", "ei.content = V4_RUN(p)")
patch("""            declared = [n for n in dict.fromkeys(MEM[CUR["task"]]["tools"]) if n in names and n not in core][:args.max_declared]\\n""", """            declared = [n for n in dict.fromkeys(MEM[CUR["task"]]["tools"]) if n in names and n not in core][:args.max_declared]
            old_ = list(declared); fresh_ = self._policy_exposure(cleaned, names, core, use_memory=False); CUR["rechecked"] = True      # version 4: the remembered list is joined with a fresh prediction, so a later check is not needed
            declared = list(dict.fromkeys(declared + fresh_))[:args.max_declared]
            policy_event({"kind": "module", "module": "J", "remembered": len(old_), "predicted": len(fresh_), "joined": len(declared), "new": [n for n in declared if n not in old_]})
""")
patch('CUR["policy_info"] = {"exposure": "memory", "predictor_calls": 0, "declared_n": len(declared)}', 'CUR["policy_info"] = {"exposure": "memory", "predictor_calls": 1, "declared_n": len(declared)}')


'''
if IS4:
    put("'m3_rvbk')", "'m3_rvbk', 'm4_rabk')")
    put("import policy_modules_v2 as M2, policy_modules_v3 as M3,", "import policy_modules_v2 as M2, policy_modules_v3 as M3, policy_modules_v4 as M4,")
    put('V1 = ARM[:4] in ("m2_r", "m3_r")', 'V1 = ARM[:4] in ("m2_r", "m3_r", "m4_r")')
    put("MOD = M3.Modules3(", f'MOD = M4.Modules4("ABK", stop=json.load(open({str(W / "stop-tools.json")!r}))["stop"]) if ARM == "m4_rabk" else M3.Modules3(')
    put('if __name__ == "__main__":\n    _FS.FixedSurface = Surface2\n', ADD + 'if __name__ == "__main__":\n    _FS.FixedSurface = Surface4\n')
    put('"V2_OUT": on_outputs,', '"V2_OUT": on_outputs4, "V4_RUN": run4,'); put('"V2_MOCK": mock_steps,', '"V2_MOCK": mock4,')
    put('M3.__file__ if ARM.startswith("m3_") else M2.__file__', "M4.__file__")
if __name__ == "__main__": exec(compile(s, "<v5_policy_v2 with version 4>", "exec"), {"__name__": "__main__", "__file__": str(V2F)})
