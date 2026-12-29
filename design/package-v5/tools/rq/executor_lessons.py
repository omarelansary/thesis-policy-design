#!/usr/bin/env python3
"""Two other forms of AppWorld's three worked examples for the real Executor (WS28, addendum of 29 December).
  none    the examples are left out: Executor with its own texts only
  search  every example begins with a program that looks its tools up by Executor's own search and description; the answers are Executor's real ones, taken once by "make" and stored
executor_lessons.py make   writes inputs/rq/ws28/lookups.json (needs a free copy of Executor; no model, no task)"""
import json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; F = H.parents[1] / "inputs/rq/ws28/lookups.json"; sys.path.insert(0, str(H)); import executor_link as EL
Q = (("supervisor profile", "supervisor account passwords", "spotify login", "show spotify song queue", "supervisor complete task"), ("supervisor profile", "supervisor account passwords", "venmo login", "spotify login", "venmo delete account", "spotify delete account", "supervisor complete task"), ("spotify search artists", "spotify search songs", "supervisor complete task"))
code = lambda q: "const found = {};\nfor (const query of %s) {\n  const { items } = await tools.search({ query, limit: 3 });\n  found[query] = [];\n  for (const item of items) found[query].push(item.path + \" \" + (await tools.describe.tool({ path: item.path })).inputTypeScript);\n}\nreturn found;" % json.dumps(q)
is_start = lambda m: m["role"] == "user" and "Tutorial Task Instruction" in str(m.get("content"))


def none(messages):
    a = next(i for i, m in enumerate(messages) if is_start(m)); b = next(i for i, m in enumerate(messages) if i > a and m["role"] == "user" and "Real Task Instruction" in str(m.get("content")))
    cut = lambda s: s.replace("Next, I will show you some worked-out examples as a tutorial before we proceed with the real task instruction.", "").rstrip() + "\n"
    out = [dict(m) for m in messages[:a]]; old = out[-2]["content"]; out[-2]["content"] = cut(old); assert out[-2]["content"] != old.rstrip() + "\n"
    last = dict(messages[b]); last["content"] = last["content"].split("\n\nDisclaimer:")[0] + "\n"; return out + [last]


def search(messages):
    L = json.load(open(F)); out, k = [], 0
    for m in EL.tutorial(messages):
        out.append(m)
        if is_start(m):
            i = f"call_look_{k + 1}"; out.append({"role": "assistant", "content": "", "tool_calls": [{"id": i, "type": "function", "function": {"name": EL.PRE + "execute", "arguments": json.dumps({"code": L[k]["code"]})}}]}); out.append({"role": "tool", "tool_call_id": i, "name": EL.PRE + "execute", "content": L[k]["answer"] + "\n"}); k += 1
    assert k == 3; return out


if __name__ == "__main__":
    if sys.argv[1:] != ["make"]: sys.exit(__doc__)
    EL.take(); C = EL.Client(EL.S["copy"]); O = []
    for q in Q:
        a = C.call("execute", {"code": code(q)}); d = json.loads(a); O.append({"code": code(q), "answer": a}); print(len(a), {k: [x.split(" ")[0].split(".")[-1] for x in v] for k, v in d.items()})
    F.write_text(json.dumps(O, indent=1, ensure_ascii=False))
