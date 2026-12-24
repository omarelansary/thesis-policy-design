#!/usr/bin/env python3
"""WS8 deep analysis of the stored train/dev runs (offline, no model request): where the bill, the turns and the time go, how repeatable they are, how tasks fail.
  python3 -I tools/rq/ws8_deep.py            prints the tables, writes inputs/rq/ws8/offline/deep.json
v0 = pol_nocon (Predict, Search); v1 = pol_full (Recall, Predict, Search, Check). t = 92-task test (22-23 Dec), c = compact run (23-24 Dec), s = source sessions."""
import collections, glob, json, math, pathlib, random, statistics as S, sys
HERE = pathlib.Path(__file__).resolve().parent; P = HERE / "ws8_analyze.py"
sys.argv = ["x", "2000"]; exec(P.read_text().replace("__file__", repr(str(P))).split("\nres = {}")[0])
NAME = {"ds": "DeepSeek", "gp": "gpt-oss", "gl": "GLM"}; OUT = {}
SETUP = ("supervisor__show_profile", "supervisor__show_account_passwords", "supervisor__show_active_task", "supervisor__show_addresses", "supervisor__show_payment_cards")


def kind(r):
    c = r["tool_calls"] or []
    if r["n_tools"] == 0: return "predictor"
    if r["finish_reason"] == "length": return "cut answer"
    if not c: return "text only"
    if any("tools__search" in x for x in c): return "search"
    if "supervisor__complete_task" in c: return "finish"
    if all(x in SETUP or x.endswith("__login") for x in c): return "login/setup"
    return "work"


def tasks(m, arm, lab):
    D = load(m, arm, lab); C = {}
    for t, x in D.items():
        if x["tag"] not in C:
            d = RUNS / x["tag"]; g = collections.defaultdict(list)
            for l in open(d / "trace/calls.jsonl"):
                r = json.loads(l)
                if r["status"] == "ok": g[r["task"]].append(r)
            e = collections.defaultdict(lambda: [0, 0, 0])
            for l in open(d / "events.jsonl"):
                r = json.loads(l)
                if r["type"] == "result": e[r["task"]][0] += 1; e[r["task"]][1] += bool(r["error"]); e[r["task"]][2] += r["chars"]
            C[x["tag"]] = (g, json.load(open(d / "stats.json"))["tasks"], e)
        g, st, e = C[x["tag"]]; s = st[t]; L = [r for r in g[t]]
        x.update(L=L, sec=s["seconds"], model_s=sum(r["latency_s"] or 0 for r in L), exc=s.get("exception"), calls=e[t][0], err=e[t][1], chars=e[t][2], needed=s.get("needed_names") or [], seeds=s.get("seeds") or [], called=s.get("called_names") or [])
        x["parts"] = {"new input": sum(r["prompt"] - (r["cached"] or 0) for r in L), "cached input": sum(.08 * (r["cached"] or 0) for r in L), "output": sum(4 * r["completion"] for r in L)}
        x["kinds"] = collections.Counter(); x["kreq"] = collections.Counter()
        for r in L: x["kinds"][kind(r)] += r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]; x["kreq"][kind(r)] += 1
    return D


R = {(m, a, l): tasks(m, a, l) for m in NAME for a, l in [("pol_nocon", "t"), ("pol_mtool", "t"), ("pol_mproc", "t"), ("pol_mnote", "t"), ("pol_mwrong", "t")] + ([("pol_nocon", "c"), ("pol_full", "c"), ("pol_mwrong", "c"), ("pol_mwchk", "c")] if m != "gp" else [])}
n1 = lambda x: round(x, 1)


def table1():
    print("\n### 1. per task: bill, turns, tool calls, time, errors; where the bill goes")
    for (m, a, l), D in R.items():
        n = len(D); b = sum(x["bill"] for x in D.values()); p = collections.Counter(); k = collections.Counter(); kr = collections.Counter()
        for x in D.values(): p.update(x["parts"]); k.update(x["kinds"]); kr.update(x["kreq"])
        med = S.median(x["bill"] for x in D.values()); top = sorted((x["bill"] for x in D.values()), reverse=True)
        o = OUT[f"{m}/{a}/{l}"] = {"n": n, "solved": sum(x["ok"] for x in D.values()), "bill": round(b / n), "median": round(med), "turns": n1(sum(x["req"] for x in D.values()) / n), "tool_calls": n1(sum(x["calls"] for x in D.values()) / n), "error_share": round(sum(x["err"] for x in D.values()) / max(1, sum(x["calls"] for x in D.values())), 3), "minutes": n1(sum(x["sec"] for x in D.values()) / n / 60), "model_minutes": round(sum(x["model_s"] for x in D.values()) / n / 60, 2),
             "top10pct_share": round(sum(top[:max(1, round(n * .1))]) / b, 2), "failed_bill_share": round(sum(x["bill"] for x in D.values() if not x["ok"]) / b, 2), "parts": {q: round(v / b, 3) for q, v in p.items()}, "kinds": {q: round(v / b, 3) for q, v in k.most_common()}, "turns_by_kind": {q: round(v / n, 2) for q, v in kr.most_common()}}
        print(f"{m} {a:10s} {l} n{n:3d} ok{o['solved']:3d} bill {o['bill']:7d} med {o['median']:6d} turns {o['turns']:5.1f} calls {o['tool_calls']:6.1f} err {o['error_share']:.2f} min {o['minutes']:4.1f} (model {o['model_minutes']:.2f}) top10% {o['top10pct_share']:.2f} failed {o['failed_bill_share']:.2f} | in/cache/out {'/'.join(str(round(100*v)) for v in o['parts'].values())} | " + " ".join(f"{q} {100*v:.0f}%({o['turns_by_kind'][q]})" for q, v in o["kinds"].items()))


def table2():
    print("\n### 2. how repeatable is one task? the same version run twice on the same tasks")
    rng = random.Random(1)
    for m, a, b, lab in [("ds", ("pol_nocon", "t"), ("pol_nocon", "c"), "v0 twice"), ("gl", ("pol_nocon", "t"), ("pol_nocon", "c"), "v0 twice"), ("ds", ("pol_nocon", "c"), ("pol_full", "c"), "v0 against v1"), ("gl", ("pol_nocon", "c"), ("pol_full", "c"), "v0 against v1")]:
        X, Y = R[(m,) + a], R[(m,) + b]; T = sorted(set(X) & set(Y)); lr = [math.log(Y[t]["bill"] / X[t]["bill"]) for t in T]; r = boot(Y, X, T, ratio("bill")); q = sorted(math.exp(abs(v)) for v in lr)
        sd = S.pstdev([(Y[t]["bill"] - X[t]["bill"]) / S.mean(X[u]["bill"] for u in T) for t in T]); f = lambda e: math.ceil((2.8 * sd / e) ** 2)
        OUT[f"repeat/{m}/{lab}"] = {"n": len(T), "ratio": r[:3], "median_factor": q[len(q) // 2], "p90_factor": q[int(.9 * len(q))], "flips": sum(X[t]["ok"] != Y[t]["ok"] for t in T), "sd_rel": sd, "tasks_for_10pct": f(.1), "tasks_for_5pct": f(.05)}
        print(NAME[m], lab, "n", len(T), "ratio %.3f [%.3f, %.3f]" % r[:3], "| typical factor between the two runs of a task %.2f, one in ten above %.2f" % (q[len(q) // 2], q[int(.9 * len(q))]), "| outcome differs in", sum(X[t]["ok"] != Y[t]["ok"] for t in T), "| sd of difference / mean bill %.2f" % sd, "-> tasks needed (80%% power) for 10%%: %d, 5%%: %d" % (f(.1), f(.05)))


def table3():
    print("\n### 3. failures: stable or by chance; how they end")
    for m in NAME:
        V = {k: v for k, v in R.items() if k[0] == m and k[1] != "pol_mwrong" and k[1] != "pol_mwchk"}; T = collections.defaultdict(list)
        for k, D in V.items():
            for t, x in D.items(): T[t].append(x["ok"])
        n0 = [t for t, v in T.items() if not any(v)]; mix = {t: f"{sum(v)}/{len(v)}" for t, v in T.items() if any(v) and not all(v)}
        print(NAME[m], "tasks", len(T), "always solved", sum(all(v) for v in T.values()), "never", len(n0), sorted(n0)[:12], "sometimes", len(mix), dict(list(sorted(mix.items()))[:14]))
        for a in ("pol_nocon", "pol_full", "pol_mwrong", "pol_mwchk"):
            for l in "tc":
                if (m, a, l) in R:
                    F = [x for x in R[m, a, l].values() if not x["ok"]]; G = [x for x in R[m, a, l].values() if x["ok"]]
                    if F: print("   ", a, l, "failed", len(F), dict(collections.Counter(str(x["end"]) + ("/" + x["exc"] if x["exc"] else "") for x in F)), "| failed vs solved: bill %d vs %d, turns %.1f vs %.1f, errors %.2f vs %.2f" % (S.mean(x["bill"] for x in F), S.mean(x["bill"] for x in G), S.mean(x["req"] for x in F), S.mean(x["req"] for x in G), sum(x["err"] for x in F) / max(1, sum(x["calls"] for x in F)), sum(x["err"] for x in G) / max(1, sum(x["calls"] for x in G))))
        OUT[f"stability/{m}"] = {"tasks": len(T), "always": sum(all(v) for v in T.values()), "never": sorted(n0), "sometimes": mix}


def table4():
    print("\n### 4. the bill over the turns of a task (v0): average input length and share of the bill by fifth of the task")
    for m in NAME:
        for a, l in (("pol_nocon", "t"),) + ((("pol_full", "c"),) if m != "gp" else ()):
            q = [0] * 5; ctx = [[] for _ in range(5)]; new = [[] for _ in range(5)]; g = collections.defaultdict(list)
            for x in R[m, a, l].values():
                L = [r for r in x["L"] if r["n_tools"]]
                for i, r in enumerate(L): j = min(4, 5 * i // max(1, len(L))); q[j] += r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]; ctx[j].append(r["prompt"]); new[j].append(r["prompt"] - (r["cached"] or 0))
                g[min(5, len(L) // 6)].append(x["bill"])
            OUT[f"curve/{m}/{a}"] = {"share": [round(v / sum(q), 3) for v in q], "input": [round(S.mean(v)) for v in ctx], "new_input": [round(S.mean(v)) for v in new]}
            print(NAME[m], a, "share", [round(100 * v / sum(q)) for v in q], "input tokens", [round(S.mean(v)) for v in ctx], "of them new", [round(S.mean(v)) for v in new], "| mean bill by turns 0-5,6-11,..,30+:", {f"{6*k}+": (len(v), round(S.mean(v))) for k, v in sorted(g.items())})


if __name__ == "__main__":
    table1(); table2(); table3(); table4(); json.dump(OUT, open(W8 / "offline/deep.json", "w"), indent=1)
