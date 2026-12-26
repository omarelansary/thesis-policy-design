#!/usr/bin/env python
"""Loader of the final test (WS21; AUTH-111): the default agent (a1), version 3 (m3_rabk) and version 5 (m5_rabk). Nothing older is edited.
a1 runs through the harness tools/v5_policy.py itself, as in the held-out run of December; the two versions through version 5's loader, whose only change here is which held-out task file it accepts:
parts 2 and 3 (hash in inputs/rq/ws21/plans/part1.sha256; the name of that file is the one the loader asks for) instead of the practice selection."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; W = H.parent / "inputs/rq/ws21/plans"; V5F, SHA5, BASE, SHA0 = H / "v5_policy_v5.py", "7db1602843a23ac0", H / "v5_policy.py", "42a07a9a8d43bdce"
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""
a, b = V5F.read_bytes(), BASE.read_bytes()
if hashlib.sha256(a).hexdigest()[:16] != SHA5 or hashlib.sha256(b).hexdigest()[:16] != SHA0: sys.exit("a frozen program has changed; nothing was run")
if arg("--arm") not in ("a1", "m3_rabk", "m5_rabk"): sys.exit("the final test runs a1, m3_rabk and m5_rabk only; nothing was run")
if arg("--split") == "test_challenge" and arg("--task-file-sha256") != (W / "part1.sha256").read_text().strip(): sys.exit("held-out tasks: only parts 2 and 3 of the final test; nothing was run")
if arg("--arm") == "a1": code, name, f = b.decode(), "v5_policy", BASE
else:
    code = a.decode(); old = 'W = HERE.parent / "inputs/rq/ws20/plans"'
    if code.count(old) != 1: sys.exit("the task file lock does not fit; nothing was run")
    code, name, f = code.replace(old, 'W = HERE.parent / "inputs/rq/ws21/plans"'), "v5_policy_v5 for the final test", V5F
if __name__ == "__main__": exec(compile(code, str(f) if name == "v5_policy" else f"<{name}>", "exec"), {"__name__": "__main__", "__file__": str(f)})
