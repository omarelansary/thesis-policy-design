#!/usr/bin/env python
"""The real Executor on the 168 tasks of the second test (WS28; AUTH-123). The loaders v5_policy_ws28.py and v5_policy_ws28b.py as in the practice runs (examples that begin with Executor's own search); the only change: the practice-only guard asks for the test split instead."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); i = sys.argv.index("--arm") + 1
if sys.argv[i] != "a1_execsearch": sys.exit("agent a1_execsearch only; nothing was run")
W = H.parent / "inputs/rq/ws23/plans"; k = "--task-file-sha256"; got = sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""      # the lock of the second test, as in v5_policy_ws25.py: its own task list, only its two frozen task files
if got not in {(W / n / "part1.sha256").read_text().strip() for n in ("test-first", "test-later")}: sys.exit("test tasks: only the two frozen task files of the second test; nothing was run")
import run_split
_read = run_split.read_ids; run_split.read_ids = lambda p: _read(pathlib.Path(p).with_name("test_normal.txt") if pathlib.Path(p).name == "test_challenge.txt" else p)
import executor_link as EL, executor_lessons as LE
_t = EL.tutorial; LE.EL = type("T", (), {"tutorial": staticmethod(_t), "PRE": EL.PRE}); EL.tutorial = LE.search
sys.argv[i] = "a1_executor"; f = H / "v5_policy_ws28.py"; s = f.read_text(); old = 'arg("--split") not in ("dev", "train"): sys.exit("practice tasks only'
if s.count(old) != 1: sys.exit("the loader does not fit; nothing was run")
if __name__ == "__main__": exec(compile(s.replace(old, 'arg("--split") != "test_challenge": sys.exit("test tasks only'), str(f), "exec"), {"__name__": "__main__", "__file__": str(f)})
