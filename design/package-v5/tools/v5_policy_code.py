#!/usr/bin/env python
"""Loader for the two versions with code writing (WS24; AUTH-117). Practice tasks only. Nothing older is edited; every file underneath is checked by its hash.
m6_tool  version 5 with tools__program (recorded by the harness as m5_rabk; the run folder's name says m6_tool)
ca_early the benchmark's code-writing agent with our early choice (recorded as ca); takes --code-mem FILE and --code-history FILE
m5_rabk, ca, a1: unchanged, so that all agents run through one program."""
import collections, hashlib, json, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; V5F, SHA5, BASE, SHA0 = H / "v5_policy_v5.py", "7db1602843a23ac0", H / "v5_policy.py", "42a07a9a8d43bdce"
sys.path.insert(0, str(H / "rq"))
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if sys.argv.count(k) == 1 else ""


def take(k): v = arg(k); i = sys.argv.index(k); del sys.argv[i:i + 2]; return v


a, b = V5F.read_bytes(), BASE.read_bytes()
if hashlib.sha256(a).hexdigest()[:16] != SHA5 or hashlib.sha256(b).hexdigest()[:16] != SHA0: sys.exit("a frozen program has changed; nothing was run")
ARM = arg("--arm")
if ARM not in ("m5_rabk", "ca", "a1", "m6_tool", "ca_early") or arg("--split") not in ("dev", "train"): sys.exit("practice tasks only, agents a1, m5_rabk, ca, m6_tool, ca_early; nothing was run")
STOP = json.load(open(H.parent / "inputs/rq/ws18/plans/stop-tools.json"))["stop"]; HOOK = "        import policy_modules_code as MC_; MC_.install(self, world, globals())"


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({text.count(old)} places for {old[:60]!r}); nothing was run")
    return text.replace(old, new)


if ARM in ("m5_rabk", "m6_tool"):
    code, name, f = a.decode(), "v5_policy_v5", V5F
    if ARM == "m6_tool":
        sys.argv[sys.argv.index("--arm") + 1] = "m5_rabk"; start = "        super().initialize(world)"; nxt = '        if args.arm == "a1" and args.surface_note:'
        loads = '                parsed = json.loads(calls[ei.metadata["id"]]["function"]["arguments"])'      # a complete object followed by a stray bracket is read (gpt-oss, fault check of 28 December)
        add = f'import policy_modules_code as MC\nMC.setup("tool", MOD); SurfaceP = MC.surface(Surface5); runP = MC.runner(run5)\npatch({start!r} + chr(10) + {nxt!r}, {start!r} + chr(10) + {HOOK!r} + chr(10) + {nxt!r})\npatch({loads!r}, {loads.replace("json.loads(", "MC_.arguments(").replace("                parsed", "                import policy_modules_code as MC_; parsed")!r})\n\n\n'
        code = swap(code, "def on_outputs5(outputs, names, event):", add + "def on_outputs5(outputs, names, event):"); code = swap(code, '"V4_RUN": run5,', '"V4_RUN": runP,'); code = swap(code, "_FS.FixedSurface = Surface5", "_FS.FixedSurface = SurfaceP"); code = swap(code, '"V2_MOCK": mock5,', '"V2_MOCK": MC.mock,')
else:
    code, name, f = b.decode(), "v5_policy", BASE
    if ARM == "ca_early":
        import policy_modules_code as MC, policy_modules_v5 as M5, run_hooks
        mem, hist = json.load(open(take("--code-mem"))), json.load(open(take("--code-history")))
        if hist.get("source_split") not in (None, "train"): sys.exit("history may be built from the train split only; nothing was run")
        mods, _ = run_hooks.load_policy(); price = [float(x) for x in arg("--price").split(",")]; cfg = run_hooks.check_config(mods["config"].deployment_config(run_hooks.route_from_args(price, float(arg("--route-r")), 1.0, float(arg("--route-output-weight")), False), arg("--model"), mode="v0"))
        mod = M5.Modules5("ABK", stop=STOP); mod.reset(); MC.setup("code", mod, mem=mem, history=hist, exposure=mods["exposure"], params=cfg["exposure_params"], loo=True)
        sys.argv[sys.argv.index("--arm") + 1] = "ca"; old = "        CUR.update(declared=0)\n        lm = self.language_model\n"; code = swap(code, old, old.split("        lm")[0] + HOOK + "\n        lm" + old.split("        lm")[1]); name = "v5_policy with the early choice"
if __name__ == "__main__": exec(compile(code, str(f) if name == "v5_policy" else f"<{name}>", "exec"), {"__name__": "__main__", "__file__": str(f)})
