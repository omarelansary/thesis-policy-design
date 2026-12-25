#!/usr/bin/env python3
"""WS15: version 3 on held-out part 1 against the stored December runs (rules: inputs/rq/ws15/PROTOCOL-2026-12-26.md). Written before any result of the run was looked at. Offline.
  ws15_analyze.py stored           read the stored default and v0 runs of all 417 tasks once, check them against the published counts, keep them in ws15/stored.json
  ws15_analyze.py grade MODEL      check the grades of the new runs, grade what is missing
  ws15_analyze.py table [partial]  tables; writes ws15/results.json (partial: prints only)"""
import collections, glob, json, os, re, sys
import ws10_analyze as Z, ws9_analyze as A, ws14_analyze as W14, net_benefit as NB
W = Z.PK / "inputs/rq/ws15"; RUNS = Z.PK / "inputs/pilot/local/runs-ws15"; OLD = Z.PK / "inputs/pilot/local/runs-rq-heldout"; V0 = {"ds": "pol_nocon", "gl": "pol", "gp": "pol"}; iv = W14.iv
LAB = {"a1": "default (Dec)", "v0": "v0 (Dec)", "v3": "v3 (now)"}


def stored():
    T = {}
    for m, v in V0.items():
        for arm, nm in (("a1", "a1"), (v, "v0")):
            for d in sorted(glob.glob(str(OLD / f"sc{m}-c1-{arm}-p1-c*"))):
                s, ev = Z.J(d + "/stats.json").get("tasks", {}), Z.J(d + "/evaluation.json").get("individual", {})
                if not s or not os.path.exists(d + "/trace/calls.jsonl"): continue
                tk = collections.defaultdict(collections.Counter)
                for r in map(json.loads, open(d + "/trace/calls.jsonl")):
                    if r["status"] == "ok": c = r["cached"] or 0; tk[r["task"]].update(new=r["prompt"] - c, cached=c, out=r["completion"], turns=1)
                for t, x in s.items():
                    if x.get("exception") == "Stop" or t not in ev: continue
                    k = tk[t]; T.setdefault(f"{m}/{t}", {})[nm] = {"ok": bool(ev[t].get("success")), "bill": k["new"] + .08 * k["cached"] + 4 * k["out"], "end": x.get("terminated"), "tag": os.path.basename(d), **{z: k[z] for z in ("new", "cached", "out", "turns")}}
    for m in V0:
        F = [a for k, a in T.items() if k.startswith(m + "/") and len(a) == 2]; print(W14.NAME[m], "both stored:", len(F), "| failed v0", sum(not a["v0"]["ok"] for a in F), "default", sum(not a["a1"]["ok"] for a in F), "| bill v0/default", round(sum(a["v0"]["bill"] for a in F) / sum(a["a1"]["bill"] for a in F), 3))
    json.dump(T, open(W / "stored.json", "w"))


def refusals(d, t):
    """Refused calls of a run: (tool, exact repeat of an earlier call?, was the earlier answer empty?)"""
    f = glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"); last = None
    for l in open(f[0]) if f else []: last = l
    if not last: return [], {}
    out, seen, pend, n = [], {}, {}, collections.Counter(); real = False
    for a in json.loads(last)["input"]["messages"]:
        c = str(a.get("content")); real = real or (a["role"] == "user" and "Real Task Instruction" in c)
        if not real: continue
        if a["role"] == "assistant": pend = {x["id"]: (x["function"]["name"], x["function"]["arguments"]) for x in a.get("tool_calls") or []}
        if a["role"] == "tool" and a.get("tool_call_id") in pend:
            name, ar = pend[a["tool_call_id"]]; k = (name, A_norm(ar))
            if c.startswith("Not run: "): out.append((name, k in seen, seen.get(k, "").strip() in ("[]", "{}", "", "null")))
            else: seen[k] = c
            s = re.search(r"status code is (\d+)", c); n["server error 5xx"] += bool(s and s[1][0] == "5"); n["timeout"] += bool(re.search(r"timed? ?out", c[:300], re.I) and "Traceback" in c[:200])
    return out, dict(n)


def A_norm(a):
    try: return json.dumps(json.loads(a or "{}"), sort_keys=True)
    except ValueError: return a


def table(part):
    T = json.load(open(W / "stored.json")); N, tw = Z.load(RUNS, W / "rescore.json"); P = json.load(open(W / "plans/heldout-part1.json"))["tasks"]; out = {}; print("new task runs finished twice:", tw)
    import ws14_loops as LO
    for m, nm in W14.NAME.items():
        F = {t: {**T.get(f"{m}/{t}", {}), "v3": N[m, t]["m3_rabk"]} for t in P if "m3_rabk" in N.get((m, t), {}) and N[m, t]["m3_rabk"]["ok"] is not None}; F = {t: a for t, a in F.items() if {"a1", "v0"} <= set(a)}; mem = json.load(open(W / f"plans/mem-{W14.FULL[m]}-part1.json"))
        print(f"\n== {nm}: tasks with all three versions {len(F)} of 141"); o = out[m] = {"tasks": len(F)}
        if not F: continue
        for g, S in {"all": F, "first tasks": {t: a for t, a in F.items() if t.endswith("_1")}, "later tasks": {t: a for t, a in F.items() if not t.endswith("_1")}, "with memory": {t: a for t, a in F.items() if t in mem}}.items():
            if len({Z.scen(t) for t in S}) < 3: continue
            print(f" [{g}: {len(S)}]"); q = o[g] = {}
            for a in ("a1", "v0", "v3"): r = [x[a] for x in S.values()]; q[a] = {"solved": sum(z["ok"] for z in r), "bill": round(sum(z["bill"] for z in r) / len(r)), "requests": round(sum(z["turns"] for z in r) / len(r), 1), "limit": sum(z["end"] != "completed_called" for z in r), "silent": sum(not z["ok"] and z["end"] == "completed_called" for z in r)}; print(f"   {LAB[a]:14s}", q[a])
            for x, y in (("v3", "a1"), ("v3", "v0"), ("v0", "a1")):
                c = q[f"{x}/{y}"] = Z.stat(S, x, y); print(f"   {x} against {LAB[y]:14s} bill {iv(c['bill'])} | typical {iv(c['typical'])} | solved {iv(c['solved_diff'])} won {c['won_lost'][0]} lost {c['won_lost'][1]}")
        for y in ("a1", "v0"): c = o[f"net_benefit v3/{y}"] = NB.curve(F, "v3", y); print(f"   NET BENEFIT v3 against {LAB[y]}: failed {c['failed']} silent {c['silent']} worth it {c['worth_it']} L {c['break_even']:.1f} | " + "  ".join(f"L{L}: {v:+.2f} [{lo:+.2f}, {hi:+.2f}]" for L, v, lo, hi, _ in c["curve"]))
        ref, err, loop = [], collections.Counter(), []
        for t, a in F.items():
            d = str(RUNS / a["v3"]["tag"]); r, n = refusals(d, t); err.update(n)
            if r: ref.append((t, len(r), "all exact repeats" if all(z[1] for z in r) else "NOT ALL EXACT", f"after an empty answer {sum(z[2] for z in r)}", "solved" if a["v3"]["ok"] else "failed", "v0 " + ("solved" if a["v0"]["ok"] else "failed")))
            for f in glob.glob(f"{d}/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl"): loop += [(t, *z) for z in LO.loops(f)]
        o.update(refusals=ref, server=dict(err), loops=loop); print("   refusals:", ref, "\n   server errors and timeouts:", dict(err), "\n   loops of 3 or more (tool, length, got out):", loop)
        for y in ("a1", "v0"): o[f"lost to {y}"] = L = sorted(t for t, a in F.items() if a[y]["ok"] and not a["v3"]["ok"]); print(f"   lost to {LAB[y]}:", L)
    return out


if __name__ == "__main__":
    c = sys.argv[1] if len(sys.argv) > 1 else ""
    if c == "stored": stored()
    elif c == "grade": A.W, A.RUNS, A.OUT = W, RUNS, W / "rescore.json"; A.grade(sys.argv[2])
    elif c == "table":
        part = "partial" in sys.argv
        for mt in W14.FULL.values(): assert part or (W / f"live/run-{mt}.log").read_text().rstrip().endswith("done"), f"{mt} is not finished"
        r = table(part)
        if not part: json.dump(r, open(W / "results.json", "w"), indent=1)
    else: sys.exit(__doc__)
