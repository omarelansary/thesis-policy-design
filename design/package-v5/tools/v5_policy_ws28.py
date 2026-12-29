#!/usr/bin/env python
"""Loader for the real Executor as an agent (WS28; AUTH-122). PRACTICE TASKS ONLY. Nothing older is edited.
a1_executor   AppWorld's function-calling agent, same prompt, same limits as normal search; its tools are the three that Executor itself serves (recorded by the harness as a1; the run folder's name says a1_executor)"""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""
f = H / "v5_policy.py"; b = f.read_bytes()
if hashlib.sha256(b).hexdigest()[:16] != "42a07a9a8d43bdce": sys.exit("a frozen program has changed; nothing was run")
if arg("--arm") != "a1_executor" or arg("--split") not in ("dev", "train"): sys.exit("practice tasks only, agent a1_executor; nothing was run")


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({text.count(old)} places for {old[:60]!r}); nothing was run")
    return text.replace(old, new)


sys.argv[sys.argv.index("--arm") + 1] = "a1"; code = b.decode(); I = "import executor_link as EL_; "
nxt = '        if args.arm == "a1" and args.surface_note:'; code = swap(code, nxt, f"        {I}EL_.install(self, world, globals())\n{nxt}")
old = '        if args.arm == "k0":\n            self.functions, self.surface = cleaned, None\n'; code = swap(code, old, f'        if args.arm == "a1":\n            {I}self.functions, self.surface = EL_.functions(), None\n' + old.replace("if args", "elif args", 1))
code = swap(code, '        elif args.arm == "a1":\n            want = 17\n', '        elif args.arm == "a1":\n            want = 3\n')
old = '                ev["route"] = "declared"\n'; code = swap(code, old, old + f'                {I}ei.content = EL_.code_for(name, calls[ei.metadata["id"]]["function"]["arguments"])\n')
old = '    if args.arm in ("k0", "ks", "ps"):\n        script = '; code = swap(code, old, f'    if args.arm == "a1":\n        {I}script = EL_.mock()\n' + old.replace("    if args", "    elif args", 1))
if __name__ == "__main__": exec(compile(code, str(f), "exec"), {"__name__": "__main__", "__file__": str(f)})
