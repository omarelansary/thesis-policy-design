#!/usr/bin/env python3
"""WS36: how often is a program sent through the wrong door (tools__call or a wrong name instead of tools__program) and answered with "unknown tool"? All stored practice runs of version 6 and v5 + programs, offline."""
import collections, glob, json, os, re
from multiprocessing import get_context
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"; BAD = "unknown tool 'tools__program'"
def one(a):
    arm, d = a; out = []
    if not os.path.exists(d + "/evaluation.json"): return out
    ev = json.load(open(d + "/evaluation.json"))["individual"]
    for t, e in ev.items():
        f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/environment_io.md")
        if not f: continue
        P = re.split(r"(?m)^### Environment Interaction \d+", open(f[0], errors="replace").read())[1:]; w = [i for i, p in enumerate(P) if BAD in p.split("```")[1]] if P else []; prog = [i for i, p in enumerate(P) if "# program" in p[:200]]
        out.append((re.search(r"/sc(\w\w)-", d).group(1), arm, t, bool(e["success"]), len(w), bool(w) and any(i > w[-1] for i in prog), len(P)))
    return out
if __name__ == "__main__":
    J = [(a, d) for r, a in (("runs-ws31", "m7_step"), ("runs-ws33", "m7_step"), ("runs-ws36", "m7_word"), ("runs-ws24", "m6_tool"), ("runs-ws32", "m6_tool")) for d in glob.glob(f"{L}{r}/sc*-{a}-p1*")]
    with get_context("fork").Pool(3) as p: R = [x for o in p.imap_unordered(one, J, 4) for x in o]
    G = collections.defaultdict(list); [G[r[1], r[0]].append(r) for r in R]
    for k, v in sorted(G.items()):
        w = [r for r in v if r[4]]; s = lambda z: f"{sum(r[3] for r in z)} of {len(z)}"
        print(k, "runs", len(v), "solved", s(v), "| wrong door", len(w), "solved", s(w), "| of these a program ran afterwards", s([r for r in w if r[5]]), "| none afterwards", s([r for r in w if not r[5]]), "mean steps", round(sum(r[6] for r in w) / max(1, len(w)), 1), "others", round(sum(r[6] for r in v if not r[4]) / max(1, len(v) - len(w)), 1))
