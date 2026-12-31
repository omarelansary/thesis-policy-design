#!/usr/bin/env python
"""Version 6 and ODFuse on the 168 tasks of the second test (WS34; AUTH-132). Nothing older is edited: tools/v5_policy_v6.py as in the practice runs, checked by its hash. The only changes are those of v5_policy_ws25.py: the guard accepts the frozen test tasks instead of train, and version 5 underneath reads the lock of these task files."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; W = H.parent / "inputs/rq/ws23/plans"; sys.path.insert(0, str(H / "rq")); arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""; F = H / "v5_policy_v6.py"; b = F.read_bytes(); NAME = "test-first"
if hashlib.sha256(b).hexdigest()[:16] != "ae4279513757dc7e": sys.exit("a frozen program has changed; nothing was run")
if arg("--arm") not in ("m7_step", "ca_odf") or arg("--split") not in ("dev", "test_challenge"): sys.exit("agents m7_step and ca_odf only, on dev or the frozen test tasks; nothing was run")
if arg("--split") == "test_challenge":
    ok = {(W / n / "part1.sha256").read_text().strip(): n for n in ("test-first", "test-later")}
    if arg("--task-file-sha256") not in ok: sys.exit("test tasks: only the two frozen task files of the second test; nothing was run")
    NAME = ok[arg("--task-file-sha256")]
    import run_split
    _read = run_split.read_ids; run_split.read_ids = lambda p: _read(pathlib.Path(p).with_name("test_normal.txt") if pathlib.Path(p).name == "test_challenge.txt" else p)


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({text.count(old)} places for {old[:60]!r}); nothing was run")
    return text.replace(old, new)


def lock(code):
    """The two changes of v5_policy_ws25.py for the agent with programs."""
    code = swap(code, 'not in ("dev", "train")', 'not in ("dev", "test_challenge")')
    return swap(code, 'code, name, f = a.decode(), "v5_policy_v5", V5F', f'''code, name, f = swap(a.decode(), 'W = HERE.parent / "inputs/rq/ws20/plans"', 'W = HERE.parent / "inputs/rq/ws23/plans/{NAME}"'), "v5_policy_v5", V5F''')


s = swap(b.decode(), 'not in ("dev", "train")', 'not in ("dev", "test_challenge")')
s = swap(s, '"v5_policy_code"; code = take(f, "dec150c502662fad")', '"v5_policy_code"; code = LOCK(take(f, "dec150c502662fad"))')
if __name__ == "__main__": exec(compile(s, str(F), "exec"), {"__name__": "__main__", "__file__": str(F), "LOCK": lock})
