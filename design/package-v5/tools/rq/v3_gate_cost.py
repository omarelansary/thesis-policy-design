#!/usr/bin/env python3
"""Memory alone when only names, numbers and quotes differ from the remembered task; memory + prediction otherwise. Completeness, predictor cost, and what incomplete lists cost in WS10. Offline (INT-T-194)."""
import collections, json, re, statistics as st
import v3_tool_stages as V, ws8_memory as M, ws10_analyze as Z
sc = V.sc; norm = lambda s: re.sub(r"\s+", " ", re.sub(r'"[^"]*"|\b\d[\d.,:]*\b|(?<!^)(?<![.?!] )\b[A-Z]\w+', "#", s)).strip(); same = lambda t: norm(M.instr(t)) == norm(M.instr(sc(t) + "_1"))
R = [r for r in V.rows() if r["runs"] == "runs-ws10"]; T, _ = Z.load(Z.RUNS, Z.W / "rescore.json"); pred = {}
for d in Z.RUNS.glob("sc*"):
    if not (d / "trace/calls.jsonl").exists(): continue
    seen = set()
    for x in map(json.loads, open(d / "trace/calls.jsonl")):
        if x["status"] == "ok" and x["task"] not in seen and x["n_tools"] == 0: seen.add(x["task"]); c = x["cached"] or 0; pred[d.name, x["task"]] = (x["prompt"] - c + .08 * c + 4 * x["completion"], x["completion"])
for m in ("ds", "gl"):
    P = [(v, T[m, t]["pol_nocon"]["bill"]) for (tag, t), v in pred.items() if (m, t) in T and T[m, t].get("pol_nocon", {}).get("tag") == tag]
    pb = sum(a[0] for a, _ in P) / len(P); rb = sum(T[k]["m2_rabc"]["bill"] for k in T if k[0] == m) / sum(k[0] == m for k in T); print(m, f"predictor bill per task {pb:.0f} (output {st.mean(a[1] for a,_ in P):.0f} tokens) = {pb/rb:.1%} of the mean version 2 bill {rb:.0f}")
    for h in ("D", "C"):
        X = [r for r in R if r["m"] == m and r["arm"] == "m2_rabc" and r["mem"] and (sc(r["t"]) in V.DISC) == (h == "D")]; PR = {r["t"]: r["dec"] for r in R if r["m"] == m and r["arm"] == "m2_abc"}; X = [r for r in X if r["t"] in PR]; full = lambda f: sum(r["need"] <= f(r) for r in X) / len(X)
        s = [r for r in X if same(r["t"])]; d = [r for r in X if not same(r["t"])]; q = lambda Y: f"{sum(r['need'] <= r['dec'] for r in Y)}/{len(Y)}"
        print(f"   {h}: complete start list: memory alone {full(lambda r: r['dec']):.2f} (same sentence {q(s)}, different {q(d)}) | prediction alone {full(lambda r: PR[r['t']]):.2f} | gate {full(lambda r: r['dec'] if same(r['t']) else r['dec'] | PR[r['t']]):.2f}, predictor asked in {len(d)/len(X):.0%} | both always {full(lambda r: r['dec'] | PR[r['t']]):.2f}")
        for nm, Y in (("complete", [r for r in X if r["need"] <= r["dec"]]), ("incomplete", [r for r in X if not r["need"] <= r["dec"]])):
            if Y: print(f"      version 2, {nm} memory list: {len(Y)} tasks, solved {sum(r['ok'] for r in Y)}, bill against same tasks with prediction (v0+A+B+C) {sum(T[m,r['t']]['m2_rabc']['bill'] for r in Y)/sum(T[m,r['t']]['m2_abc']['bill'] for r in Y):.2f}")
