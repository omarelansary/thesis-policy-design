#!/usr/bin/env python3
"""WS14 follow-up: does refusing an exact repeat end a loop sooner than answering it? Reads stored message logs of WS10, WS13 and WS14; offline.
A loop = the agent makes the same single login or reading call at least 3 times in a row (text-only steps in between do not end it). Reports length and whether the agent got out before the step limit."""
import collections, glob, json, os, sys
import ws9_analyze as A
P = A.PK / "inputs/pilot/local"; K = {"m3_abk", "m3_vbk", "m3_rabk"}; C = {"m2_abc", "m2_rabc", "m3_vbc"}


def norm(a):
    try: return json.dumps(json.loads(a or "{}"), sort_keys=True)
    except ValueError: return a


def loops(f):
    last = None
    for l in open(f): last = l
    if not last: return []
    out = []; cur = None; n = 0; real = False
    for a in json.loads(last)["input"]["messages"]:
        c = a.get("content"); real = real or (a["role"] == "user" and "Real Task Instruction" in str(c))
        if not real or a["role"] != "assistant" or not a.get("tool_calls"): continue
        k = [(t["function"]["name"], norm(t["function"]["arguments"])) for t in a["tool_calls"]]; k = k[0] if len(set(k)) == 1 else None
        if k and k == cur: n += 1
        else:
            if cur and n >= 3: out.append((cur[0], n, True))
            cur, n = k, 1
    if cur and n >= 3: out.append((cur[0], n, False))
    return out


if __name__ == "__main__":
    R = collections.defaultdict(list); N = collections.Counter()
    for ws in ("runs-ws10", "runs-ws13", "runs-ws14"):
        for d in sorted(glob.glob(str(P / ws / "sc*"))):
            b = os.path.basename(d); m, arm = b[2:4], b.split("-")[2]; g = "refusing (K)" if arm in K else "reminder only (C)" if arm in C else "neither" if arm != "a1" else None
            if not g or not os.path.exists(d + "/stats.json"): continue
            ev = json.load(open(d + "/evaluation.json")).get("individual", {}) if os.path.exists(d + "/evaluation.json") else {}
            for t, s in json.load(open(d + "/stats.json")).get("tasks", {}).items():
                if s.get("exception") == "Stop": continue
                N[m, g] += 1
                for f in glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"):
                    for name, n, esc in loops(f): R[m, g].append((ws[5:], arm, t, name, n, "got out" if esc else "stuck to the end", "solved" if ev.get(t, {}).get("success") else "failed"))
    for k in sorted(N):
        r = R[k]; print(k, "runs", N[k], "| runs with a loop", len({x[:3] for x in r}), "| got out", sum(x[5] == "got out" for x in r), "of", len(r), "| lengths", sorted(x[4] for x in r)); [print("    ", *x) for x in r]
