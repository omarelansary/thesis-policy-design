#!/usr/bin/env python
"""v5_policy_ws27.py, unchanged, with a clock around the smarter search (AUTH-121). It writes one more event per ranking, "search_time": seconds of the embedding request with all its attempts, and seconds of the whole ranking. The agent sees no difference."""
import os, pathlib, sys
H = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(H / "rq"), str(H / "fixed_surface")]
import policy_modules_search as MS
now = lambda: os.times().elapsed      # AppWorld freezes the other clocks inside a task; steps of 0.01 s
_m, _r = MS.meaning, MS.Joined.rank; LAST = [0.0]


def meaning(q):
    t = now()
    try: return _m(q)
    finally: LAST[0] = now() - t


def rank(self, q):
    LAST[0] = 0.0; t = now(); o = _r(self, q); MS.S["event"]({"type": "search_time", "embedding_s": round(LAST[0], 3), "ranking_s": round(now() - t, 3)}); return o


MS.meaning, MS.Joined.rank = meaning, rank; f = H / "v5_policy_ws27.py"
if __name__ == "__main__": exec(compile(f.read_text(), str(f), "exec"), {"__name__": "__main__", "__file__": str(f)})
