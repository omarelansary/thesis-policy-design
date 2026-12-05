"""D6 round 3 (exploratory, descriptive): how large and how expensive is the FIRST call of a Copilot session? A first call with a large prompt and little cache is a session that starts from a carried history (a resumed, forked or continued session), the situation a resume summary addresses.
Run: python3 -I design/package-v5/tools/d6r3_cp_firstcall.py DAYDIR [DAYDIR ...]. stdlib; aggregates only. Bill proxy as in d6r3_cp_analyze.py at (r, w) = (0.1, 1.25), output x5."""
import collections
import glob
import gzip
import json
import statistics
import sys

R, W = 0.1, 1.25
BINS = [(0, 5000), (5000, 20000), (20000, 50000), (50000, 10 ** 9)]


def cost(c):
    t = c["tokens"]
    p, ca, co = t.get("prompt") or 0, min(t.get("cached") or 0, t.get("prompt") or 0), t.get("completion") or 0
    return ca * R + (p - ca) * W + 5 * co


def main(dirs):
    agg = {b: [0, 0.0, 0.0, 0.0, 0] for b in BINS}  # sessions, first-call cost, session cost, first-call fresh tokens, sessions with cached==0
    n = 0
    for d in dirs:
        for fn in sorted(glob.glob(d + "/shard-*.jsonl.gz")):
            for line in gzip.open(fn, "rt"):
                s = json.loads(line)
                calls = sorted((cc for t in s["turns"] for cc in t["llm_calls"]), key=lambda x: x["timestamp"])
                if not calls:
                    continue
                n += 1
                p1 = calls[0]["tokens"].get("prompt") or 0
                b = next(b for b in BINS if b[0] <= p1 < b[1])
                a = agg[b]
                a[0] += 1
                a[1] += cost(calls[0])
                a[2] += sum(cost(c) for c in calls)
                a[3] += p1 - min(calls[0]["tokens"].get("cached") or 0, p1)
                a[4] += 1 if (calls[0]["tokens"].get("cached") or 0) == 0 else 0
    tot = sum(a[2] for a in agg.values())
    print(f"sessions {n}; first-call prompt size bins (tokens): sessions share | share of ALL sessions' bill held by these sessions | first call's share of these sessions' own bill | share of these sessions whose first call had zero cached tokens")
    for b, a in agg.items():
        if a[0]:
            print(f"  {b[0]}-{b[1] if b[1] < 10 ** 8 else 'inf'}: {a[0] / n:.3f} | {a[2] / tot:.3f} | {a[1] / a[2]:.3f} | {a[4] / a[0]:.3f}")
    big = agg[BINS[2]], agg[BINS[3]]
    fc = sum(x[1] for x in big)
    print(f"first calls of sessions that start with 20,000 or more prompt tokens: {fc / tot:.3f} of the whole bill (the cost a carried history makes at the first call); of that, fresh (uncached) tokens x w: {sum(x[3] for x in big) * W / tot:.3f} of the whole bill")


if __name__ == "__main__":
    main(sys.argv[1:])
