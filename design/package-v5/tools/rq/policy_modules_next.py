#!/usr/bin/env python3
"""Corrections for a next version (INT-T-227, AUTH-103). NOT a version: no harness arm uses this file. Versions 3 and 4 are frozen and not edited. Pure Python, no request, no grader.
  Refusing stop: a reading call is no longer refused when a changing call stands before it in the SAME step. Until now changes counted only once the step was over, so 'nothing has been changed since' could be wrong (ws18/OPEN-CAUSES-2026-12-26.md, section 2).
python3 -I tools/rq/policy_modules_next.py   runs the offline tests (those of versions 2 to 4 too)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import policy_modules_v2 as M2, policy_modules_v3 as M3, policy_modules_v4 as M4


class SameStep:
    """Goes in front of Modules3 or Modules4."""
    def reset(self): super().reset(); self.changing = False

    def repeat(self, name, args):
        login = name.endswith("__login")
        if "K" in self.on and not (login or name == M2.GATHER or M2.READS.search(name)): self.changing = True; return None      # it is about to run; whether it succeeds is not known yet, so reads after it may run
        if not self.changing or login: return super().repeat(name, args)
        kept, self.have = self.have, {}      # the step's end decides, as before, whether the older answers still hold
        try: return super().repeat(name, args)
        finally: self.have = kept

    def step(self, results, cut=False): self.changing = False; return super().step(results, cut)


class Next3(SameStep, M3.Modules3): pass
class Next4(SameStep, M4.Modules4): pass


def test():
    M4.test(); a = {"access_token": "T"}; R = lambda *x: [(n, n, {}, t, e) for n, t, e in x]
    for new, old in ((Next3, M3.Modules3), (Next4, M4.Modules4)):
        def start(c):
            m = c("ABK"); assert m.repeat("s__login", a) is None and m.repeat("s__show_cart", a) is None; m.step(R(("s__login", "ok", False), ("s__show_cart", "[1]", False))); return m
        m = start(old); m.repeat("s__add_x", {"i": 1}); assert m.repeat("s__show_cart", a).startswith(M3.NOT_RUN)      # the fault, still in the frozen versions
        m = start(new); assert m.repeat("s__show_cart", a).startswith(M3.NOT_RUN)                                     # nothing changed: refused as before
        m = start(new); assert m.repeat("s__add_x", {"i": 1}) is None and m.repeat("s__show_cart", a) is None and m.repeat("s__login", a).startswith(M3.NOT_RUN)      # change first: the look runs, a second login does not
        m.step(R(("s__add_x", "added", False), ("s__show_cart", "[1,2]", False))); assert m.repeat("s__show_cart", a) is None      # after a successful change everything may be read again, as before
        m = start(new); m.repeat("s__add_x", {"i": 1}); m.repeat("s__show_cart", a); m.step(R(("s__add_x", "Traceback", True), ("s__show_cart", "[1]", False))); assert m.repeat("s__show_cart", a).startswith(M3.NOT_RUN)      # the change failed: next step refuses again
        m = start(new); assert m.repeat("s__show_cart", a).startswith(M3.NOT_RUN) and m.repeat("s__add_x", {}) is None      # look BEFORE the change in the same step: refused, correctly
        m = start(new); m.repeat("s__add_x", {}); m.reset(); assert m.changing is False
    m = Next3("ABC"); assert m.repeat("s__add_x", {}) is None and m.changing is False and m.repeat("s__show_cart", a) is None      # K off: nothing changes
    print("corrected refusing stop: tests ok")


if __name__ == "__main__": test()
