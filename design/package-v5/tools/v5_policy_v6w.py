#!/usr/bin/env python
"""Loader for version 6 that finds a similar earlier task by its words (WS36; AUTH-135). Practice tasks only. Nothing older is edited.
m7_word  version 6 (m7_step) with one change: --mem-file is a list of earlier requests (rq/recognise.py) and the request itself is compared with it; before, the file said for each task number which earlier task is similar."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); f = H / "v5_policy_v6.py"; b = f.read_bytes()
if hashlib.sha256(b).hexdigest()[:16] != "ae4279513757dc7e": sys.exit("version 6 has changed; nothing was run")
if sys.argv.count("--arm") != 1 or sys.argv[sys.argv.index("--arm") + 1] != "m7_word": sys.exit("agent m7_word only; nothing was run")
sys.argv[sys.argv.index("--arm") + 1] = "m7_step"; code = b.decode()
end = '''        assert "\\\\" not in x and "\'\'\'" not in x\n'''; w1, w2 = 'MEM = json.load(open(args.mem_file)) if MEM_ARM else {}', '            m_ = MEM.get(CUR["task"]) or {}'
new = f"patch({w1!r}, {'import recognise as RC_; STORE_ = RC_.load(args.mem_file); MEM = {}'!r})\n"      # the lines below go into the text of the frozen harness, like version 6's own changes
new += f"patch({w2!r}, " + repr('            MEM[CUR["task"]] = RC_.find(STORE_, world.task.instruction)') + f" + chr(10) + {w2!r})\n"
if code.count(end) != 1: sys.exit(f"the loader does not fit ({code.count(end)}); nothing was run")
code = code.replace(end, f"        x = {new!r} + x\n" + end)
if __name__ == "__main__": exec(compile(code, "<v5_policy_v6 with word comparison>", "exec"), {"__name__": "__main__", "__file__": str(f)})
