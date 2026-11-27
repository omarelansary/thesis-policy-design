"""D6 pilot analysis (AUTH-067; D6-ATR-PILOT-PROTOCOL.md): hit@1 and hit@3 per condition, and the paired contrasts B-A, B-C and D-A, with a persona-clustered bootstrap (20 clusters, 2,000 resamples, seed 1); separately for the test sessions whose rule has evidence in the
learning sessions ('signal') and those without ('zero signal': the gold tool is never in the own list by construction). Only sessions with all four conditions are used. Run once, after the run is complete.
Usage: python3 -I design/package-v5/tools/d6_atr_pilot_analyze.py [RESULTS_JSONL] [OUT_JSON]"""
import collections, json, random, statistics as st, sys
src = sys.argv[1] if len(sys.argv) > 1 else "design/package-v5/inputs/pilot/local/d6/pilot-atr/results.jsonl"
out = sys.argv[2] if len(sys.argv) > 2 else "design/package-v5/inputs/d6/d6-atr-pilot-results.json"
rows = [json.loads(l) for l in open(src)]
by = collections.defaultdict(dict)
for r in rows: by[r["sid"]][r["cond"]] = r
S = {k: v for k, v in by.items() if set(v) == set("ABCD")}
def h1(r): return int(bool(r["named"]) and r["named"][0] == r["gold"])
def h3(r): return int(r["gold"] in r["named"])
def agg(sel, f, c): return st.mean(f(v[c]) for v in sel.values()) if sel else None
def boot(sel, f, c1, c2, B=2000):
    rng = random.Random(1); pers = collections.defaultdict(list)
    for k, v in sel.items(): pers[v["A"]["pid"]].append(f(v[c1]) - f(v[c2]))
    ids = sorted(pers); est = st.mean(x for p in ids for x in pers[p]); ds = []
    for _ in range(B):
        draw = [pers[rng.choice(ids)] for _ in ids]; xs = [x for d in draw for x in d]
        ds.append(st.mean(xs) if xs else 0)
    ds.sort(); return round(est, 3), round(ds[int(.025 * B)], 3), round(ds[int(.975 * B)], 3)
res = {"note": "ATRBench pilot on the university API (synthetic personas; one model, one pass); estimation only; intervals are persona-clustered with 20 clusters", "sessions_complete": len(S), "requests": len(rows),
       "mean_prompt_tokens": {c: round(st.mean(r["prompt_tokens"] for r in rows if r["cond"] == c)) for c in "ABCD" if any(r["cond"] == c for r in rows)},
       "outputs_cut_at_the_limit": {k: sum(1 for r in rows if r["finish"] == "length" and r["cond"] == k) for k in "ABCD"}, "answers_with_no_tool_named": {k: sum(1 for r in rows if not r["named"] and r["cond"] == k) for k in "ABCD"}}
for name, sel in (("all", S), ("signal", {k: v for k, v in S.items() if v["A"]["signal"]}), ("zero_signal", {k: v for k, v in S.items() if not v["A"]["signal"]})):
    if not sel: continue
    res[name] = {"sessions": len(sel), "rates": {c: {"hit@1": round(agg(sel, h1, c), 3), "hit@3": round(agg(sel, h3, c), 3)} for c in "ABCD"},
                 "contrasts": {lab: {"hit@1": boot(sel, h1, a, b), "hit@3": boot(sel, h3, a, b)} for lab, a, b in (("B_minus_A (own list vs none)", "B", "A"), ("B_minus_C (own list vs another persona's)", "B", "C"), ("D_minus_A (domain restriction vs the whole catalogue)", "D", "A"))}}
json.dump(res, open(out, "w"), indent=1); print("written", out); print(json.dumps({k: res[k] for k in res if k in ("sessions_complete", "requests", "mean_prompt_tokens")}))
