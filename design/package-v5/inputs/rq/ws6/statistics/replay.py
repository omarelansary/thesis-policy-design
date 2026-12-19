"""Development-to-held-out check of the execution control: replay of the guard-safe rules that can be evaluated from request rows
(max_steps 44, budget 600k reference bill, 4 text-only requests; the 20 all-error-requests rule needs per-call error flags and is NOT replayed) on the held-out
DeepSeek runs of a1 and H (pol_nocon), compared with the development replay figure (ws1: 14.2% of the whole bill in sample, 14.8% [2.6, 27.1] out of fold, 0 of 660 successes lost)
and with the realised pol / H bill ratio. Also decomposes realised pol vs H into policy-stopped tasks and the rest. Output replay.json. python3 -I replay.py"""
import sys, os, json, collections, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import s_lib as L

rows, d = L.load()
calls = collections.defaultdict(list)
for l in open(os.path.join(os.path.dirname(L.DATA), "calls.jsonl")):
    r = json.loads(l)
    if r["model"] == "deepseek" and r["arm"] in ("a1", "pol_nocon", "pol") and r["status"] == "ok":
        calls[(r["arm"], r["task"])].append(r)
R, W = 0.08, 4.0
rb = lambda c: (c["prompt"] - c["cached"]) + R * c["cached"] + W * c["completion"]


def replay(arm, count_pred):
    out = []
    for t, tp in d[("deepseek", arm)].items():
        cs = sorted(calls[(arm, t)], key=lambda c: c["i"])
        if not cs:
            continue
        has_pred = cs[0]["n_tools"] == 0
        tot = sum(rb(c) for c in cs); cum = 0.0; notool = 0; stop = None
        for k, c in enumerate(cs):
            made = k if (count_pred or not has_pred) else max(0, k - 1)
            if k >= 1:
                if made >= 44 or cum >= 600000 or notool >= 4:
                    stop = k
                    break
            cum += rb(c)
            if c["n_tool_calls"] == 0:
                notool += 1
        saved = sum(rb(c) for c in cs[stop:]) if stop is not None else 0.0
        out.append((tp["scen"], t, tot, saved, stop is not None, bool(tp["success"])))
    return out


res = {}
for arm, cp in (("a1", True), ("pol_nocon", True), ("pol_nocon", False)):
    o = replay(arm, cp)
    tot = sum(x[2] for x in o); sv = sum(x[3] for x in o)
    stopped = [x for x in o if x[4]]
    lost = sum(1 for x in stopped if x[5])
    by = collections.defaultdict(lambda: [0.0, 0.0])
    for x in o:
        by[x[0]][0] += x[2]; by[x[0]][1] += x[3]
    keys = sorted(by); rnd = random.Random(2); bs = []
    for _ in range(2000):
        ch = [keys[rnd.randrange(len(keys))] for _ in keys]
        bs.append(sum(by[k][1] for k in ch) / sum(by[k][0] for k in ch))
    bs.sort()
    name = "a1" if arm == "a1" else f"pol_nocon (predictor call counted as a request: {cp})"
    res[name] = {"task_passes": len(o), "stopped": len(stopped), "successes_lost_if_stopped": lost, "stopped_that_failed": len(stopped) - lost,
                 "bill_saved_share": round(sv / tot, 4), "ci95": [round(L.pct(bs, .025), 4), round(L.pct(bs, .975), 4)]}
P, H = d[("deepseek", "pol")], d[("deepseek", "pol_nocon")]
keys = sorted(set(P) & set(H))
stp = [k for k in keys if P[k]["klass"] == "policy_stop"]; oth = [k for k in keys if P[k]["klass"] != "policy_stop"]
f = lambda ks, A: sum(A[k]["bill"] for k in ks)
res["realised_pol_vs_H"] = {"matched": len(keys), "policy_stopped_tasks": len(stp),
                            "stopped: bill pol / bill H": round(f(stp, P) / f(stp, H), 4), "stopped: share of H total bill": round(f(stp, H) / f(keys, H), 4),
                            "stopped: H successes, pol successes": [sum(int(H[k]["success"]) for k in stp), sum(int(P[k]["success"]) for k in stp)],
                            "stopped: H capped": sum(1 for k in stp if H[k]["klass"] == "capped"),
                            "others: bill pol / bill H": round(f(oth, P) / f(oth, H), 4), "others: n": len(oth),
                            "total: bill pol / bill H": round(f(keys, P) / f(keys, H), 4),
                            "bill change from stopped tasks, points of H total": round((f(stp, P) - f(stp, H)) / f(keys, H), 4),
                            "bill change from other tasks, points of H total": round((f(oth, P) - f(oth, H)) / f(keys, H), 4)}
A1 = d[("deepseek", "a1")]
keys = sorted(set(P) & set(A1))
stp = [k for k in keys if P[k]["klass"] == "policy_stop"]
res["realised_pol_vs_a1_on_stopped"] = {"stopped": len(stp), "A1 success on them": sum(int(A1[k]["success"]) for k in stp),
                                         "A1 capped on them": sum(1 for k in stp if A1[k]["klass"] == "capped"),
                                         "pol success on them": sum(int(P[k]["success"]) for k in stp)}
json.dump(res, open(os.path.join(L.HERE, "replay.json"), "w"), indent=1)
print(json.dumps(res, indent=1))
