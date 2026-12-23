#!/usr/bin/env python3
"""WS8 amendment 2: wrong remembered list without text (m8w*), against the base and the remembered list; break-even recurrence of the switch. Offline.  python3 -I tools/rq/ws8_wronglist.py [B]"""
import contextlib, io, json, pathlib, sys
HERE = pathlib.Path(__file__).resolve(); B0 = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
src = open(HERE.parent / "ws8_analyze.py").read().replace("__file__", repr(str(HERE.parent / "ws8_analyze.py"))).split("\nres = {}")[0]; sys.argv = ["x", str(B0)]; exec(src)
HIT, FALSE = .902, .011; OUT = {}
for m, name in (("ds", "DeepSeek"), ("gl", "GLM")):
    b, good, bad, badt = (load(m, a, k) for a, k in (("pol_nocon", "t"), ("pol_mtool", "t"), ("pol_mwrong", "w"), ("pol_mwrong", "t")))
    if len(bad) < 6: continue
    r = {}
    for lab, A in (("right list", good), ("wrong list", bad), ("wrong list + text", badt)):
        T = sorted(set(A) & set(b)); r[lab] = {"n": len(T), "bill": boot(A, b, T, ratio("bill"))[:3], "success_pp": boot(A, b, T, diff)[:3], "solved": sum(A[t]["ok"] for t in T), "base_solved": sum(b[t]["ok"] for t in T), "searches": sum(A[t]["search"] for t in T) / len(T)}
        c = lambda D: sum(D[t]["cached"] for t in T) / sum(D[t]["prompt"] for t in T); c0 = c(b); eq = lambda D: sum(D[t]["prompt"] * (1 - .92 * c0) + 4 * D[t]["out"] for t in T); r[lab].update(cache_rate=round(c(A), 3), base_cache_rate=round(c0, 3), bill_at_base_cache_rate=round(eq(A) / eq(b), 3))      # runs of different days: amendment 3
        z = r[lab]; print(f"{name:9s} {lab:18s} n {z['n']:3d} bill {z['bill'][0]:.3f} [{z['bill'][1]:.3f}, {z['bill'][2]:.3f}]  success {z['success_pp'][0]:+.1f} [{z['success_pp'][1]:+.1f}, {z['success_pp'][2]:+.1f}]  solved {z['solved']} vs {z['base_solved']}  searches {z['searches']:.2f}  cache {z['cache_rate']} vs {z['base_cache_rate']}, bill at equal cache rate {z['bill_at_base_cache_rate']}")
    def star(g, h): return None if g <= 0 else max(0., FALSE * h / (FALSE * h + HIT * g)) if h > 0 else 0.
    p = star(1 - r["right list"]["bill"][0], r["wrong list"]["bill"][0] - 1); w = star(1 - r["right list"]["bill"][2], r["wrong list"]["bill"][2] - 1)
    r["break_even_recurrence"] = {"point": p, "unfavourable_ends": w}; print(f"{name}: the shortcut saves on average if returning tasks are more than {p if p is None else round(100*p,2)}% (unfavourable ends of both intervals: {w if w is None else round(100*w,2)}%)"); OUT[name] = r
json.dump(OUT, open(W8 / "offline/wronglist.json", "w"), indent=1)
