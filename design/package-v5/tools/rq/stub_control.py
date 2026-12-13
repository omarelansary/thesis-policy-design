"""WS5 stub of policy_control (contract v1.1). Controller(params).before_request(state) -> {"action","message","max_tokens","reason"}. With empty params it always continues
(A1 exactly). Rules are scripted for harness tests only: inject_at/inject_message, cap_from/cap_tokens, stop_at, stop_on_repeat, stop_on_errors. Fails (ValueError) if the state keys differ from contract v1."""


class Controller:
    def __init__(self, params):
        self.p = dict(params or {})

    def before_request(self, state):
        keys = {"step", "prompt_tokens", "cached_tokens", "output_tokens", "last_output_tokens", "calls", "declared_n", "elapsed_s"}
        if set(state) != keys:      # the stub enforces the contract's state keys so that a harness deviation fails the offline tests
            raise ValueError(f"state keys differ from contract v1: {sorted(set(state) ^ keys)}")
        for c in state["calls"]:
            if set(c) != {"name", "args_sha", "error", "output_chars", "search"}:
                raise ValueError(f"call keys differ from contract v1: {sorted(c)}")
        p, step = self.p, state["step"]
        if p.get("raise_at") is not None and step == p["raise_at"]:
            raise RuntimeError("stub controller failure (test)")
        cap = p.get("cap_tokens") if p.get("cap_from") is not None and step >= p["cap_from"] else None
        if p.get("stop_at") is not None and step >= p["stop_at"]:
            return {"action": "stop", "message": None, "max_tokens": None, "reason": f"stub stop at step {step}"}
        if p.get("stop_on_errors") and sum(1 for c in state["calls"] if c["error"]) >= p["stop_on_errors"]:
            return {"action": "stop", "message": None, "max_tokens": None, "reason": f"stub: {p['stop_on_errors']} calls ended in an error"}
        if p.get("stop_on_repeat"):
            seen = {}
            for c in state["calls"]:
                k = (c["name"], c["args_sha"])
                seen[k] = seen.get(k, 0) + 1
                if seen[k] >= p["stop_on_repeat"]:
                    return {"action": "stop", "message": None, "max_tokens": None, "reason": f"stub: call {c['name']} repeated {seen[k]} times"}
        if p.get("inject_at") is not None and step == p["inject_at"]:
            return {"action": "inject", "message": p["inject_message"], "max_tokens": cap, "reason": "stub inject"}
        return {"action": "continue", "message": None, "max_tokens": cap, "reason": "stub continue"}
