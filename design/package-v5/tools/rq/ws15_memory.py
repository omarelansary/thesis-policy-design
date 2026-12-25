#!/usr/bin/env python3
"""WS15: version 3's memory for held-out part 1, by the rule of ws8_memory.build: the tools that worked in the stored v0 session of the first task of a kind (_1), if that session ended by its own completion. No grade, task text or ground truth is read; offline.
For DeepSeek v0 is the arm pol_nocon, for GLM and gpt-oss the arm pol (there exposure only, the same program)."""
import collections, glob, json, os, pathlib, re, sys
PK = pathlib.Path(__file__).resolve().parents[2]; RUNS = PK / "inputs/pilot/local/runs-rq-heldout"; OUT = PK / "inputs/rq/ws15/plans"; V0 = {"dsflash": ("ds", "pol_nocon"), "glmflash": ("gl", "pol"), "gptoss": ("gp", "pol")}
import ws8_memory as M8


def tools(d, t):
    seen = []
    for _, n, _, bad, _ in M8.trace(d, t):
        if not bad and not M8.core(n) and n not in seen: seen.append(n)
    return seen


if __name__ == "__main__":
    P = json.load(open(OUT / "heldout-part1.json"))["tasks"]; first = [t for t in P if t.endswith("_1")]
    for mt, (m, arm) in V0.items():
        src = collections.defaultdict(list)
        for d in sorted(glob.glob(str(RUNS / f"sc{m}-c1-{arm}-p1-c*"))):
            if not re.search(rf"-{arm}-p1-c\d+", d) or not os.path.exists(d + "/stats.json"): continue
            for t, r in json.load(open(d + "/stats.json"))["tasks"].items():
                if t in first and r.get("exception") != "Stop": src[t].append((d, r))
        twice = [t for t in src if len(src[t]) > 1]; mem = {}
        for t in first:
            if not src[t] or src[t][-1][1]["terminated"] != "completed_called": continue
            L = tools(src[t][-1][0], t)
            if L: mem.update({t[:-1] + v: {"tools": L, "source": t} for v in "23"})
        f = OUT / f"mem-{mt}-part1.json"; f.write_text(json.dumps(mem, indent=1)); print(mt, "first tasks with a stored v0 session", len([t for t in first if src[t]]), "of", len(first), "| found twice", len(twice), "| later tasks with memory", len(mem), "of", 2 * len(first), "| mean tools", round(sum(len(x["tools"]) for x in mem.values()) / max(1, len(mem)), 1))
