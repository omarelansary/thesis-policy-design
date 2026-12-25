#!/usr/bin/env python3
"""WS12, after the tables: does a confirmed doubt tell wrong runs from right ones, and what did the check do in the runs it changed? Offline. Added after seeing the results (exploratory)."""
import json, pathlib, sys
from ws12_analyze import W
def main():
    for m in ("ds", "gl", "gp"):
        R = json.load(open(W / f"result-{m}.json")); T = sorted({k.split("/")[0] for k in R}); g = {}
        if m == "ds": print("K fields", {k: str(v)[:240] for k, v in next(v for k, v in R.items() if k.endswith("/K")).items()})
        for t in T:
            n, k = R[t + "/N"], R[t + "/K"]; c = [v for v in (k.get("verdicts") or []) if isinstance(v, dict) and v.get("verdict") == "confirmed"]; g.setdefault((k["was"], bool(c)), []).append((t, n["ok"], k["ok"], c, k.get("doubts") or []))
        print(f"\n=== {m}")
        for (was, c), L in sorted(g.items()): print(f"  was {was}, doubt confirmed {c}: {len(L)} runs | solved without check {sum(x[1] for x in L)}, with {sum(x[2] for x in L)}")
        for (was, c), L in sorted(g.items()):
            for t, n, k, cc, d in L:
                if n != k: print(f"   {t} was {was}: {'REPAIRED' if k else 'BROKEN'} | confirmed: " + (" || ".join(f"{(d[v['doubt']-1] if isinstance(v.get('doubt'), int) and 0 < v['doubt'] <= len(d) else '')[:170]} -> {str(v.get('grounds'))[:200]}" for v in cc) or "none"))
if __name__ == "__main__": main()
