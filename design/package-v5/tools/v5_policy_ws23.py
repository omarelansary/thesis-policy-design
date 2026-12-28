#!/usr/bin/env python
"""Loader of the second test (WS23; AUTH-116). Nothing older is edited. Five agents on the 168 tasks of test_normal, or on practice tasks (dev):
a1 search on demand, ca code-writing agent, k0 all tools: through tools/v5_policy.py itself. m5_rabk the final policy: through version 5's loader.
m5_noexp the same program with the early choice switched off (run_hooks.effective_components says exposure off, as for the arm pol_noexp): no predictor request, no reused list; everything else stays. The harness records it as m5_rabk; the run folder's name says m5_noexp.
The harness knows one held-out split, test_challenge, with all its locks. Here that mode reads the id list of test_normal instead; only the two frozen task files are accepted."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; W = H.parent / "inputs/rq/ws23/plans"; V5F, SHA5, BASE, SHA0 = H / "v5_policy_v5.py", "7db1602843a23ac0", H / "v5_policy.py", "42a07a9a8d43bdce"
sys.path.insert(0, str(H / "rq"))
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""
a, b = V5F.read_bytes(), BASE.read_bytes()
if hashlib.sha256(a).hexdigest()[:16] != SHA5 or hashlib.sha256(b).hexdigest()[:16] != SHA0: sys.exit("a frozen program has changed; nothing was run")
ARM, NAME = arg("--arm"), "test-first"
if ARM not in ("a1", "ca", "k0", "m5_rabk", "m5_noexp") or arg("--split") not in ("dev", "test_challenge"): sys.exit("the second test runs a1, ca, k0, m5_rabk and m5_noexp only, on dev or the frozen test tasks; nothing was run")
if arg("--split") == "test_challenge":
    ok = {(W / n / "part1.sha256").read_text().strip(): n for n in ("test-first", "test-later")}
    if arg("--task-file-sha256") not in ok: sys.exit("test tasks: only the two frozen task files of the second test; nothing was run")
    NAME = ok[arg("--task-file-sha256")]
    import run_split
    _read = run_split.read_ids; run_split.read_ids = lambda p: _read(pathlib.Path(p).with_name("test_normal.txt") if pathlib.Path(p).name == "test_challenge.txt" else p)
if ARM == "m5_noexp":
    import run_hooks
    _on = run_hooks.effective_components; run_hooks.effective_components = lambda arm, cfg: {**_on(arm, cfg), "exposure": False}
    sys.argv[sys.argv.index("--arm") + 1] = "m5_rabk"
if ARM in ("a1", "ca", "k0"): code, name, f = b.decode(), "v5_policy", BASE
else:
    code = a.decode(); old = 'W = HERE.parent / "inputs/rq/ws20/plans"'
    if code.count(old) != 1: sys.exit("the task file lock does not fit; nothing was run")
    code, name, f = code.replace(old, f'W = HERE.parent / "inputs/rq/ws23/plans/{NAME}"'), "v5_policy_v5 for the second test", V5F
if __name__ == "__main__": exec(compile(code, str(f) if name == "v5_policy" else f"<{name}>", "exec"), {"__name__": "__main__", "__file__": str(f)})
