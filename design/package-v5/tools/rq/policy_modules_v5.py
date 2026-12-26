#!/usr/bin/env python3
"""Policy version 5 (AUTH-105; inputs/rq/REPAIRS.md section 0, WD-224). Versions 2 to 4 are frozen and not edited. Pure Python, no request, no grader.
Kept from version 4: search in two levels, unlisted tools run when called by name, the sentence after a refusal, the listing tool named after a refused id, the small faults. New against version 4:
  Names   the other tools of the apps in use stand in the description of tools__search by name only, without arguments (ws19 test 6).
  List    tools__call takes for_each: the same change for many items in one step (ws19 test 4). At most 50 items. Every item is tried, because a refused call changes nothing; only a server fault stops the list, because then it is not known whether the change was made. If something was refused, the answer names what is done. With a reading tool the list reads, as tools__gather does.
  Stop    before what cannot be undone: new words, and which items the agent did not add itself (ws19 test 3).
  Repeat  the corrected refusing stop (policy_modules_next.SameStep).
  Clock   the tool that tells date and time is always loaded.
  Search  a result line shows access_token where the tool needs it; a tool that is already in the agent's own list is named as such (until now the search looked only through the others and was silent about it); a name without its app part counts as an exact name.
  Gone    the fresh prediction joined to the remembered list.
python3 -I tools/rq/policy_modules_v5.py   runs the offline tests (those of versions 2 to 4 and of the corrected stop too)."""
import json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v2 as M2, policy_modules_v4 as M4, policy_modules_next as NX

LIST_MAX, SHOW_MAX, OWN_TOP = 50, 6000, 3
CHECK = "Not run yet; this is a check, not an error."
EXISTS = "Every tool listed below exists: never call it unavailable. Only the names are given: search the exact name first to get its definition, then run it with {call}."
LIST_TEXT = " It can also make the same change for many items in one step, with any tool, also one from your list: put the items in for_each instead of sending one call after another."      # tested wording (ws19_repeat.py)
EACH = {"type": "array", "items": {"type": "object"}, "description": "one object per item with the arguments that differ, for example [{\"note_id\": 1}, {\"note_id\": 2}]; at most 50; leave out for a single call"}


class Names(M4.Names):
    clock = re.compile(r"(current|now|today).*(date|time)|(date|time).*(current|now|today)")
    is_id = staticmethod(lambda k: k.endswith("_id"))


def clocks(names):
    """Reading tools whose name says that they tell the current date or time."""
    return sorted(n for n in names if Names.clock.search(Names.short(n)) and re.match(r"(get|show)_", Names.short(n)))


def with_clock(seeds, names, core): return list(seeds) + [n for n in clocks(names) if n not in seeds and n not in core]


def listing(defs, core, seeds, call):
    """As in version 4, without the arguments. The clock alone does not make its app one in use."""
    seeds = [n for n in seeds if n not in clocks(seeds)]; use = {Names.app(n) for n in seeds}; by = {}
    for d in defs:
        n = d["function"]["name"]
        if n not in core: by.setdefault(Names.app(n), []).append(n)
    L = [EXISTS.format(call=call)] + [f"{a}: " + ", ".join(sorted(by[a])) for a in sorted(by) if a in use]; more = [f"{a} ({len(by[a])} tools)" for a in sorted(by) if a not in use]
    return "\n".join(L + (["Other apps, search them by name or keywords: " + ", ".join(more)] if more else []))


def signature(d):
    f = d["function"]; p = f.get("parameters") or {}; need = p.get("required") or []; return f["name"] + "(" + ", ".join(k if k in need else k + "?" for k in p.get("properties") or {}) + ")"


def search(query, others, own, ranked, frozen, call):
    """(text, names of other tools shown, own tools named). ranked = every tool, best first; others and own = names; frozen = {name: definition as text}."""
    norm = lambda t: re.sub(r"[^a-z0-9]+", "_", t.lower()).strip("_"); q = norm(query); words = set(re.findall(r"\w+__\w+", query.replace(".", "__")))
    exact = [n for n in sorted(others | own) if n in words or q in (norm(n), norm(Names.short(n)))]; mine = [n for n in dict.fromkeys([n for n in exact if n in own] + [n for n in ranked[:OWN_TOP] if n in own])]
    L = [f"Already in your own list, call directly by name: {', '.join(mine)}."] if mine else []; ex = [n for n in exact if n in others][:M4.EXACT_MAX]
    if ex: return "\n".join(L + [json.dumps([json.loads(frozen[n]) for n in ex], sort_keys=True)]), ex, mine
    if exact: return L[0], [], mine      # asked for by name, and the agent has it: nothing else to show
    hits = [n for n in ranked if n in others][:M4.HITS]
    if hits: L += [f"{len(hits)} best matches{' among the other tools' if mine else ''}. Run one with {call}; search its exact name for the full definition. Arguments with ? are optional."] + [f"{signature(d)}: {M4.first_sentence(d['function'].get('description'))}" for d in (json.loads(frozen[n]) for n in hits)]
    return "\n".join(L) or None, hits, mine


# Runs in the task's own sandbox.
STOP = '''
def _v5_first(look, tool, reader, mine, limit):
    import json
    try:
        r = json.loads(json.dumps(look(), default=str))
        r = json.loads(r) if isinstance(r, str) else r
    except Exception:
        return None
    if not r:
        return None
    t = json.dumps(r, ensure_ascii=False, separators=(",", ":"))
    s = "%s %%s would act on everything that is stored now. %%s shows: %%s. " %% (tool, reader, t if len(t) <= limit else t[:limit] + " ... (cut)")
    rows = r if isinstance(r, list) else next((v for v in r.values() if isinstance(v, list) and v and isinstance(v[0], dict)), None) if isinstance(r, dict) else None
    rows = [q for q in rows or [] if isinstance(q, dict) and any(k.endswith("_id") for k in q)]
    if not rows:
        return s + "If this is what the task asks for, call %%s again." %% tool
    other = [q for q in rows if not {str(v) for k, v in q.items() if k.endswith("_id")} & set(mine)]
    if not other:
        return s + "Everything in it was added by you in this task. Call %%s again to run it." %% tool
    name = lambda q: str(next((v for k, v in q.items() if "name" in k or "title" in k), None) or next(iter(q.values())))[:80]
    return s + "Not added by you in this task: %%s. If the task does not mean these, take them out first or use another way. If it does, call %%s again." %% ("; ".join(name(q) for q in other[:20]) + (" and %%d more" %% (len(other) - 20) if len(other) > 20 else ""), tool)
''' % CHECK

LIST = '''
def _v5_list(fn, calls, rest, fault, show_max):
    import json, re
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    good, bad, unknown, left = [], [], None, []
    for i, (shown, args) in enumerate(calls):
        try:
            r = json.loads(json.dumps(fn(**args), default=str))
        except Exception as e:
            e = " ".join(str(e).split())[:300]
            if re.search(fault, e):
                unknown, left = (shown, e), [s for s, _ in calls[i + 1:]]
                break
            bad.append((i, shown, e))
            continue
        if isinstance(r, str):
            try:
                r = json.loads(r)
            except ValueError:
                pass
        good.append((i, shown, r))
    n = len(calls) + len(rest)
    out = ["%d of %d items done." % (len(good), n)] if good else ["error: none of the %d items was done." % n]
    if good and len({J(r) for _, _, r in good}) == 1:
        out.append("Answer to each: " + J(good[0][2])[:1500])
        if bad or unknown:
            out.append("Done, do not send these again: " + J([s for _, s, _ in good])[:show_max])
    elif good:
        t, keep = "", 0
        for _, s, r in good:
            x = J({"for": s, "result": r})
            if len(t) + len(x) > show_max:
                break
            t, keep = t + ("," if t else "") + x, keep + 1
        out.append(("Done, do not send these again" if bad or unknown else "Answers") + ": [" + t + "]" + ("" if keep == len(good) else " (only the first %d are shown; all %d were done)" % (keep, len(good))))
    if bad:
        why = {}
        for _, s, e in bad:
            why.setdefault(re.sub(r"[0-9]+", "0", e), [e, []])[1].append(s)
        out.append("Refused, %d, nothing changed there: " % len(bad) + "; ".join(J(s) + ": " + ("for example " if len(s) > 1 else "") + e for e, s in why.values())[:show_max])
    if unknown:
        out.append("Server fault at " + J(unknown[0]) + ": " + unknown[1] + ". It is not known whether this change was made: look before you send it again." + (" Not run after it: " + J(left)[:show_max] if left else ""))
    if rest:
        out.append("Not run, because one call takes at most %d items: %s. Send them in one more call." % (len(calls), J(rest)[:show_max]))
    print("\\n".join(out))
    print("##V5" + json.dumps({"items": n, "done": [i for i, _, _ in good], "refused": len(bad), "not_run": len(left) + len(rest), "fault": bool(unknown)}))
'''


class Modules5(NX.SameStep, M4.Modules4):
    def reset(self): super().reset(); self.mine = set()

    def before_run(self, name, args, props):
        r = super().before_run(name, args, props); r["mine"] = [] if Names.reads(name) or Names.login(name) else [str(v) for k, v in args.items() if Names.is_id(k)]; return r

    def program(self, name, args, stop, props):
        if stop: return STOP + f"_s = _v5_first(lambda: {stop}(**{ {k: v for k, v in args.items() if k in props(stop) and k not in (Names.page, Names.size)}!r}), {name!r}, {stop!r}, {sorted(self.mine)!r}, {M4.ITEMS_MAX})\nprint({name}(**{args!r}) if _s is None else _s)\n"
        return super().program(name, args, None, props)

    def list_args(self, a, props):
        """(list of (what is shown, all arguments), error text). a = the agent's arguments of tools__call."""
        name, fixed, each = a.get("name"), a.get("arguments"), a.get("for_each")
        for k in (0, 1):      # both may come as text
            v = (fixed, each)[k]
            if isinstance(v, str):
                try: v = json.loads(v)
                except ValueError: v = False
                if k: each = v
                else: fixed = v
        fixed = {} if fixed is None else fixed
        if isinstance(each, dict): each = [each]
        if not isinstance(fixed, dict) or not isinstance(each, list) or not all(isinstance(x, dict) for x in each): return None, "error: for_each must be a list of objects, for example [{\"note_id\": 1}, {\"note_id\": 2}], and arguments one object with what is the same for all"
        if len(each) > 1:
            if Names.login(name): return None, "error: log in with one call per app, without for_each"
            if name in self.stop: return None, f"error: {name} acts on everything that is stored, not on single items; call it once, without for_each"
        each = [x["arguments"] if set(x) == {"arguments"} and isinstance(x["arguments"], dict) else x for x in each]; drop = {Names.token} - set(props)
        return [({k: v for k, v in x.items() if k != Names.token}, {k: v for k, v in {**fixed, **x}.items() if k not in drop}) for x in each], None

    def list_program(self, name, calls): self.n["L_lists"] += 1; self.n["L_items"] += len(calls); return LIST + f"_v5_list({name}, {calls[:LIST_MAX]!r}, {[s for s, _ in calls[LIST_MAX:]]!r}, {Names.fault!r}, {SHOW_MAX})\n"

    def list_result(self, text):
        """(text for the agent, counters or None)"""
        if "##V5" not in text: return text, None
        t, tail = text.rsplit("##V5", 1)
        try: i = json.loads(tail.strip())
        except ValueError: return text, None
        self.n["L_done"] += len(i["done"]); self.n["L_refused"] += i["refused"]; self.n["L_not_run"] += i["not_run"]; return t.rstrip(), i


def test():
    import contextlib, io
    NX.test(); D = lambda n, **p: {"type": "function", "function": {"name": n, "description": "Does it.", "parameters": {"type": "object", "properties": p}}}
    defs = [D("shop__show_cart", access_token={}), D("shop__place_order", access_token={}, card_id={}), D("shop__add_x", access_token={}, product_id={}), D("phone__get_current_date_and_time"), D("phone__send_x"), D("spotify__show_current_song"), D("shop__login")]; N = {d["function"]["name"]: d for d in defs}; props = lambda n: N[n]["function"]["parameters"]["properties"]
    assert clocks(N) == ["phone__get_current_date_and_time"] and with_clock(["shop__show_cart"], N, set()) == ["shop__show_cart", "phone__get_current_date_and_time"] and with_clock([], N, {"phone__get_current_date_and_time"}) == []
    t = listing(defs, {"shop__show_cart", "phone__get_current_date_and_time", "shop__login"}, ["shop__show_cart", "phone__get_current_date_and_time"], "tools__call"); assert "shop: shop__add_x, shop__place_order" in t and "(" not in t.split("Other apps")[0] and "phone (1 tools)" in t and "run it with tools__call" in t, t
    fz = {n: json.dumps(d) for n, d in N.items()}; own = {"shop__add_x"}; oth = set(N) - own; rk = ["shop__add_x", "shop__place_order", "shop__show_cart"]
    t, h, o = search("add a thing", oth, own, rk, fz, "tools__call"); assert o == ["shop__add_x"] and t.startswith("Already in your own list, call directly by name: shop__add_x.\n2 best matches among the other tools.") and "shop__place_order(access_token?, card_id?): Does it." in t and h == rk[1:], t
    for q in ("add_x", "shop add x", "shop__add_x", "shop.add_x"): assert search(q, oth, own, [], fz, "c") == ("Already in your own list, call directly by name: shop__add_x.", [], ["shop__add_x"]), q
    for q in ("place_order", "shop__place_order", "definition of shop.place_order please"): t, h, o = search(q, oth, own, [], fz, "c"); assert h == ["shop__place_order"] and json.loads(t)[0]["function"]["name"] == h[0] and o == []
    t, h, o = search("cart", oth, own, ["shop__show_cart", "phone__send_x", "shop__place_order", "shop__add_x"], fz, "c"); assert o == [] and "own list" not in t and "phone__send_x()" in t      # an own tool far down the ranking is not mentioned
    assert search("zzz", oth, own, [], fz, "c") == (None, [], [])
    S = {"shop__place_order": ["shop__show_cart"]}; cart = [{"product_id": 4, "product_name": "old lamp"}, {"product_id": 7, "product_name": "book"}]; ran = []
    env = {"shop__show_cart": lambda access_token: {"total": 3, "cart_items": cart}, "shop__place_order": lambda **k: ran.append(k) or "ordered"}
    def go(code, e=env):
        b = io.StringIO()
        with contextlib.redirect_stdout(b): exec(code, dict(e))
        return b.getvalue().strip()
    a = {"access_token": "T", "card_id": 3}; m = Modules5("ABK", stop=S); i = m.before_run("shop__add_x", {"access_token": "T", "product_id": 7}, props); assert i["mine"] == ["7"] and i["stop"] is None; m.mine.update(i["mine"])
    i = m.before_run("shop__place_order", a, props); t = go(m.program("shop__place_order", a, i["stop"], props)); assert t.startswith(CHECK + " shop__place_order would act") and "Not added by you in this task: old lamp. If" in t and not ran, t
    m.mine.add("4"); t = go(m.program("shop__place_order", a, "shop__show_cart", props)); assert t.endswith("Everything in it was added by you in this task. Call shop__place_order again to run it.") and not ran
    t = go(m.program("shop__place_order", a, "shop__show_cart", props), {**env, "shop__show_cart": lambda access_token: {"balance": 5}}); assert t.endswith("If this is what the task asks for, call shop__place_order again.") and not ran
    assert go(m.program("shop__place_order", a, "shop__show_cart", props), {**env, "shop__show_cart": lambda access_token: []}) == "ordered" and go(m.program("shop__place_order", a, None, props)) == "ordered" and len(ran) == 2
    done = []
    def add(product_id, access_token):
        if product_id in (0, -1, -2): raise Exception("Response status code is 409:\n{\"message\":\"already there\"}")
        done.append(product_id); return {"message": "added"}
    e = {"shop__add_x": add}; P = props("shop__add_x")
    def run(ids, **k):
        c, err = m.list_args({"name": "shop__add_x", "arguments": {"access_token": "T"}, "for_each": [{"product_id": x} for x in ids], **k}, P); assert not err, err
        return m.list_result(go(m.list_program("shop__add_x", c), e))
    t, i = run([1, 2, 3]); assert t == '3 of 3 items done.\nAnswer to each: {"message":"added"}' and done == [1, 2, 3] and i["done"] == [0, 1, 2], t
    t, i = run([0, 5, 6]); assert "2 of 3 items done." in t and 'Refused, 1, nothing changed there: [{"product_id":0}]: Response status code is 409: {"message":"already there"}' in t and done[-2:] == [5, 6] and i["refused"] == 1, t      # one refused item does not hold up the others
    assert "Done, do not send these again: [{\"product_id\":5},{\"product_id\":6}]" in t
    k = len(done); t, i = run([0, -1, -2, 8, 9]); assert t.startswith("2 of 5 items done.") and done[-2:] == [8, 9] and i["refused"] == 3 and t.count("already there") == 1 and i["not_run"] == 0, t      # refusals at the start hold nothing up, and are told once
    k = len(done); t, i = run([0, -1]); assert t.startswith("error: none of the 2 items was done.") and "Refused, 2, nothing changed there" in t and len(done) == k and "do not send" not in t, t
    def flaky(product_id, access_token):
        if product_id == 2: raise Exception("Response status code is 503")
        done.append(product_id); return {"message": "added"}
    c, _ = m.list_args({"name": "shop__add_x", "arguments": {"access_token": "T"}, "for_each": [{"product_id": x} for x in (1, 2, 3)]}, P); t, i = m.list_result(go(m.list_program("shop__add_x", c), {"shop__add_x": flaky})); assert "1 of 3 items done." in t and "not known whether this change was made" in t and 'Not run after it: [{"product_id":3}]' in t and done[-1] == 1 and i["fault"] and i["not_run"] == 1, t
    e3 = {"shop__add_x": lambda product_id, access_token: (_ for _ in ()).throw(Exception(f"The product with id {product_id} does not exist"))}; t = go(m.list_program("shop__add_x", c), e3); assert t.count("does not exist") == 1 and '[{"product_id":1},{"product_id":2},{"product_id":3}]: for example The product with id 1' in t, t
    t, i = run(range(100, 160)); assert "50 of 60 items done." in t and "at most 50 items" in t and '{"product_id":150}' in t and '{"product_id":149}' not in t and i["not_run"] == 10 and done[-1] == 149
    e2 = {"shop__add_x": lambda product_id, access_token: {"new_id": product_id * 2}}; c, _ = m.list_args({"name": "shop__add_x", "arguments": {"access_token": "T"}, "for_each": [{"product_id": 1}, {"product_id": 2}]}, P); t = go(m.list_program("shop__add_x", c), e2); assert '{"for":{"product_id":2},"result":{"new_id":4}}' in t
    L = lambda **k: m.list_args({"name": "shop__add_x", "arguments": {}, "for_each": [{"product_id": 1}, {"product_id": 2}], **k}, P)
    assert L(for_each=[1, 2])[1] and L(for_each="nonsense")[1] and L(for_each='[{"product_id": 1}, {"product_id": 2}]')[0][1][1] == {"product_id": 2} and L(for_each=[{"arguments": {"product_id": 5}}] * 2)[0][0][1] == {"product_id": 5}
    assert L(name="shop__show_cart")[1] is None and "log in" in L(name="shop__login")[1] and "call it once" in L(name="shop__place_order")[1]
    assert m.list_args({"name": "phone__send_x", "arguments": {"access_token": "T"}, "for_each": [{"a": 1}, {"a": 2}]}, props("phone__send_x"))[0][0][1] == {"a": 1}      # a tool without login does not get the login argument
    m.reset(); assert m.mine == set() and m.changing is False
    print("version 5 module tests ok")


if __name__ == "__main__": test()
