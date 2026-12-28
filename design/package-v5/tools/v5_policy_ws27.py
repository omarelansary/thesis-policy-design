#!/usr/bin/env python
"""Loader for the agents with the smarter search (WS27; AUTH-120). Nothing older is edited; the loader of WS25 checks everything underneath by its hash.
a1_strong  the search agent with the order of policy_modules_search.py and ten short lines (recorded as a1; the run folder's name says a1_strong)
m6_join    the policy with a program tool, same order inside its own search (recorded as m5_rabk). m5_join  version 5, the same.
Every other agent of the second test goes through unchanged, so that a further model can use one loader."""
import hashlib, os, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H / "rq")); ARM = sys.argv[sys.argv.index("--arm") + 1] if sys.argv.count("--arm") == 1 else ""


def swap(text, old, new):
    if text.count(old) != 1: sys.exit(f"the loader does not fit ({text.count(old)} places for {old[:60]!r}); nothing was run")
    return text.replace(old, new)


def take(name, h):
    b = (H / name).read_bytes()
    if hashlib.sha256(b).hexdigest()[:16] != h: sys.exit("a frozen program has changed; nothing was run")
    return b.decode()


NEW = {"a1_strong": "a1", "m5_join": "m5_rabk", "m6_join": "m6_tool"}; SPLIT = sys.argv[sys.argv.index("--split") + 1]; f, ENV = "v5_policy_ws25.py", {}
if ARM in NEW:
    import policy_modules_search as MS
    k, u = os.environ.get("SCADS_API_KEY", ""), os.environ.get("SCADS_BASE_URL", ""); MS.setup(MS.client(u, k) if k and u and "--mock" not in sys.argv else None); del k, u; sys.argv[sys.argv.index("--arm") + 1] = NEW[ARM]; ev = "MS_.S['event'] = lambda r: event({'task': CUR['task'], **r}); "
    if ARM == "a1_strong":
        fit = lambda t: swap(t, "self.surface = FS.FixedSurface(cleaned, core + seeds, None, k=args.k, search_name=SEARCH, call_name=CALL)", "import policy_modules_search as MS_, policy_modules_v4 as M4_, policy_modules_v5 as M5_; " + ev + "self.surface = MS_.search_surface(FS.FixedSurface, M4_, M5_)(cleaned, core + seeds, None, k=args.k, search_name=SEARCH, call_name=CALL)")
        a, b = 'code, name, f = b.decode(), "v5_policy", BASE', 'code, name, f = FIT(b.decode()), "v5_policy", BASE'
    else:
        fit = lambda t: swap(t, "self.every = type(self.ranker)(D)", "import policy_modules_search as MS_; " + ev.replace("event(", "G['event'](").replace("CUR[", "G['CUR'][") + "self.every = MS_.Joined(D)")
        a, b = ("code, name, f = swap(a.decode(), ", "code, name, f = swap(FIT(a.decode()), ") if ARM == "m6_join" else ("code = a.decode(); old", "code = FIT(a.decode()); old")
    if SPLIT in ("dev", "train"):      # practice tasks: the loader of WS24 itself
        f = "v5_policy_code.py"; ENV = {"FIT": fit}; a, b = (a, b) if ARM == "a1_strong" else ('code, name, f = a.decode(), "v5_policy_v5", V5F', 'code, name, f = FIT(a.decode()), "v5_policy_v5", V5F'); code = swap(take(f, "dec150c502662fad"), a, b)
    else:
        end = '{"__name__": "__main__", "__file__": str(H / f)})'; code = take(f, "4362f87a19e0e93b"); code = swap(code, end, end[:-2] + ', "FIT": FIT})'); code = swap(code, 'exec(compile(code, str(H / f), "exec")', 'exec(compile(HOOK(code), str(H / f), "exec")'); ENV = {"FIT": fit, "HOOK": lambda t: swap(t, a, b)}
else: code = take(f, "4362f87a19e0e93b")
if __name__ == "__main__": exec(compile(code, str(H / f), "exec"), {"__name__": "__main__", "__file__": str(H / f), **ENV})
