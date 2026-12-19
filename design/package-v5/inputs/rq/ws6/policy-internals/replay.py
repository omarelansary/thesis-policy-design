"""Replay of the policy_control Controller (tools/rq/policy_control.py semantics) on stored per-request trajectories.
before_request(state) is called before agent request s+1 with s requests made (s >= 1 for any stop); the last request of a run that ends by itself
is therefore never stopped.  A stop at step s truncates the run after request s (the predictor call, if any, is kept)."""
import lib

GUARD_SAFE = {"max_steps": 44, "budget_tokens": 600000, "err_requests": 20, "notool_requests": 4}


def request_bills(reqs):
    return [lib.refbill(r["prompt"], r["cached"], r["out"]) for r in reqs]


def replay(reqs, params, min_step=1, allow_last=False):
    """Returns None (no stop) or (step, reason_key).  Budget counts agent requests only (predictor excluded), as the harness does."""
    n = len(reqs)
    cp = cc = co = 0
    err = notool = 0
    for s in range(1, n + 1 if allow_last else n):          # decision before request s+1, after requests 1..s
        r = reqs[s - 1]
        cp += r["prompt"]; cc += r["cached"]; co += r["out"]
        if r["ncalls"] == 0:
            notool += 1
        elif r["all_err"]:
            err += 1
        if s < min_step:
            continue
        p = params
        if p.get("max_steps") is not None and s >= p["max_steps"]:
            return s, "max_steps"
        if p.get("budget_tokens") is not None and (cp - cc) + lib.R * cc + lib.W * co >= p["budget_tokens"]:
            return s, "budget"
        if p.get("err_requests") is not None and err >= p["err_requests"]:
            return s, "err_requests"
        if p.get("notool_requests") is not None and notool >= p["notool_requests"]:
            return s, "notool_requests"
    return None


def bill_upto(traj, s):
    """bill of the predictor call plus agent requests 1..s (s=None: whole run)."""
    reqs = traj["reqs"]
    b = sum(request_bills(reqs[:s] if s is not None else reqs))
    if traj["pred"]:
        p = traj["pred"]
        b += lib.refbill(p["prompt"], p["cached"], p["out"])
    return b
