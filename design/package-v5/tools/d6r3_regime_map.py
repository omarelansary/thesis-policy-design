"""D6 round 3: a transparent analytic map of the tool-definition share of a session's bill, CHECKED against the logged FreeInference sessions (exploratory, descriptive; no hypothesis test).
Model (perfect-prefix cache, append-only): per session, definitions D tokens (first in the prefix), the rest of the first prompt S0, growth h tokens per request (tool results + assistant text appended), mean completion o, L requests.
  cost = w*(D+S0) + sum_{t=2..L} [ r*(D+S0+h*(t-2)) + w*h ] + 5*o*L ;  definitions cost = w*D + (L-1)*r*D ;  share = definitions cost / cost.
Check: for every logged session predict the share from ITS OWN parameters (D = median definition tokens, S0 = first prompt - D, h = (last prompt - first prompt)/(L-1), o = mean completion) and compare pooled predicted and measured shares by length bin (measured uses the provider's cached counts).
Then a calculator table over catalogue size D and session length L with FreeInference's median S0, h, o. stdlib only.
Run: python3 -I design/package-v5/tools/d6r3_regime_map.py SLIM1.jsonl [SLIM2.jsonl ...]"""
import statistics
import sys
import json

R, W = 0.1, 1.25
BINS = [(2, 15), (16, 60), (61, 10 ** 9)]


def model(D, S0, h, o, L, r=R, w=W):
    cost = w * (D + S0) + sum(r * (D + S0 + h * (t - 2)) + w * h for t in range(2, L + 1)) + 5 * o * L
    dcost = w * D + (L - 1) * r * D
    return cost, dcost


def main(files):
    rows = []
    for fn in files:
        for line in open(fn):
            s = json.loads(line)
            q = s["reqs"]
            if len(q) < 2 or any((x["p"] is None) for x in q):
                continue
            L = len(q)
            ds = [(x["rt"] or {}).get("tool_definitions") or 0 for x in q]
            D = statistics.median(ds)
            p1, pl = q[0]["p"], q[-1]["p"]
            h = max(0.0, (pl - p1) / (L - 1))
            o = statistics.mean((x["c"] or 0) for x in q)
            # measured
            mc = md = 0.0
            for x in q:
                ca = min(x["ca"] or 0, x["p"])
                mc += ca * R + (x["p"] - ca) * W + 5 * (x["c"] or 0)
                d = (x["rt"] or {}).get("tool_definitions") or 0
                dc = min(ca, d)
                md += dc * R + (d - dc) * W
            pc, pd = model(D, max(0, p1 - D), h, o, L)
            rows.append((L, mc, md, pc, pd, D, max(0, p1 - D), h, o))
    print(f"sessions with at least 2 requests: {len(rows)}")
    print("Fidelity of the closed form (pooled over sessions of each length): measured vs predicted bill, definitions cost and share (r=0.1, w=1.25)")
    for a, b in BINS:
        sub = [x for x in rows if a <= x[0] <= b]
        mc, md, pc, pd = (sum(x[i] for x in sub) for i in (1, 2, 3, 4))
        print(f"  {a}-{b if b < 10 ** 8 else 'inf'}: sessions {len(sub)}; bill predicted/measured {pc / mc:.2f}; definitions cost predicted/measured {pd / md:.2f}; share measured {md / mc:.3f}, predicted {pd / pc:.3f}")
    D0 = statistics.median(x[5] for x in rows)
    S0 = statistics.median(x[6] for x in rows)
    h = statistics.median(x[7] for x in rows)
    o = statistics.median(x[8] for x in rows)
    print(f"\nMedians of the logged sessions: definitions {D0:.0f} tokens, rest of the first prompt {S0:.0f}, growth {h:.0f} tokens per request, completion {o:.0f}")
    print("Calculator: definitions share of the bill (r=0.1, w=1.25) for catalogue size D and session length L, with those medians; the share is the cost of the definitions; an oracle policy can save at most the part of them that the session never needs")
    Ls = [5, 15, 30, 60, 120, 300]
    print("  D (tokens) \\ L: " + " ".join(f"{L:>7d}" for L in Ls))
    for D in (2000, 8000, 22000, 26000, 50000):
        print(f"  {D:>8d}       " + " ".join(f"{100 * model(D, S0, h, o, L)[1] / model(D, S0, h, o, L)[0]:6.1f}%" for L in Ls))
    print("  (a policy cannot save more than about 0.75 of the row's share, before the cost of loading a tool when needed; with a smaller hidden-catalogue stub of about 300 tokens the saving shrinks further)")
    print("Session length L at which the definitions share falls below 5% (not a policy break-even; the share only bounds what a policy can touch): " + ", ".join(f"D={D}: L={next((L for L in range(2, 3000) if model(D, S0, h, o, L)[1] / model(D, S0, h, o, L)[0] < 0.05), None)}" for D in (2000, 8000, 22000, 26000, 50000)))


if __name__ == "__main__":
    main(sys.argv[1:])
