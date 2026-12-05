"""D6 round 3 (exploratory, descriptive): size of a single tool definition, from requests where the exposed tool set changes by exactly ONE name between consecutive requests of a session (the change in definition tokens is that tool's size). Checks the equal-weight-per-name assumption behind the unused-definition ceiling (R3-R1): are tools that are never called bigger or smaller than called ones? Content-free (names are never printed). stdlib.
Run: python3 -I design/package-v5/tools/d6r3_fi_toolsize.py SLIM1.jsonl [...]"""
import json
import statistics
import sys


def main(files):
    added = []   # (size, called_later_in_session)
    removed = []
    per_name = []  # mean tokens per name overall
    n_sessions = n_changes = 0
    for fn in files:
        for line in open(fn):
            s = json.loads(line)
            q = s["reqs"]
            called = {t[0] for r in q for t in r["tc"] if t and t[0]}
            n_sessions += 1
            for a, b in zip(q, q[1:]):
                A, B = set(a["defs"]), set(b["defs"])
                da = (a["rt"] or {}).get("tool_definitions") or 0
                db = (b["rt"] or {}).get("tool_definitions") or 0
                if len(B - A) == 1 and not (A - B):
                    n_changes += 1
                    t = next(iter(B - A))
                    if db > da:
                        added.append((db - da, t in called))
                elif len(A - B) == 1 and not (B - A):
                    n_changes += 1
                    t = next(iter(A - B))
                    if da > db:
                        removed.append((da - db, t in called))
            if q and q[0]["defs"] and (q[0]["rt"] or {}).get("tool_definitions"):
                per_name.append(q[0]["rt"]["tool_definitions"] / len(q[0]["defs"]))
    def summ(x, lab):
        if not x:
            print(lab, "none"); return
        sz = sorted(v for v, _ in x)
        c = [v for v, k in x if k]; u = [v for v, k in x if not k]
        print(f"{lab}: n={len(x)}; size median {statistics.median(sz):.0f}, p25 {sz[len(sz) // 4]}, p75 {sz[3 * len(sz) // 4]}; called later n={len(c)} median {statistics.median(c) if c else float('nan'):.0f}; never called n={len(u)} median {statistics.median(u) if u else float('nan'):.0f}")
    print(f"sessions {n_sessions}; one-name set changes {n_changes}")
    summ(added, "tool added (size = increase in definition tokens)")
    summ(removed, "tool removed (size = decrease)")
    ps = sorted(per_name)
    print(f"mean definition tokens per exposed name at the first request of a session: median {statistics.median(ps):.0f}, p25 {ps[len(ps) // 4]:.0f}, p75 {ps[3 * len(ps) // 4]:.0f}")


if __name__ == "__main__":
    main(sys.argv[1:])
