#!/usr/bin/env python3
"""policy_control: in-execution runaway control (WS1, RQ programme, contract version 1, section 3 of PROGRAMME-2026-12-13.md).

Pure Python 3, standard library only, deterministic, no network. One Controller instance per task-pass (it keeps small counters; it
resets itself when `state["step"]` is 0 or goes backwards). Never sees the evaluator or ground truth.

    c = Controller({"variant": "guard-safe"})            # or explicit params, or a variant plus overrides
    d = c.before_request(state)   # {"action": "continue"|"stop"|"inject", "message": str|None, "max_tokens": int|None, "reason": str}

`state` keys used: step (agent requests so far), prompt_tokens, cached_tokens, output_tokens (cumulative), calls (list, oldest first, of
{"name", "args_sha", "error", "output_chars", "search"}; results of the previous request are included), declared_n, elapsed_s, last_output_tokens.

Stop rules (all optional; None = off; a stop is final):
  max_steps      stop before request max_steps+1 (state["step"] >= max_steps)
  budget_tokens  stop when the reference bill so far, (prompt - cached) + r_ref * cached + out_weight * output, reaches this value
  err_requests   stop when this many requests so far had every one of their tool calls fail (cumulative; the persistent-error-loop signal)
  notool_requests stop when this many requests so far made no tool call (text-only turns)
  min_step       no stop before this step (default 1: the first request is never stopped)
Other optional params: max_tokens (per-request output cap, default None); inject_at_step + inject_message (one nudge, default off; no effect is
claimed for it, it exists so the live pilot can test one).
Evidence for the recommended parameters: inputs/rq/ws1/README.md (development, designer-seen data; out-of-fold figures there).
"""

R_REF, OUT_W = 0.08, 4.0

VARIANTS = {
    # reproduces A1 exactly: always continue, no max_tokens
    "off": {},
    # one rule at a time (ablation / component attribution)
    "cap": {"max_steps": 44},
    "budget": {"budget_tokens": 600000},
    # loop signals alone (no length rule)
    "loops": {"err_requests": 20, "notool_requests": 4},
    # recommended for models whose runaways are loops (DeepSeek-V4.1-Flash on dev): zero successes lost in the development sample
    "guard-safe": {"max_steps": 44, "budget_tokens": 600000, "err_requests": 20, "notool_requests": 4},
    # tighter: earlier stops; 2 of 660 development successes lost in sample; more exposed to harder (longer) tasks
    "guard-tight": {"max_steps": 40, "budget_tokens": 450000, "err_requests": 16, "notool_requests": 4},
}
VARIANTS["guard"] = VARIANTS["guard-safe"]

# Which variant to use per model, with the evidence label (numbers: README.md; development data, out-of-fold where stated).
RECOMMENDED = {
    "deepseek-v4.1-flash": {"variant": "guard-safe", "evidence": "dev Stage C, 741 task-passes: leave-one-scenario-out saved 14.8% of the whole bill (95% CI 2.6 to 27.1), 2/660 successes lost; "
                            "fixed guard-safe in sample 14.2%, 0 lost"},
    "gpt-oss-120b": {"variant": "off", "evidence": "no rule is safe: leave-one-scenario-out best 3.6% saved with 9/322 successes lost; capped runs are long serial jobs that look like successes"},
}
DEFAULT_VARIANT = "off"      # unknown model: no control until a pilot on train tasks calibrates one (rules do not transfer across models in dev data)


def recommended(model):
    key = (model or "").lower().split("/")[-1]
    r = RECOMMENDED.get(key)
    return (r["variant"], r["evidence"]) if r else (DEFAULT_VARIANT, "no recommendation for this model; run the pilot calibration")


def variant_params(name, **overrides):
    """Explicit parameter dict of a named variant (what policy_config should put in `control_params`: the harness passes only that dict to Controller)."""
    return resolve_params(dict({"variant": name}, **overrides))


def resolve_params(params):
    params = params or {}
    name = params.get("variant", "off")
    if name not in VARIANTS: raise ValueError("unknown control variant %r" % (name,))
    p = dict(VARIANTS[name])
    for k, v in params.items():
        if k != "variant": p[k] = v
    return p


class Controller:
    def __init__(self, params=None):
        self.p = resolve_params(params)
        self._reset()

    def _reset(self):
        self._seen = 0; self._last_step = 0; self._err_req = 0; self._notool = 0; self._stopped = None; self._injected = False

    def _out(self, action, reason, message=None):
        return {"action": action, "message": message, "max_tokens": self.p.get("max_tokens"), "reason": reason}

    def before_request(self, state):
        p = self.p
        step = int(state.get("step", 0) or 0)
        if step == 0 or step < self._last_step: self._reset()
        if self._stopped: return self._out("stop", self._stopped)
        calls = state.get("calls") or []
        if step > self._last_step:
            new = calls[self._seen:] if len(calls) >= self._seen else calls
            if not new: self._notool += 1
            elif all(c.get("error") for c in new): self._err_req += 1
            self._seen = len(calls); self._last_step = step
        if step >= max(1, int(p.get("min_step", 1))):
            why = None
            if p.get("max_steps") is not None and step >= p["max_steps"]:
                why = "max_steps: %d requests made (limit %d)" % (step, p["max_steps"])
            elif p.get("budget_tokens") is not None:
                pt = state.get("prompt_tokens", 0) or 0; ct = state.get("cached_tokens", 0) or 0; ot = state.get("output_tokens", 0) or 0
                bill = (pt - ct) + p.get("r_ref", R_REF) * ct + p.get("out_weight", OUT_W) * ot
                if bill >= p["budget_tokens"]: why = "budget: reference bill %.0f reached %s" % (bill, p["budget_tokens"])
            if why is None and p.get("err_requests") is not None and self._err_req >= p["err_requests"]:
                why = "err_requests: %d requests in which every tool call failed (limit %d)" % (self._err_req, p["err_requests"])
            if why is None and p.get("notool_requests") is not None and self._notool >= p["notool_requests"]:
                why = "notool_requests: %d requests without a tool call (limit %d)" % (self._notool, p["notool_requests"])
            if why:
                self._stopped = why
                return self._out("stop", why)
        if p.get("inject_at_step") is not None and not self._injected and step >= p["inject_at_step"] and p.get("inject_message"):
            self._injected = True
            return self._out("inject", "inject_at_step %d" % p["inject_at_step"], p["inject_message"])
        return self._out("continue", "no rule fired")
