#!/usr/bin/env python3
"""WS5: glue between the harness `tools/v5_policy.py` and the three policy modules of contract v1.1 (policy_config, policy_exposure, policy_control). Pure Python, offline, no AppWorld.
Loads the real module when `tools/rq/<name>.py` exists; falls back to `stub_*.py` only with allow_stub (or always with force_stub); validates what the modules return; builds the controller state.
Contract v1.1 (lead, 2026-12-13): exposure_params may carry "exclude_scenarios": list[str] (history of those scenarios must be left out); the harness sets it to the current task's scenario with --loo-history."""
import hashlib, importlib.util, json, math, pathlib

RQ = pathlib.Path(__file__).resolve().parent
NAMES = {"config": ("policy_config", "stub_config"), "exposure": ("policy_exposure", "stub_exposure"), "control": ("policy_control", "stub_control")}
CHECK_ARMS = ("pol_full", "pol_mwchk")      # WS8 amendment 4 (INT-T-181): a memory file plus the check step (policy_waste_guard, early-search recheck); pol_full = the four-step policy, pol_mwchk = a wrong list with the check
MEM_ARMS = ("pol_mtool", "pol_mproc", "pol_mwrong", "pol_mnote") + CHECK_ARMS      # WS8 (AUTH-093): pol_nocon plus a memory file (--mem-file); same components as pol_nocon
POL_ARMS = ("pol", "pol_noexp", "pol_nocon", "pol_nolay", "pol_noctl", "pol_fixcfg") + MEM_ARMS      # pol_noctl and pol_fixcfg are the names used by the WS4 sampler: aliases of pol_nocon and pol_nolay
REQUIRED = {"config": "deployment_config", "exposure": "initial_exposure", "control": "Controller"}


class PolicyError(Exception):
    """A policy module failed or returned something outside the contract; the harness stops the run (fail fast; --max-policy-errors)."""


def _load(path, modname):
    spec = importlib.util.spec_from_file_location(modname, str(path))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def load_policy(allow_stub=False, force_stub=False, rq_dir=RQ):
    """Returns (modules {config, exposure, control}, sources {component: {"module","kind","sha256"}})."""
    mods, src = {}, {}
    for comp, (real, stub) in NAMES.items():
        rp, sp = pathlib.Path(rq_dir) / f"{real}.py", pathlib.Path(rq_dir) / f"{stub}.py"
        if force_stub:
            path, kind, name = sp, "stub", stub
        elif rp.exists():
            path, kind, name = rp, "real", real
        elif allow_stub:
            path, kind, name = sp, "stub", stub
        else:
            raise PolicyError(f"{real}.py is missing in {rq_dir}; the stub is used only with --allow-stub (offline) or --force-stub")
        m = _load(path, name)
        if not hasattr(m, REQUIRED[comp]):
            raise PolicyError(f"{name}.py lacks {REQUIRED[comp]}")
        mods[comp] = m
        src[comp] = {"module": name, "kind": kind, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}
    return mods, src


def route_from_args(price, route_r=None, write_premium=1.0, output_weight=None, cache_warm=False):
    """price = (fresh, cached, output) per token; the route dict of the contract."""
    r = route_r if route_r is not None else (price[1] / price[0] if price[0] else 1.0)
    ow = output_weight if output_weight is not None else (price[2] / price[0] if price[0] else 4.0)
    return {"r": float(r), "write_premium": float(write_premium), "output_weight": float(ow), "cache_warm_expected": bool(cache_warm)}


def check_config(cfg):
    if not isinstance(cfg, dict):
        raise PolicyError("deployment_config did not return a dict")
    if cfg.get("layout") not in ("message", "array"):
        raise PolicyError(f"config layout {cfg.get('layout')!r} not in message/array")
    for k in ("exposure", "control"):
        if not isinstance(cfg.get(k), str) or not cfg[k]:
            raise PolicyError(f"config {k} must be a non-empty string")
    out = {"layout": cfg["layout"], "exposure": cfg["exposure"], "control": cfg["control"], "why": str(cfg.get("why", ""))}
    for k in ("control_params", "exposure_params"):
        v = cfg.get(k, {})
        if not isinstance(v, dict):
            raise PolicyError(f"config {k} must be a dict")
        out[k] = json.loads(json.dumps(v))          # JSON-clean copy: also proves it is traceable
    return out


def effective_components(arm, cfg):
    """Which components are ON for an arm: pol all; pol_noexp no exposure; pol_nocon no control; pol_nolay layout forced to the default message layout."""
    layout = "message" if arm in ("pol_nolay", "pol_fixcfg") else cfg["layout"]
    expose = arm != "pol_noexp" and cfg["exposure"] != "none"
    control = arm not in ("pol_nocon", "pol_noctl") + MEM_ARMS and cfg["control"] != "off"
    return {"layout": layout, "exposure": expose, "control": control}


def normalize_name(n):
    n = str(n).strip()
    return n.replace(".", "__", 1) if "__" not in n else n


def check_exposure(out, catalogue_names, core_names, max_declared):
    """Returns (declared, info). Unknown names, core names and duplicates are dropped and counted; the list is cut at max_declared (recorded)."""
    if not isinstance(out, dict) or not isinstance(out.get("declare"), list):
        raise PolicyError("initial_exposure must return a dict with a list under 'declare'")
    req = [normalize_name(n) for n in out["declare"]]
    seen, declared, unknown, core, dup = set(), [], [], [], []
    for n in req:
        if n in seen:
            dup.append(n)
        elif n in core_names:
            core.append(n)
        elif n not in catalogue_names:
            unknown.append(n)
        else:
            declared.append(n)
        seen.add(n)
    cut = declared[max_declared:]
    declared = declared[:max_declared]
    return declared, {"requested_n": len(req), "unknown": unknown, "core_dropped": core, "duplicates": dup, "truncated": cut,
                      "predictor_used": bool(out.get("predictor_used")), "why": str(out.get("why", ""))}


def check_control(out):
    if not isinstance(out, dict) or out.get("action") not in ("continue", "stop", "inject"):
        raise PolicyError(f"before_request returned an invalid action: {out!r}"[:300])
    msg = out.get("message")
    if out["action"] == "inject" and not (isinstance(msg, str) and msg.strip()):
        raise PolicyError("action inject needs a non-empty message")
    mt = out.get("max_tokens")
    if mt is not None and (isinstance(mt, bool) or not isinstance(mt, int) or mt < 1):
        raise PolicyError(f"max_tokens must be a positive int or None, got {mt!r}")
    return {"action": out["action"], "message": msg if out["action"] == "inject" else None, "max_tokens": mt, "reason": str(out.get("reason", ""))}


def args_sha(args):
    try:
        s = json.dumps(args, sort_keys=True, default=str)
    except Exception:  # noqa: BLE001
        s = repr(args)
    return hashlib.sha256(s.encode()).hexdigest()[:12]


def make_state(step, prompt_tokens, cached_tokens, output_tokens, last_output_tokens, calls, declared_n, elapsed_s):
    return {"step": int(step), "prompt_tokens": int(prompt_tokens), "cached_tokens": int(cached_tokens), "output_tokens": int(output_tokens),
            "last_output_tokens": int(last_output_tokens), "calls": [dict(c) for c in calls], "declared_n": int(declared_n), "elapsed_s": float(elapsed_s)}


def check_state(s):
    keys = {"step", "prompt_tokens", "cached_tokens", "output_tokens", "last_output_tokens", "calls", "declared_n", "elapsed_s"}
    assert set(s) == keys, set(s) ^ keys
    for c in s["calls"]:
        assert set(c) == {"name", "args_sha", "error", "output_chars", "search"}, c
    return True


def place_order_summary(calls):
    """Per-task count of amazon place_order calls and their errors (the sqlmodel issue makes every one of them fail)."""
    po = [c for c in calls if c["name"] == "amazon__place_order"]
    return {"place_order_calls": len(po), "place_order_errors": sum(1 for c in po if c["error"])}
