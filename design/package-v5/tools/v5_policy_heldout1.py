#!/usr/bin/env python
"""Loader for version 3 on the FIRST THIRD of the held-out tasks (WS15; the human's yes: INT-T-210). tools/v5_policy_cmp.py is not edited (hash checked).
It opens two locks, and only for the arm m3_rabk with the task file of part 1 (hash below): version 2's refusal of held-out tasks, and the harness' refusal of a memory file there. With any other arm or task file both locks stay shut."""
import hashlib, pathlib, sys
F, SHA, PART1 = pathlib.Path(__file__).resolve().parent / "v5_policy_cmp.py", "acce39fb876eea77", "1f0df6b7a64d86ab504ffa422966843d626055e0dd69d188f3ffc3bda6ced18c"
raw = F.read_bytes()
if hashlib.sha256(raw).hexdigest()[:16] != SHA: sys.exit("the comparison loader has changed; nothing was run")
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""
if not (arg("--arm") == "m3_rabk" and arg("--split") == "test_challenge" and arg("--task-file-sha256") == PART1): sys.exit("this loader runs version 3 on held-out part 1 only; nothing was run")
c = raw.decode(); A = '''put('if ARM not in ARMS2 + ("pol_nocon",)', 'if ARM not in ARMS2 + ("pol_nocon", "a1")')\n'''
if c.count(A) != 1: sys.exit("the unlock does not fit the comparison loader; nothing was run")
OLD, NEW = "if MEM_ARM != bool(args.mem_file) or (MEM_ARM and HELDOUT):", "if MEM_ARM != bool(args.mem_file):"
UNLOCK = f'src = src.replace("{OLD}", "{NEW}") if src.count("{OLD}") == 1 else sys.exit("the unlock does not fit the harness; nothing was run")'      # one statement in place of version 2's refusal
c = c.replace(A, A + '''put('if "test_challenge" in sys.argv: sys.exit("version 2 is not authorised on held-out tasks; nothing was run")', ''' + repr(UNLOCK) + ")\n")
if __name__ == "__main__": exec(compile(c, "<v5_policy_cmp for held-out part 1>", "exec"), {"__name__": "__main__", "__file__": str(F)})
