#!/usr/bin/env python
"""Loader of the second test with six agents (WS25; AUTH-118). Nothing older is edited. a1, ca, k0, m5_rabk, m5_noexp: through the loader of WS23, unchanged.
m6_tool (version 1, the policy with a program tool): through the loader of WS24, unchanged but for two places: it accepts the frozen test tasks instead of train, and version 5 below it reads the lock of these task files."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; W = H.parent / "inputs/rq/ws23/plans"; sys.path.insert(0, str(H / "rq")); arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""


def take(name, h):
    b = (H / name).read_bytes()
    if hashlib.sha256(b).hexdigest()[:16] != h: sys.exit("a frozen program has changed; nothing was run")
    return b.decode()


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({old[:50]!r}); nothing was run")
    return text.replace(old, new)


if arg("--arm") != "m6_tool": f = "v5_policy_ws23.py"; code = take(f, "2db7db4966ad66ee")
else:
    f = "v5_policy_code.py"; code = take(f, "dec150c502662fad"); name = "test-first"
    if arg("--split") not in ("dev", "test_challenge"): sys.exit("dev or the frozen test tasks only; nothing was run")
    if arg("--split") == "test_challenge":
        ok = {(W / n / "part1.sha256").read_text().strip(): n for n in ("test-first", "test-later")}
        if arg("--task-file-sha256") not in ok: sys.exit("test tasks: only the two frozen task files of the second test; nothing was run")
        name = ok[arg("--task-file-sha256")]
        import run_split
        _read = run_split.read_ids; run_split.read_ids = lambda p: _read(pathlib.Path(p).with_name("test_normal.txt") if pathlib.Path(p).name == "test_challenge.txt" else p)
    code = swap(code, 'not in ("dev", "train")', 'not in ("dev", "test_challenge")')
    code = swap(code, 'code, name, f = a.decode(), "v5_policy_v5", V5F', f'''code, name, f = swap(a.decode(), 'W = HERE.parent / "inputs/rq/ws20/plans"', 'W = HERE.parent / "inputs/rq/ws23/plans/{name}"'), "v5_policy_v5", V5F''')
if __name__ == "__main__": exec(compile(code, str(H / f), "exec"), {"__name__": "__main__", "__file__": str(H / f)})
