#!/usr/bin/env python
"""Loader for version 6 and for ODFuse (WS31; AUTH-128). Practice tasks only. Nothing older is edited; every file underneath is checked by its hash.
m7_lean  version 5 with programs and the lean start (rq/policy_modules_lean.py); recorded by the harness as m5_rabk, the run folder's name says m7_lean
m7_step  the same with ODFuse's rule for the size of a step
ca_odf   ODFuse as its authors publish it: their prompt, unchanged but for the name of the field that holds the task, in the benchmark's code-writing agent (recorded as ca). The prompt is not in the repository; its source and hash are in the protocol.
m6_tool, ca: unchanged, so that all agents can run through one program."""
import hashlib, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""; ARM = arg("--arm")
if ARM not in ("m7_lean", "m7_step", "ca_odf", "m6_tool", "ca") or arg("--split") not in ("dev", "train"): sys.exit("practice tasks only, agents m7_lean, m7_step, ca_odf, m6_tool, ca; nothing was run")


def take(f, sha):
    b = f.read_bytes()
    if hashlib.sha256(b).hexdigest()[:16] != sha: sys.exit(f"{f.name} has changed; nothing was run")
    return b.decode()


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({text.count(old)} places for {old[:60]!r}); nothing was run")
    return text.replace(old, new)


if ARM == "ca_odf":
    f, name = H / "v5_policy.py", "v5_policy with the prompt of ODFuse"; q = H.parent / "inputs/pilot/local/odfuse/odfuse-for-our-version.txt"; take(q, "d33b41d6387ad1e9")
    code = swap(take(f, "42a07a9a8d43bdce"), 'P + "/react_code_agent/instructions.txt"', repr(str(q))); sys.argv[sys.argv.index("--arm") + 1] = "ca"
else:
    f, name = H / "v5_policy_code.py", "v5_policy_code"; code = take(f, "dec150c502662fad")
    if ARM.startswith("m7_"):
        sys.argv[sys.argv.index("--arm") + 1] = "m6_tool"; name = "v5_policy_code with the lean start"
        # no backslash and no triple quote below: this text passes through two more string literals
        a = '            raise Stop("tool count rule unresolved for this request")'; b = '        calls = [0]'
        x = f"patch({a!r}, {a!r} + chr(10) + " + repr('        if POLICY and CUR["declared"] is not None: want = CUR["surface"].n_tools') + ")\n"
        x += f"patch({b!r}, " + repr('        import policy_modules_lean as ML_; n_all = len(cat); cat = ML_.shortlist(cat, self.world.task.instruction, HISTORY, RUNCFG["exposure_params"], [CUR["task"].rsplit("_", 1)[0]] if args.loo_history else [], POLICY_MODS["exposure"]); policy_event({"kind": "shortlist", "all": n_all, "read": len(cat)})') + f" + chr(10) + {b!r})\n\n\n"
        d, e = '            CUR.update(seeds=seeds)', ' or CUR["agent_reqs"] > CHECK_P["recheck_until"]:'
        x = f"patch({d!r}, {d!r} + chr(10) + " + repr('            import policy_modules_lean as ML_; policy_event({"kind": "examples", "changed": ML_.examples(self.messages)})') + f")\npatch({e!r}, " + repr(' or getattr(self.surface, "opened", False)' + e) + ")\n" + x
        q = '        completed = "supervisor__complete_task" in called'
        x = f"patch({q!r}, " + repr(q + ' or any(c.get("name") == "supervisor__complete_task" for c in CUR["ctl_calls"])') + ")\n" + x
        assert "\\" not in x and "'''" not in x
        code = swap(code, "SurfaceP = MC.surface(Surface5);", f"import policy_modules_lean as ML; ML.setup({ARM == 'm7_step'}); SurfaceP = ML.surface(MC.surface(Surface5));")
        code = swap(code, 'add + "def on_outputs5(outputs, names, event):")', f'add + {x!r} + "def on_outputs5(outputs, names, event):")'); code = swap(code, "'\"V2_MOCK\": MC.mock,'", "'\"V2_MOCK\": ML.mock,'")
if __name__ == "__main__": exec(compile(code, str(f) if name == f.stem else f"<{name}>", "exec"), {"__name__": "__main__", "__file__": str(f)})
