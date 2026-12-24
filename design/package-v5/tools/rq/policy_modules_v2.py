#!/usr/bin/env python3
"""Policy version 2, candidate modules (WS9; INT-T-184). Pure Python, no request, no grader. Each module has its own switch and its own counters.
  A  names    login tokens are shown to the agent as a short name (venmo_token); the harness puts the real token back when a call runs.
  B  gather   one more tool, declared from the start: the agent names a reading tool, the items or pages, and the fields it wants; the harness runs the calls, stops at the first empty page, returns only those fields.
  C  stop     when K steps in a row bring nothing new (every result an error, empty, or seen before; or an answer cut at the length limit), one message is appended and the output limit is lowered until something new arrives.
v0 and v1 are frozen and live in v5_policy.py; this file is used only through tools/v5_policy_v2.py.   python3 -I tools/rq/policy_modules_v2.py   runs the offline tests."""
import collections, hashlib, json, re

GATHER = "tools__gather"
READS = re.compile(r"__(show|search)_")      # AppWorld's reading verbs; an MCP deployment would use the server's own read-only mark
P = {"max_calls": 200, "max_chars": 20000, "show_all": 6000, "stop_after": 3, "cap": 4096, "max_messages": 2}
STOP_MSG = ("Your last {k} steps brought nothing new: every result was empty, an error, or something you already had. Do not repeat them. "
            "Decide what is still missing, then use a different tool (tools__search finds more), different arguments, or finish the task with what you have.")


def gather_def(call):
    s = lambda t, d, **k: {"type": t, "description": d, **k}
    return {"type": "function", "function": {"name": GATHER, "description": (
        "Read many things in one step. Runs one reading tool (show_ or search_) several times and returns only the fields you ask for. Use it to read all pages of a list, "
        f"or to read the same thing for many items, instead of many separate calls. For tools that change something, use {call}."),
        "parameters": {"type": "object", "properties": {
            "name": s("string", "exact name of the reading tool"),
            "arguments": s("object", "arguments that are the same in every call, for example access_token"),
            "for_each": s("array", "one object of extra arguments per call, for example [{\"note_id\": 1}, {\"note_id\": 2}]; leave out for a single call", items={"type": "object"}),
            "all_pages": s("boolean", "true: read page after page until a page is empty"),
            "fields": s("array", "names of the fields to return from each record, for example [\"title\", \"sender.name\"]; an empty list returns every field", items={"type": "string"})},
            "required": ["name", "arguments", "fields"]}}}


# The program that runs inside the task's own sandbox. Its last line carries the counters; the harness removes that line before the agent sees the result.
PROGRAM = '''
def _v2_gather(fn, calls, pages, fields, max_calls, max_chars, show_all):
    import json
    J = lambda o: json.dumps(o, ensure_ascii=False, separators=(",", ":"))
    n, raw, stopped, full, known, missing, errors = 0, 0, "", [], set(), set(fields), []
    def pick(o, path):
        for i, k in enumerate(path):
            if isinstance(o, list):
                return [pick(v, path[i:]) for v in o]
            if not isinstance(o, dict) or k not in o:
                raise KeyError(k)
            o = o[k]
        return o
    def cut(r):
        if not isinstance(r, dict) or not fields or set(r) == {"error"}:
            return r
        d = {}
        for f in fields:
            try:
                d[f] = pick(r, f.split("."))
                missing.discard(f)
            except KeyError:
                pass
        return d
    for extra, args in calls:
        got, page = [], args.get("page_index", 0)
        while True:
            if n >= max_calls:
                stopped = "stopped after %d calls" % n
                break
            n += 1
            try:
                r = fn(**(dict(args, page_index=page) if pages else args))
            except Exception as e:
                errors.append(str(e)[:400])
                got.append({"error": errors[-1]})
                break
            r = json.loads(json.dumps(r, default=str))
            if isinstance(r, str):
                try:
                    r = json.loads(r)
                except ValueError:
                    pass
            raw += len(json.dumps(r, indent=1, ensure_ascii=False))
            for v in r if isinstance(r, list) else [r]:
                known.update(v if isinstance(v, dict) else ())
                got.append(v)
            if not pages or not r or not isinstance(r, list):
                break
            page += 1
        full.append((extra, got))
        if len(errors) == n == 3 and len(set(errors)) == 1:
            stopped = "stopped: the first 3 calls failed with the same error"
        if stopped:
            break
    def shape(f):
        out = []
        for extra, got in full:
            g = [f(v) for v in got]
            g = g[0] if len(g) == 1 and not pages else g
            out.append({"for": extra, "result": g} if extra else g)
        return out[0] if len(calls) == 1 and not calls[0][0] else out
    res, notes, example = shape(cut), [stopped] if stopped else [], ""
    if fields and known and missing:
        every = J(shape(lambda v: v))
        if len(every) <= show_all:
            res = shape(lambda v: v)
            notes.append("no such field: %s; so every field is shown" % ", ".join(sorted(missing)))
        else:
            notes.append("no such field: %s; the records have: %s" % (", ".join(sorted(missing)), ", ".join(sorted(known))))
            example = next((J(v)[:1500] for _, g in full for v in g if isinstance(v, dict) and set(v) != {"error"}), "")
    elif fields and known - {f.split(".")[0] for f in fields}:
        notes.append("fields left out: " + ", ".join(sorted(known - {f.split(".")[0] for f in fields})))
    text, short = J(res), False
    if len(text) > max_chars:
        short = True
        if isinstance(res, list):
            size, keep = 2, 0
            for v in res:
                size += len(J(v)) + 1
                if size > max_chars:
                    break
                keep += 1
            text = J(res[:keep])
            rest = [v["for"] for v in res[keep:] if isinstance(v, dict) and "for" in v]
            notes.append("only the first %d of %d are shown, complete; %s" % (keep, len(res), "not shown: " + J(rest)[:600] if rest else "ask for fewer fields or a narrower range"))
        else:
            text = text[:max_chars]
            notes.append("cut at %d characters" % max_chars)
    print(text + ("\\n[" + "; ".join(notes) + "]" if notes else "") + ("\\none full record: " + example if example else ""))
    print("##V2" + json.dumps({"calls": n, "raw_chars": raw, "missing": len(missing) if known else 0, "errors": len(errors), "stopped": bool(stopped or short)}))
'''


class Modules:
    """State of one task. on = letters of the modules that are switched on."""

    def __init__(self, on, params=None):
        self.on, self.p = set(on), dict(P, **(params or {})); self.reset()

    def reset(self):
        self.tok, self.seen, self.dry, self.messages, self.n = {}, set(), 0, 0, collections.Counter(); self.logged = set()

    # ---- A
    def real(self, o):
        """Names back to tokens, in the arguments of a call."""
        if "A" not in self.on: return o
        if isinstance(o, dict): return {k: self.real(v) for k, v in o.items()}
        if isinstance(o, list): return [self.real(v) for v in o]
        if isinstance(o, str) and o in self.tok: self.n["A_names_used"] += 1; return self.tok[o]
        return o

    def _hide(self, name, text):
        if name.endswith("__login"):
            m = re.search(r'"access_token":\s*"([^"]{20,})"', text)
            if m: self.tok[name.split("__")[0] + "_token"] = m[1]
        for k, v in self.tok.items():
            if v in text: self.n["A_tokens_hidden"] += text.count(v); text = text.replace(v, k)
        return text

    # ---- B
    def gather(self, a, definition):
        """(program, None) or (None, error text). a = the agent's arguments; definition = the named tool's own definition."""
        name, args, each, fields, pages = a.get("name"), a.get("arguments") or {}, a.get("for_each") or [], a.get("fields") or [], bool(a.get("all_pages"))
        bad = None
        if not READS.search(str(name)): bad = f"{GATHER} only runs tools that read (show_, search_); call {name} normally"
        elif not isinstance(args, dict) or not isinstance(each, list) or not all(isinstance(x, dict) for x in each): bad = "arguments must be an object and for_each a list of objects"
        elif not isinstance(fields, list) or not all(isinstance(x, str) for x in fields): bad = "fields must be a list of names"
        if bad: self.n["B_refused"] += 1; return None, "error: " + bad
        props = definition["function"]["parameters"].get("properties", {}); pages = pages and "page_index" in props
        if pages and "page_limit" in props and "page_limit" not in args: args = dict(args, page_limit=props["page_limit"].get("maximum", 20))
        drop = {"access_token"} - set(props); self.n["B_login_argument_dropped"] += any(k in {**args, **x} for k in drop for x in each or [{}])
        calls = [(x, {**args, **x}) for x in each] or [({}, args)]; calls = [({k: v for k, v in x.items() if k != "access_token"}, self.real({k: v for k, v in c.items() if k not in drop})) for x, c in calls]
        self.n["B_used"] += 1
        return PROGRAM + f"_v2_gather({name}, {calls!r}, {pages!r}, {fields!r}, {self.p['max_calls']}, {self.p['max_chars']}, {self.p['show_all']})\n", None

    # ---- every result, before the agent sees it
    def result(self, name, text):
        info = None
        if name == GATHER and "##V2" in text:
            text, tail = text.rsplit("##V2", 1); text = text.rstrip()
            try: info = json.loads(tail.strip()); self.n["B_calls_run"] += info["calls"]; self.n["B_raw_chars"] += info["raw_chars"]; self.n["B_returned_chars"] += len(text)
            except ValueError: pass
        return (self._hide(name, text) if "A" in self.on else text), info

    # ---- C
    def step(self, results, cut=False):
        """results = [(called name, inner name, arguments text, result text, error)] of the last step; cut = the answer hit the length limit."""
        new = False
        for name, inner, args, text, error in results:
            flat = re.sub(r"\s", "", text.split("\n[")[0]); h = hashlib.sha256((inner + text).encode()).hexdigest()
            reading = bool(READS.search(inner)) or name.endswith("__search")
            if inner.endswith("__login"):      # only the first login to an app is progress (fault found in WS10: GLM logged in again up to the step limit)
                if not error and inner not in self.logged: new = True; self.logged.add(inner)
                continue
            if not error and ((not reading) or (flat not in ("[]", "{}", "", "null") and h not in self.seen)): new = True
            self.seen.add(h)
        self.dry = 0 if new and not cut else self.dry + 1
        return self.dry

    def before_request(self):
        """(message or None, output limit or None)."""
        if "C" not in self.on or self.dry < self.p["stop_after"]: return None, None
        self.n["C_capped"] += 1
        if self.dry % self.p["stop_after"] == 0 and self.messages < self.p["max_messages"]:
            self.messages += 1; self.n["C_messages"] += 1; return STOP_MSG.format(k=self.dry), self.p["cap"]
        return None, self.p["cap"]


def test():
    import contextlib, io
    tok = "eyJ" + "x" * 150; m = Modules("ABC")
    t, _ = m.result("venmo__login", json.dumps({"access_token": tok, "token_type": "Bearer"})); assert tok not in t and "venmo_token" in t
    assert m.real({"access_token": "venmo_token", "q": ["venmo_token", 3]}) == {"access_token": tok, "q": [tok, 3]}
    assert "venmo_token" in m.result("venmo__show_x", f"Traceback {tok}")[0] and Modules("B").real({"a": "venmo_token"}) == {"a": "venmo_token"}
    seen = []
    def venmo__show_feed(access_token, page_index=0, page_limit=5):
        seen.append((access_token, page_index, page_limit)); return [{"id": 10 * page_index + i, "note": "n" * 50, "sender": {"name": f"p{i}", "email": "e"}} for i in range(page_limit)] if page_index < 3 else []
    def notes__show_note(note_id):
        if note_id == 9: raise Exception("Response status code is 409")
        return {"note_id": note_id, "title": f"t{note_id}", "content": "c" * 500}
    env = {"venmo__show_feed": venmo__show_feed, "notes__show_note": notes__show_note}
    def run(a, props):
        code, err = m.gather(a, {"function": {"parameters": {"properties": props}}})
        if err: return err, None
        b = io.StringIO()
        with contextlib.redirect_stdout(b): exec(code, dict(env))
        return m.result(GATHER, b.getvalue())
    t, i = run({"name": "venmo__show_feed", "arguments": {"access_token": "venmo_token"}, "all_pages": True, "fields": ["id", "sender.name"]}, {"page_index": {}, "access_token": {}, "page_limit": {"maximum": 20}})
    body, note = t.split("\n["); r = json.loads(body); assert len(r) == 60 and r[0] == {"id": 0, "sender.name": "p0"} and i["calls"] == 4 and seen[0] == (tok, 0, 20) and "note" in note, t[:200]
    t, i = run({"name": "notes__show_note", "arguments": {}, "for_each": [{"note_id": 1}, {"note_id": 9}, {"note_id": 2}], "fields": ["title"]}, {"note_id": {}})
    r = json.loads(t.split("\n[")[0]); assert r[0] == {"for": {"note_id": 1}, "result": {"title": "t1"}} and "409" in r[1]["result"]["error"] and r[2]["result"]["title"] == "t2", t
    t, i = run({"name": "notes__show_note", "arguments": {"note_id": 1}, "fields": ["titel"]}, {"note_id": {}}); assert "no such field: titel; so every field is shown" in t and json.loads(t.split("\n[")[0])["title"] == "t1" and i["missing"] == 1
    t, i = run({"name": "notes__show_note", "arguments": {"note_id": 1}, "fields": []}, {"note_id": {}}); assert json.loads(t)["content"] == "c" * 500
    assert run({"name": "venmo__delete_x", "arguments": {}, "fields": []}, {})[0].startswith("error") and run({"name": "venmo__show_feed", "arguments": [1], "fields": []}, {})[0].startswith("error")
    big = Modules("B", {"max_calls": 2, "max_chars": 100}); code, _ = big.gather({"name": "venmo__show_feed", "arguments": {"access_token": "x"}, "all_pages": True, "fields": []}, {"function": {"parameters": {"properties": {"page_index": {}, "access_token": {}}}}})
    b = io.StringIO()
    with contextlib.redirect_stdout(b): exec(code, dict(env))
    assert "stopped after 2 calls" in b.getvalue() and "only the first 0 of 10" in b.getvalue()
    t, i = run({"name": "notes__show_note", "arguments": {}, "for_each": [{"note_id": k} for k in range(100, 160)], "fields": []}, {"note_id": {}}); r = json.loads(t.split("\n[")[0]); assert 30 < len(r) < 60 and "result" in r[-1] and f'not shown: [{{"note_id":{100 + len(r)}}}' in t and i["stopped"]      # cut between records, the rest is named
    t, i = run({"name": "venmo__show_feed", "arguments": {"access_token": "venmo_token"}, "all_pages": True, "fields": ["id", "status"]}, {"page_index": {}, "access_token": {}, "page_limit": {"maximum": 60}}); assert "the records have: id, note, sender" in t and "one full record: {" in t
    def x__show_y(k): raise Exception("Response status code is 422: Invalid parameter: bad_name " + "z" * 900)
    env["x__show_y"] = x__show_y; t, i = run({"name": "x__show_y", "arguments": {"access_token": "venmo_token"}, "for_each": [{"k": 1, "access_token": "venmo_token"}] + [{"k": k} for k in range(2, 30)], "fields": ["a"]}, {"k": {}}); assert "Invalid parameter: bad_name" in t and i["calls"] == 3 and "same error" in t and "venmo_token" not in t, t[:300]
    c = Modules("C"); R = lambda txt, n="a__show_x", e=False: [(n, n, "", txt, e)]
    assert c.step(R("[1]")) == 0 and c.step(R("[1]")) == 1 and c.step(R("[]")) == 2 and c.before_request() == (None, None)
    assert c.step(R("Traceback", e=True)) == 3; msg, cap = c.before_request(); assert "last 3 steps" in msg and cap == 4096
    assert c.step(R("[2]")) == 0 and c.before_request() == (None, None)                                   # something new: the limit is lifted
    assert c.step(R("done", "a__like_song")) == 0 and c.step(R("done", "a__like_song")) == 0              # changing something always counts as progress
    c = Modules("C"); assert [c.step(R(x, "a__login")) for x in ("t1", "t2", "t3", "t4")] == [0, 1, 2, 3] and c.before_request()[0] and c.step(R("t", "b__login")) == 0      # logging in again is no progress
    c = Modules("C"); assert c.step(R("no", "a__login", e=True)) == 1 and c.step(R("t", "a__login")) == 0
    assert c.step([], cut=True) == 1 and Modules("AB").before_request() == (None, None)
    print("module tests ok")


if __name__ == "__main__": test()
