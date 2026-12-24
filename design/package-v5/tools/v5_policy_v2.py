#!/usr/bin/env python
"""Policy version 2, test harness (WS9; INT-T-184). The frozen harness tools/v5_policy.py is not edited: this loader checks its hash, adds the module hooks to its source in memory, and runs it.
Arms: m2_rabc = v1 plus all three; the other m2_<letters> = v0 (pol_nocon) plus the modules named by the letters (a = login names, b = gather, c = no-progress stop; see tools/rq/policy_modules_v2.py). pol_nocon runs through the same loader with no module on.
Same command line, phase gate, ledger, limiter and logs as the frozen harness. Module events go to trace/policy.jsonl (kind "module"), counters to stats.json (field "modules")."""
import hashlib, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
BASE, BASE_SHA = HERE / "v5_policy.py", "42a07a9a8d43bdce"
sys.path.insert(0, str(HERE / "rq")); sys.path.insert(0, str(HERE / "fixed_surface"))
import policy_modules_v2 as M2, run_hooks, fixed_surface as _FS  # noqa: E402

raw = BASE.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != BASE_SHA: sys.exit("the frozen harness has changed; nothing was run")
src = raw.decode()
ARMS2 = ("m2_a", "m2_b", "m2_c", "m2_ab", "m2_abc", "m2_rabc")
ARM = sys.argv[sys.argv.index("--arm") + 1] if "--arm" in sys.argv else ""
if ARM not in ARMS2 + ("pol_nocon",): sys.exit("this loader runs the m2_* arms and pol_nocon only; nothing was run")
if "test_challenge" in sys.argv: sys.exit("version 2 is not authorised on held-out tasks; nothing was run")
V1 = ARM == "m2_rabc"      # v1 (Recall and Check, as in pol_full) plus the modules; needs --mem-file
MOD = M2.Modules(ARM[3:].upper().replace("R", "") if ARM.startswith("m2_") else "")
run_hooks.POL_ARMS = run_hooks.POL_ARMS + ARMS2
if V1: run_hooks.MEM_ARMS += (ARM,); run_hooks.CHECK_ARMS += (ARM,)
_eff = run_hooks.effective_components
run_hooks.effective_components = lambda arm, cfg: _eff("pol_nocon" if arm in ARMS2 else arm, cfg)      # the same components as v0


class Surface2(_FS.FixedSurface):
    """The constant tool list plus the gather tool at its end; names are turned back into tokens in the plan of every call."""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        if "B" in MOD.on:
            self.tools_json = json.dumps(json.loads(self.tools_json) + [M2.gather_def(self.call_name)], sort_keys=True, separators=(",", ":"))
            self.tools_hash = hashlib.sha256(self.tools_json.encode()).hexdigest()

    def plan(self, name, arguments):
        p = super().plan(name, arguments)
        if p["kind"] == "run": p["args"] = MOD.real(p["args"])
        return p


def on_outputs(outputs, names, event):
    """Before the agent (and the frozen bookkeeping) reads the results of a step."""
    R = []
    for o in outputs or []:
        n = o.metadata.get("function_name"); inner, args = names.get(o.metadata.get("id"), (n, "")); text, info = MOD.result(M2.GATHER if n == M2.GATHER else inner, getattr(o, "content", "") or "")
        o.content = text; err = "Traceback" in text[:200] or text.startswith(("Execution failed", "error:")); R.append((n, inner, args, text, err))
        if info: event({"kind": "module", "module": "B", "tool": inner, **info, "returned_chars": len(text)})
    return R


def patch(old, new):
    global src
    if src.count(old) != 1: sys.exit(f"the loader does not fit the frozen harness ({src.count(old)} places for {old[:60]!r}); nothing was run")
    src = src.replace(old, new)


patch('"pol_full", "pol_mwchk"], help="pol', '"pol_full", "pol_mwchk", "m2_a", "m2_b", "m2_c", "m2_ab", "m2_abc", "m2_rabc"], help="pol')
patch('want = 0 if CUR["declared"] is None else 17 + len(CUR["seeds"]) + (len(CUR["appended"]) if ARRAY else 0)', 'want = 0 if CUR["declared"] is None else 17 + ("B" in V2.on) + len(CUR["seeds"]) + (len(CUR["appended"]) if ARRAY else 0)')
patch('        if CHECK:\n            self._install_check()\n', '''        V2.reset(); CUR["v2_names"] = {}; CUR["v2_cut"] = False
        if "C" in V2.on: V2_HOOK(self.language_model)
        if CHECK:
            self._install_check()
''')
patch('        step = self.step_number\n        for o in last_execution_outputs or []:\n            c = getattr(o, "content", "") or ""\n            err_', '''        step = self.step_number
        if V2.on:
            r2_ = V2_OUT(last_execution_outputs, CUR["v2_names"], policy_event)
            if CUR["agent_reqs"]: V2.step(r2_, cut=CUR["v2_cut"])
        for o in last_execution_outputs or []:
            c = getattr(o, "content", "") or ""
            err_''')
patch('            p = self.surface.plan(name, parsed)\n', '''            if "B" in V2.on and name == V2_GATHER:
                g_ = parsed if isinstance(parsed, dict) else {}
                p = self.surface.plan(CALL, {"name": g_.get("name", ""), "arguments": {}})
                prog_, err_ = V2.gather(g_, self._cleaned_by_name[g_["name"]]) if p["kind"] == "run" else (None, p["text"])
                CUR["v2_names"][ei.metadata["id"]] = (str(g_.get("name")), "")
                ctl_add(ei, V2_GATHER, g_)
                ei.content = prog_ if prog_ else f"print({err_!r})"
                policy_event({"kind": "module", "module": "B", "step": step, "ask": {k: (v if k != "arguments" else sorted(v) if isinstance(v, dict) else v) for k, v in g_.items()}, "error": err_})
                event({**ev, "route": "gather", "inner": g_.get("name"), "error_text": bool(err_)})
                continue
            p = self.surface.plan(name, parsed)
            CUR["v2_names"][ei.metadata["id"]] = (p.get("inner") or name, "")
''')
patch('        msg = ch.get("message") or {}\n', '        msg = ch.get("message") or {}\n        CUR["v2_cut"] = ch.get("finish_reason") == "length"\n')
patch('        stats["tasks"][tid] = rec\n        (RUN', '        rec["modules"] = {"on": "".join(sorted(V2.on)), **V2.n}\n        stats["tasks"][tid] = rec\n        (RUN')
patch('harness_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(),', 'harness_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(), v2_loader_sha256=V2_SHA[0], v2_modules_sha256=V2_SHA[1], v2_params=V2.p, v2_on="".join(sorted(V2.on)),')
if "--mock" in sys.argv and MOD.on:      # offline tests: the scripted model logs in for real in the task's sandbox and tries what the modules add
    patch('(some_noncore, {}), (CALL, {"name": "no_such__tool", "arguments": {}}), (CALL, {"name": some_noncore, "arguments": "not json"}),', '*V2_MOCK(ckw),')


def mock_steps(ckw):
    """--mock only. Reads the earlier results the way the agent sees them (so a hidden token must work by its name)."""
    def last(name):
        for m in reversed(ckw.get("messages") or []):
            if m.get("role") == "tool" and m.get("name") == name:
                try: return json.loads(m["content"])
                except ValueError: pass
        return None
    pw, tok, me = last("supervisor__show_account_passwords"), last("venmo__login"), last("supervisor__show_profile")
    pw = {a["account_name"]: a["password"] for a in pw or []}.get("venmo", ""); tok = (tok or {}).get("access_token", ""); call = "tools__call"; feed = {"name": "venmo__show_transactions", "arguments": {"access_token": tok}}
    S = [("supervisor__show_account_passwords", {}), ("supervisor__show_profile", {}), ("venmo__login", {"username": (me or {}).get("email", ""), "password": pw}), (call, feed)]
    if "B" in MOD.on: S += [(M2.GATHER, {**feed, "all_pages": True, "fields": ["amount", "sender.name"]}), (M2.GATHER, {"name": "venmo__like_transaction", "arguments": {}, "fields": []}), (M2.GATHER, {"name": "no_such__tool", "arguments": {}, "fields": []})]
    if "C" in MOD.on: S += [(call, feed)] * 4
    return S


def hook(lm):
    if getattr(lm, "_v2_hook", False): return
    gen = lm.generate

    def generate(messages, tools=None, cache_control_at=None, **kw):
        if tools:
            msg, cap = MOD.before_request()
            if msg: messages.append({"role": "user", "content": msg}); G["policy_event"]({"kind": "module", "module": "C", "dry_steps": MOD.dry, "step": G["CUR"]["agent_reqs"]})
            if cap: kw["max_tokens"] = min(cap, G["args"].max_tokens)
        return gen(messages, tools=tools, cache_control_at=cache_control_at, **kw)
    lm.generate = generate; lm._v2_hook = True


if __name__ == "__main__":
    _FS.FixedSurface = Surface2
    G = {"__name__": "__main__", "__file__": str(BASE), "V2": MOD, "V2_HOOK": hook, "V2_OUT": on_outputs, "V2_GATHER": M2.GATHER, "V2_MOCK": mock_steps,
         "V2_SHA": [hashlib.sha256(pathlib.Path(f).read_bytes()).hexdigest() for f in (__file__, M2.__file__)]}
    exec(compile(src, "<v5_policy with the version 2 hooks>", "exec"), G)      # not the name of a real file: the grader reads source lines of real files and would look in the wrong place
