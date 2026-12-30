#!/usr/bin/env python
"""Loader for the test of the early choice with programs (WS32; AUTH-129). Practice tasks only. Nothing older is edited.
m6_tool   version 5 with programs, unchanged (through tools/v5_policy_code.py)
m6_noexp  the same program with the early choice switched off, as m5_noexp in the second test (run_hooks.effective_components says exposure off): no prediction request, no reused list; search, programs, repairs and guards stay. The harness records it as m5_rabk; the run folder's name says m6_noexp."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""; F = H / "v5_policy_code.py"; b = F.read_bytes()
if hashlib.sha256(b).hexdigest()[:16] != "dec150c502662fad": sys.exit("a frozen program has changed; nothing was run")
if arg("--arm") not in ("m6_tool", "m6_noexp") or arg("--split") not in ("dev", "train"): sys.exit("practice tasks only, agents m6_tool and m6_noexp; nothing was run")
if arg("--arm") == "m6_noexp":
    import run_hooks
    _on = run_hooks.effective_components; run_hooks.effective_components = lambda arm, cfg: {**_on(arm, cfg), "exposure": False}
    sys.argv[sys.argv.index("--arm") + 1] = "m6_tool"
if __name__ == "__main__": exec(compile(b.decode(), str(F), "exec"), {"__name__": "__main__", "__file__": str(F)})
