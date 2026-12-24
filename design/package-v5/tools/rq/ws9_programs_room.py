#!/usr/bin/env python3
"""Module D (programs for repeated tasks): how much could it save, and do repeats really follow the same steps? Recorded v0 runs, no request.
  python3 -I tools/rq/ws9_programs_room.py > inputs/rq/ws9/programs-room.txt
Source = session _1 of a scenario, returning = its sessions _2 and _3. Program run assumed = first agent request + 2 more requests with a small result (run the program, finish) at the task's own first-request size; no prediction request.
Building = one request that reads the source session's transcript (its last prompt, uncached) and writes 1,500 tokens."""
import pathlib
F = pathlib.Path(__file__).resolve().parent / "ws8_deep.py"; __file__ = str(F); exec(F.read_text().split("\nif __name__")[0])
import re
def seq(x, t):
    f = glob.glob(str(RUNS / x["tag"] / f"experiments/outputs/*/tasks/{t}/logs/environment_io.md"))
    if not f: return None
    raw = open(f[0], errors="replace").read(); C = [m[1] for m in re.finditer(r"(?m)^print\((\w+__\w+)\(\*\*", raw)]
    return [c for i, c in enumerate(C) if (i == 0 or C[i - 1] != c)]
CH = re.compile(r"__(show|search|login|get|complete)")
for m in NAME:
    V = R[m, "pol_nocon", "t"]; Q = tasks(m, "pol_nocon", "s"); by = {t.split("_")[0]: t for t in Q}; ceil = []; same = []; rd = []; build = []; B = P = 0; ok = 0
    for t, x in V.items():
        s = by.get(t.split("_")[0])
        if not s: continue
        A = [r for r in x["L"] if r["n_tools"]]; first = A[0]["prompt"] - .92 * (A[0]["cached"] or 0) + 4 * A[0]["completion"]; later = 2 * (.08 * A[0]["prompt"] + 400 + 4 * 150); p = first + later; B += x["bill"]; P += min(p, x["bill"]); ceil.append(p / x["bill"])
        a, b = seq(Q[s], s), seq(x, t)
        if a and b:
            ca, cb = {c for c in a if not CH.search(c)}, {c for c in b if not CH.search(c)}; ra, rb = set(a), set(b)
            same.append(ca == cb); rd.append(len(ra & rb) / len(ra | rb))
        ok += Q[s]["ok"]; L = [r for r in Q[s]["L"] if r["n_tools"]]; build.append((L[-1]["prompt"] + 6000, x["bill"] - p))
    n = len(ceil); pay = [b / max(1, g) for b, g in build]
    print(f"{NAME[m]}: returning tasks {n}, source session solved for {ok}; program run would cost {P/B:.2f} of v0's total bill (typical task {S.median(ceil):.2f})")
    print(f"   repeat uses exactly the same changing tools as the source: {sum(same)}/{len(same)}; overlap of all tools, median {S.median(rd):.2f}")
    print(f"   building costs {S.median(b for b, _ in build)/1000:.0f}k (median) and is paid back after {S.median(pay):.1f} successful reuses (median), {sorted(pay)[int(.9*n)]:.1f} (one in ten needs more)")
