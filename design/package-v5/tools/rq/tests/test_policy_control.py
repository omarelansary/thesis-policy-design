#!/usr/bin/env python3
"""Offline test of tools/rq/policy_control.py (no network, no model, no AppWorld).  python3 -I test_policy_control.py -> ALL OK"""
import glob, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import policy_control as pc

KEYS = {"action", "message", "max_tokens", "reason"}


def check(cond, msg):
    if not cond: raise AssertionError(msg)


def call(name="x__y", sha="a", error=False, search=False): return {"name": name, "args_sha": sha, "error": error, "output_chars": 10, "search": search}


class Run:
    """drives a Controller like the harness: one state per request; `req` = the calls the previous request made (list; [] = text-only turn)"""
    def __init__(self, params, prompt=5000, cached=0, out=100):
        self.c = pc.Controller(params); self.calls = []; self.step = 0; self.pt = self.ct = self.ot = 0; self.prompt, self.cached, self.out = prompt, cached, out
    def state(self): return {"step": self.step, "prompt_tokens": self.pt, "cached_tokens": self.ct, "output_tokens": self.ot, "last_output_tokens": self.out if self.step else 0,
                             "calls": list(self.calls), "declared_n": 17, "elapsed_s": float(self.step)}
    def next(self, req=None):
        """ask before request step+1, then (if it goes ahead) record its usage and calls"""
        d = self.c.before_request(self.state()); check(set(d) == KEYS, d)
        if d["action"] == "stop": return d
        self.step += 1; self.pt += self.prompt; self.ct += self.cached; self.ot += self.out; self.calls += (req if req is not None else [call(sha=str(self.step))])
        return d
    def run(self, n, req_fn=None):
        for i in range(n):
            d = self.next(req_fn(i) if req_fn else None)
            if d["action"] == "stop": return self.step, d
        return None, None


# 1. off reproduces A1: always continue, no max_tokens, no message, whatever the state
c = pc.Controller({}); c2 = pc.Controller({"variant": "off"})
for ctl in (c, c2):
    r = Run({}, prompt=10 ** 6, out=10 ** 5); r.c = ctl
    for i in range(60):
        d = r.next([call(error=True)] if i % 2 else [])
        check(d == {"action": "continue", "message": None, "max_tokens": None, "reason": d["reason"]} and d["action"] == "continue", "off must always continue")
check(pc.VARIANTS["off"] == {} and pc.variant_params("off") == {}, "off has no parameters")

# 2. cap: stop before request max_steps+1, final, resets on step 0
r = Run({"max_steps": 5}); s, d = r.run(20)
check(s == 5 and d["action"] == "stop" and "max_steps" in d["reason"], (s, d))
check(r.c.before_request(r.state())["action"] == "stop", "stop is final")
check(r.c.before_request({**r.state(), "step": 0, "calls": []})["action"] == "continue", "new task (step 0) resets")
check(Run({"max_steps": 5}).c.before_request({"step": 0, "prompt_tokens": 0, "cached_tokens": 0, "output_tokens": 0, "last_output_tokens": 0, "calls": [], "declared_n": 0, "elapsed_s": 0.0})["action"] == "continue", "first request never stopped")

# 3. budget: reference bill = (prompt - cached) + 0.08 * cached + 4 * output
r = Run({"budget_tokens": 20000}, prompt=1000, cached=500, out=100)      # per request 500 + 40 + 400 = 940 -> 21 requests = 19740, 22 = 20680
s, d = r.run(40); check(s == 22 and "budget" in d["reason"], (s, d))
r = Run({"budget_tokens": 20000, "r_ref": 1.0, "out_weight": 1.0}, prompt=1000, cached=500, out=100)      # 1000 + 100 per request -> 19 = 20900? 18 = 19800
s, d = r.run(40); check(s == 19, s)

# 4. err_requests: counts requests in which every call failed (a parallel batch of failures is one request; interleaved successes do not reset it)
r = Run({"err_requests": 4}); s, d = r.run(30, lambda i: [call("amazon__place_order", str(i), True)] if i % 3 != 2 else [call("supervisor__show_profile", "p", False)])
check(s is not None and "err_requests" in d["reason"], (s, d))
# exact: failing requests at i = 0,1,3,4 (i % 3 != 2) -> the 4th failing request is request 5 -> stop before request 6
check(s == 5, s)
r = Run({"err_requests": 3}); s, d = r.run(30, lambda i: [call(sha=str(i * 10 + j), error=True) for j in range(40)] if i < 2 else [call(sha="ok")])
check(s is None, "a 40-call failing batch counts once per request, twice here (< 3)")
r = Run({"err_requests": 3}); s, d = r.run(30, lambda i: [call("a", "1", True), call("b", "2", False)])
check(s is None, "a request with one success is not an all-error request")
# persistent error loop on one broken API (the sqlmodel place_order case): stops after err_requests failing retries, whatever the arguments
r = Run(pc.variant_params("guard-safe")); s, d = r.run(60, lambda i: [call("amazon__place_order", "args%d" % i, True)])
check(s == 20 and "err_requests" in d["reason"], (s, d))

# 5. notool_requests: requests that made no tool call
r = Run({"notool_requests": 3}); s, d = r.run(30, lambda i: [] if i in (2, 5, 9) else [call(sha=str(i))])
check(s == 10, s)

# 6. guard variants: rules combine, first applicable fires; the tight variant never fires later than the safe one on the same run
check(pc.VARIANTS["guard"] == pc.VARIANTS["guard-safe"], "alias")
for fn in (lambda i: [call(sha=str(i))], lambda i: [call("t", "x", True)], lambda i: []):
    a = Run(pc.variant_params("guard-safe")).run(80, fn)[0]; b = Run(pc.variant_params("guard-tight")).run(80, fn)[0]
    check(a is not None and b is not None and b <= a, (a, b))
check(Run(pc.variant_params("guard-safe")).run(80, lambda i: [call(sha=str(i))])[0] == 44, "cap 44 binds first on a clean long run at 100 tokens/request")
# a normal successful-looking run (12 requests, mixed errors) is never touched by either guard
for v in ("guard-safe", "guard-tight", "cap", "budget", "loops"):
    r = Run(pc.variant_params(v), prompt=8000, cached=7000, out=300)
    check(r.run(12, lambda i: [call(sha=str(i), error=(i % 4 == 1))])[0] is None, v)

# 7. optional levers: max_tokens passes through; one inject
r = Run({"max_tokens": 2048}); d = r.next(); check(d["max_tokens"] == 2048 and d["action"] == "continue", d)
r = Run({"inject_at_step": 3, "inject_message": "hurry"}); acts = [r.next()["action"] for _ in range(6)]
check(acts == ["continue", "continue", "continue", "inject", "continue", "continue"], acts)
d = Run({"inject_at_step": 0, "inject_message": "hi"}).c.before_request({"step": 0, "prompt_tokens": 0, "cached_tokens": 0, "output_tokens": 0, "last_output_tokens": 0, "calls": [], "declared_n": 0, "elapsed_s": 0.0})
check(d["action"] == "inject" and d["message"] == "hi", d)

# 8. API: unknown variant, overrides, recommendation, determinism
try: pc.Controller({"variant": "nope"}); raise AssertionError("no error")
except ValueError: pass
check(pc.variant_params("cap", max_steps=30) == {"max_steps": 30}, "override")
check(pc.recommended("deepseek-ai/DeepSeek-V4.1-Flash")[0] == "guard-safe" and pc.recommended("openai/gpt-oss-120b")[0] == "off" and pc.recommended("other/model")[0] == "off", "recommendations")
seq = lambda: [Run(pc.variant_params("guard-tight")).run(80, lambda i: [call(sha=str(i % 7), error=(i % 2 == 0))]) for _ in range(2)]
a, b = seq(); check(a == b, "deterministic")

# 9. replay on a stored trace when present (tokens only: every request of a stored task-pass; budget stops where the offline counterfactual says)
root = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(HERE))), "inputs", "pilot", "local", "runs-scads")
tr = sorted(glob.glob(os.path.join(root, "scds-c1-a1-p1-c*", "trace", "calls.jsonl")))
if tr:
    rows = [json.loads(l) for l in open(tr[0])]; task = rows[0]["task"]; rows = [x for x in rows if x["task"] == task and x.get("status") == "ok"]
    c = pc.Controller({"budget_tokens": 30000}); pt = ct = ot = 0; stop = None; bill = 0.0
    for i, x in enumerate(rows):
        d = c.before_request({"step": i, "prompt_tokens": pt, "cached_tokens": ct, "output_tokens": ot, "last_output_tokens": 0, "calls": [], "declared_n": 17, "elapsed_s": 0.0})
        ref = bill >= 30000
        check((d["action"] == "stop") == (ref or stop is not None), "controller and reference bill disagree at request %d" % i)
        if d["action"] == "stop": stop = i; break
        pt += x["prompt"]; ct += x["cached"] or 0; ot += x["completion"]; bill += (x["prompt"] - (x["cached"] or 0)) + 0.08 * (x["cached"] or 0) + 4 * x["completion"]
print("ALL OK")
