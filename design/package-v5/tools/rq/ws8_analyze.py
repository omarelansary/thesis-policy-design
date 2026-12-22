#!/usr/bin/env python3
"""WS8 analysis (protocol: inputs/rq/ws8/PROTOCOL-2026-12-22.md, section 5). Offline. python3 -I tools/rq/ws8_analyze.py [B]
Bill = (prompt-cached)+0.08*cached+4*completion over every billed request of the finished attempt (predictor included). Success = the benchmark's evaluation of that attempt. Paired by task; bootstrap over scenarios."""
import collections, glob, json, os, pathlib, random, sys
PK = pathlib.Path(__file__).resolve().parents[2]; RUNS = PK / "inputs/pilot/local/runs-ws8"; W8 = PK / "inputs/rq/ws8"
B = int(sys.argv[1]) if len(sys.argv) > 1 else 4000
RESC = json.load(open(W8 / "offline/rescore.json")) if (W8 / "offline/rescore.json").exists() else {}
ARMS = ["pol_mtool", "pol_mproc", "pol_mwrong", "pol_mnote"]


def load(m, arm, kind):
    out = {}
    for d in sorted(glob.glob(str(RUNS / f"sc{m}-m8{kind}?-{arm}-p1-c*"))):
        if not os.path.exists(d + "/stats.json"): continue
        resc = RESC.get(os.path.basename(d), {})      # folders stopped before grading, graded offline (ws8_rescore.py)
        if not os.path.exists(d + "/evaluation.json") and not resc: continue
        st = json.load(open(d + "/stats.json"))["tasks"]; ev = json.load(open(d + "/evaluation.json"))["individual"] if os.path.exists(d + "/evaluation.json") else resc; bill = collections.Counter(); req = collections.Counter(); srch = collections.Counter(); pred = collections.Counter(); out_t = collections.Counter(); cached = collections.Counter(); prompt = collections.Counter()
        for l in open(d + "/trace/calls.jsonl"):
            r = json.loads(l)
            if r["status"] != "ok": continue
            b = r["prompt"] - .92 * (r["cached"] or 0) + 4 * r["completion"]; t = r["task"]; bill[t] += b; req[t] += 1; out_t[t] += r["completion"]; cached[t] += r["cached"] or 0; prompt[t] += r["prompt"]
            if r["n_tools"] == 0: pred[t] += b
            srch[t] += "tools__search" in r["tool_calls"]
        for t, r in st.items():
            if r.get("exception") == "Stop" or t in out or t not in ev: continue
            out[t] = {"bill": bill[t], "req": req[t], "search": srch[t], "pred": pred[t], "ok": int(bool(ev[t].get("success"))), "end": r["terminated"], "declared": r.get("declared_non_core") or 0, "cached": cached[t], "prompt": prompt[t], "out": out_t[t],
                      "cov": (r["seeds_needed"] / r["needed"]) if r.get("needed") else None, "tag": os.path.basename(d)}
    return out


def boot(X, Y, T, f):
    g = collections.defaultdict(list)
    for t in T: g[t.split("_")[0]].append((X[t], Y[t]))
    L = list(g.values()); rng = random.Random(20261222); s = sorted(f(sum(rng.choices(L, k=len(L)), [])) for _ in range(B)); return f(sum(L, [])), s[int(.025 * B)], s[int(.975 * B) - 1], len(L)


ratio = lambda k: (lambda P: sum(a[k] for a, _ in P) / max(1e-9, sum(b[k] for _, b in P))); diff = lambda P: 100 * sum(a["ok"] - b["ok"] for a, b in P) / len(P)
res = {}
for m, name in (("ds", "DeepSeek"), ("gp", "gpt-oss"), ("gl", "GLM")):
    D = {a: load(m, a, "t") for a in ["pol_nocon"] + ARMS}; src = load(m, "pol_nocon", "s"); print(f"\n== {name}: source sessions {len(src)}, completed {sum(x['end'] == 'completed_called' for x in src.values())}, solved {sum(x['ok'] for x in src.values())}")
    for a in D:
        v = list(D[a].values())
        if v: print(f"  {a:11s} n {len(v):3d}  solved {sum(x['ok'] for x in v)}  bill {sum(x['bill'] for x in v)/len(v):9.0f}  requests {sum(x['req'] for x in v)/len(v):5.1f}  searches {sum(x['search'] for x in v)/len(v):4.2f}  declared {sum(x['declared'] for x in v)/len(v):4.1f}  coverage {sum(x['cov'] or 0 for x in v)/len(v):.2f}  cache {sum(x['cached'] for x in v)/sum(x['prompt'] for x in v):.2f}  step cap {sum(x['end'] == 'step_cap' for x in v)}")
    full = set.intersection(*(set(D[a]) for a in D)) if all(D.values()) else set()
    for a, b in [(a, "pol_nocon") for a in ARMS] + [("pol_mproc", "pol_mtool")]:
        T = sorted(set(D[a]) & set(D[b]))
        if len(T) < 6: continue
        r = {"n": len(T), "bill": boot(D[a], D[b], T, ratio("bill")), "requests": boot(D[a], D[b], T, ratio("req")), "success_pp": boot(D[a], D[b], T, diff), "output": boot(D[a], D[b], T, ratio("out")), "tasks_cheaper": sum(D[a][t]["bill"] < D[b][t]["bill"] for t in T) / len(T)}
        both = [t for t in T if D[a][t]["ok"] and D[b][t]["ok"]]; r["bill_both_solved"] = boot(D[a], D[b], both, ratio("bill")) + (len(both),) if len(both) > 5 else None
        d = sorted(T, key=lambda t: -abs(D[a][t]["bill"] - D[b][t]["bill"]))[5:]; r["bill_without_5_largest"] = ratio("bill")([(D[a][t], D[b][t]) for t in d])
        res[f"{name}: {a} / {b}"] = r; f = lambda z: f"{z[0]:.3f} [{z[1]:.3f}, {z[2]:.3f}]"
        print(f"  {a} / {b}: n {len(T)}  bill {f(r['bill'])}  requests {f(r['requests'])}  success {r['success_pp'][0]:+.1f} pp [{r['success_pp'][1]:+.1f}, {r['success_pp'][2]:+.1f}]  both solved {f(r['bill_both_solved']) if r['bill_both_solved'] else '-'}  w/o 5 largest {r['bill_without_5_largest']:.3f}  cheaper in {100*r['tasks_cheaper']:.0f}%")
    if f"{name}: pol_mproc / pol_nocon" in res and f"{name}: pol_mwrong / pol_nocon" in res:
        g, h = 1 - res[f"{name}: pol_mproc / pol_nocon"]["bill"][0], res[f"{name}: pol_mwrong / pol_nocon"]["bill"][0] - 1; print(f"  switch: gain on a hit {g:+.3f}, loss on a misfire {h:+.3f}, pays when hits are more than {h/(g+h):.2f} of the times it fires" if g > 0 and h > 0 else f"  switch: gain {g:+.3f}, misfire loss {h:+.3f}")
json.dump(res, open(W8 / "results.json", "w"), indent=1)
