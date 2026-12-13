"""WS5 stub of policy_config (contract v1.1). Used only offline and only with an explicit harness flag; never live.
Profile (environment variable V5P_STUB_PROFILE, comma list; read by the stubs only): default = A1 (layout message, exposure none, control off).
  array   -> layout "array" (native append of discovered definitions)
  expose  -> exposure "stub_fixed" (uses the predictor callable once; declares the first params['n'] non-core catalogue tools)
  inject  -> control "stub_rules" with an inject at step 3 and max_tokens 777 from step 2
  stop    -> control "stub_rules" with a stop when step >= 5
  stoperr -> control "stub_rules" with a stop when 2 calls ended in an error
  boom    -> control "stub_rules" that raises RuntimeError at step 2 (fail-fast test)
  stopcalls -> control "stub_rules" with a stop when the same call (name, args_sha) repeats 3 times (exercises the calls list)"""
import os


def deployment_config(route, model, mode="v0", **kw):      # lead 2026-12-13: accepts the harness's --policy-mode (ignored by the stub)
    prof = {t for t in os.environ.get("V5P_STUB_PROFILE", "").split(",") if t}
    for k in ("r", "write_premium", "output_weight", "cache_warm_expected"):
        if k not in route:
            raise KeyError(k)
    cp = {}
    if "inject" in prof:
        cp.update(inject_at=3, inject_message="[stub] reminder: finish the task and call supervisor.complete_task.", cap_from=2, cap_tokens=777)
    if "stop" in prof:
        cp.update(stop_at=5)
    if "stoperr" in prof:
        cp.update(stop_on_errors=2)
    if "boom" in prof:
        cp.update(raise_at=2)
    if "stopcalls" in prof:
        cp.update(stop_on_repeat=3)
    return {"layout": "array" if "array" in prof else "message", "exposure": "stub_fixed" if "expose" in prof else "none",
            "control": "stub_rules" if cp else "off", "control_params": cp, "exposure_params": {"n": 3}, "why": f"stub profile {sorted(prof)}"}
