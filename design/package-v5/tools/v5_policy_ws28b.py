#!/usr/bin/env python
"""v5_policy_ws28.py, unchanged, with another form of the worked examples (WS28, addendum of 29 December). a1_execnone: without the examples. a1_execsearch: every example begins with Executor's own search. PRACTICE TASKS ONLY."""
import pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); i = sys.argv.index("--arm") + 1; form = {"a1_execnone": "none", "a1_execsearch": "search"}.get(sys.argv[i])
if not form: sys.exit("agents a1_execnone, a1_execsearch; nothing was run")
import executor_link as EL, executor_lessons as LE
if form == "none": EL.tutorial = LE.none
else: _t = EL.tutorial; LE.EL = type("T", (), {"tutorial": staticmethod(_t), "PRE": EL.PRE}); EL.tutorial = LE.search
sys.argv[i] = "a1_executor"; f = H / "v5_policy_ws28.py"
if __name__ == "__main__": exec(compile(f.read_text(), str(f), "exec"), {"__name__": "__main__", "__file__": str(f)})
