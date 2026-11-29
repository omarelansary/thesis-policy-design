"""D6 agent, P-A analysis (protocol D6A-03). Run ONCE per finished model run (disclose reruns); needs the venv python (yaml) like the driver.
Run: ~/r3-work/venv/bin/python design/package-v5/tools/d6a_seedpilot_analyze.py DIR [--selftest]     DIR = inputs/pilot/local/d6a/seedpilot/ds (or glm)
Everything per model; models are never pooled. Persona-clustered bootstrap (20 clusters, 2,000 resamples, seed 1). 'different' only if the interval excludes 0."""
import collections
import importlib.util
import json
import os
import pathlib
import random
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent
ATR = pathlib.Path(os.environ.get("D6A_ATR", "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/d6/atrbench"))
spec = importlib.util.spec_from_file_location("base", HERE / "d6_atr_memory_policies.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
ARMS = "NOMXL"
RS = (0.1, 0.05, 0.025)


def load_tools():
    import yaml
    y = yaml.safe_load(open(ATR / "ontology/tools.yaml"))
    tools = {}
    for dom in y["domains"].values():
        for t in dom["tools"]:
            tools[t["name"]] = " ".join(t["description"].split())
    for t in (y.get("base_tools") or {}).get("tools", []):
        tools[t["name"]] = " ".join((t.get("description") or "").split())[:200]
    return tools


def mk_search(tools):
    TF = base.Tfidf([n.replace("_", " ") + " " + d for n, d in sorted(tools.items())])
    TV = {n: TF.vec(n.replace("_", " ") + " " + d) for n, d in tools.items()}

    def search(query, exclude, k=3):
        qv = TF.vec(query)
        sc = sorted(((base.cos(qv, v), n) for n, v in TV.items() if n not in exclude), key=lambda x: (-x[0], x[1]))
        return [n for _, n in sc[:k]]
    return search


def queries(entries):
    return [e.split(":", 1)[1].strip() if ":" in e else e[6:].strip() for e in entries if e.strip().upper().startswith("SEARCH")][:2]


def est(n, d):
    return (len(f"- {n}: {d}") + 3) // 4


def boot(vals_by_persona, B=2000, seed=1):
    keys = sorted(vals_by_persona)
    rnd = random.Random(seed)
    ms = []
    for _ in range(B):
        xs = [x for k in (rnd.choice(keys) for _ in keys) for x in vals_by_persona[k]]
        ms.append(sum(xs) / len(xs))
    ms.sort()
    allx = [x for k in keys for x in vals_by_persona[k]]
    return sum(allx) / len(allx), ms[int(0.025 * B)], ms[int(0.975 * B)]


def fmt(t, pct=False):
    return "%+.3f (%+.3f to %+.3f)" % t if pct else "%.3f (%.3f to %.3f)" % t


def analyse(d, tools, rows, units, core):
    search = mk_search(tools)
    R = collections.defaultdict(dict)
    for r in rows:
        R[(r["sid"], r["arm"], r["rep"])][r["step"]] = r
    out = {}
    reps = sorted({k[2] for k in R})
    for rep in reps:
        per = collections.defaultdict(dict)   # arm -> sid -> metrics
        for u in units:
            for arm in ARMS:
                cell = R.get((u["sid"], arm, rep))
                if cell is None:
                    continue
                if 0 in cell and cell[0].get("reused"):
                    cell = R.get((u["sid"], "N", rep))
                    if cell is None:
                        continue
                    seeds = []
                else:
                    seeds = u["seeds"][arm]
                if 1 not in cell:
                    continue
                avail = sorted(set(core) | set(seeds))
                s1, s2 = cell[1], cell.get(2)
                lines = []
                if s2 is not None:
                    for q in queries(s1["named"]):
                        lines += search(q, set(avail))
                valid = set(avail) | set(lines)
                final = [x for x in (s2["named"] if s2 is not None else s1["named"]) if x in valid]
                hit = float(u["gold"] in final)
                p1, c1 = s1["prompt_tokens"], s1["completion_tokens"]
                p2, c2 = (s2["prompt_tokens"], s2["completion_tokens"]) if s2 is not None else (0, 0)
                adj1 = sum(250 - est(n, tools[n]) for n in avail)
                adj2 = adj1 + sum(250 - est(n, tools[n]) for n in lines)
                m = dict(pid=u["pid"], hit=hit, search=float(s2 is not None), toks=p1 + c1 + p2 + c2, ptoks=p1 + p2, gold_core=u["gold_core"],
                         seeds_named=(sum(x in final for x in seeds) / len(seeds)) if seeds else None, gold_in_seeds=float(u["gold"] in seeds),
                         gold_seed_named=float(u["gold"] in seeds and u["gold"] in final), nseeds=len(seeds))
                for r in RS:
                    m[f"cost{r}"] = 1.25 * p1 + 5 * c1 + ((r * p1 + 1.25 * max(0, p2 - p1) + 5 * c2) if s2 is not None else 0)
                    m[f"cost250_{r}"] = 1.25 * (p1 + adj1) + 5 * c1 + ((r * (p1 + adj1) + 1.25 * max(0, (p2 + adj2) - (p1 + adj1)) + 5 * c2) if s2 is not None else 0)
                per[arm][u["sid"]] = m
        out[rep] = per
    return out


def report(out, name, units_n):
    for rep, per in out.items():
        print(f"\n######## {name}, replicate {rep}: sessions with results per arm " + ", ".join(f"{a}:{len(per[a])}" for a in ARMS if a in per))
        for subset, flt in (("non-core gold sessions", lambda m: not m["gold_core"]), ("core-gold sessions", lambda m: m["gold_core"]), ("all sessions", lambda m: True)):
            print(f"\n--- {subset} ---")
            print(f"{'arm':4s} {'n':>4s} {'final hit':>26s} {'search rate':>26s} {'tokens/session':>16s} {'prompt tokens':>14s}")
            for a in ARMS:
                if a not in per:
                    continue
                ms = [m for m in per[a].values() if flt(m)]
                if not ms:
                    continue
                by = lambda f: collections.defaultdict(list, {})
                def agg(key):
                    d = collections.defaultdict(list)
                    for m in ms:
                        d[m["pid"]].append(m[key])
                    return d
                print(f"{a:4s} {len(ms):4d} {fmt(boot(agg('hit'))):>26s} {fmt(boot(agg('search'))):>26s} {sum(m['toks'] for m in ms) / len(ms):16.0f} {sum(m['ptoks'] for m in ms) / len(ms):14.0f}")
            print("paired differences vs N (same sessions) and vs placebo X: hit, search rate, tokens/session; rescue = arm hit and N miss; harm = N hit and arm miss")
            for a in "OMXL":
                for b in ("N", "X") if a in "OM" else ("N",):
                    if a not in per or b not in per:
                        continue
                    ids = [s for s in per[a] if s in per[b] and flt(per[a][s])]
                    if not ids:
                        continue
                    row = []
                    for key in ("hit", "search", "toks"):
                        d = collections.defaultdict(list)
                        for s in ids:
                            d[per[a][s]["pid"]].append(per[a][s][key] - per[b][s][key])
                        row.append(fmt(boot(d), True) if key != "toks" else "%+.0f" % (sum(x for v in d.values() for x in v) / len(ids)))
                    resc = sum(per[a][s]["hit"] and not per[b][s]["hit"] for s in ids)
                    harm = sum(per[b][s]["hit"] and not per[a][s]["hit"] for s in ids)
                    print(f"  {a} - {b}: n={len(ids)} hit {row[0]}; search {row[1]}; tokens {row[2]}; rescue {resc} ({resc / len(ids):.3f}), harm {harm} ({harm / len(ids):.3f})")
            print("bill-shaped cost per session (fresh-input = 1; request 2 prefix cached at r; output x5), measured tokens | definitions scaled to 250 tokens each")
            for r in RS:
                print(f"  r={r}: " + "; ".join(f"{a}: {sum(m[f'cost{r}'] for m in per[a].values() if flt(m)) / max(1, sum(1 for m in per[a].values() if flt(m))):.0f} | {sum(m[f'cost250_{r}'] for m in per[a].values() if flt(m)) / max(1, sum(1 for m in per[a].values() if flt(m))):.0f}" for a in ARMS if a in per))
        print("\nseed use (non-core sessions with seeds): measured h = share of the offered seeds named in the final list; gold among seeds / named")
        for a in "OMXL":
            if a not in per:
                continue
            ms = [m for m in per[a].values() if not m["gold_core"] and m["nseeds"]]
            if ms:
                d = collections.defaultdict(list)
                for m in ms:
                    d[m["pid"]].append(m["seeds_named"])
                print(f"  {a}: n={len(ms)} h = {fmt(boot(d))}; gold in seeds {sum(m['gold_in_seeds'] for m in ms)}, of which named {sum(m['gold_seed_named'] for m in ms):.0f}")


def selftest():
    assert est("a", "b" * 5) == (len("- a: bbbbb") + 3) // 4
    assert queries(["SEARCH: draft a mail", "x", "search: y"]) == ["draft a mail", "y"]
    tools = {"a": "alpha tool", "b": "beta tool", "c": "gamma mail tool"}
    units = [dict(sid="s1", pid="p1", gold="c", gold_core=False, seeds={"N": [], "O": ["c"], "M": [], "X": [], "L": []})]
    rows = [dict(sid="s1", pid="p1", arm="N", rep=1, step=1, named=["SEARCH: gamma mail"], prompt_tokens=100, completion_tokens=10),
            dict(sid="s1", pid="p1", arm="N", rep=1, step=2, named=["c"], prompt_tokens=150, completion_tokens=5),
            dict(sid="s1", pid="p1", arm="O", rep=1, step=1, named=["c"], prompt_tokens=110, completion_tokens=8)]
    for a in "MXL":
        rows.append(dict(sid="s1", pid="p1", arm=a, rep=1, step=0, reused="N"))
    import types
    global mk_search
    keep = mk_search
    mk_search = lambda t: (lambda q, ex, k=3: [n for n in ("c", "b", "a") if n not in ex][:k])
    out = analyse(None, tools, rows, units, ["a"])
    mk_search = keep
    per = out[1]
    assert per["N"]["s1"]["hit"] == 1.0 and per["N"]["s1"]["search"] == 1.0 and per["N"]["s1"]["toks"] == 265
    assert per["O"]["s1"]["search"] == 0.0 and per["O"]["s1"]["toks"] == 118 and per["O"]["s1"]["gold_seed_named"] == 1.0
    assert per["M"]["s1"]["toks"] == 265, "reused arm copies N"
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        sys.exit(0)
    d = pathlib.Path(sys.argv[1])
    U = json.load(open(HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json", encoding="utf-8"))
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    tools = load_tools()
    out = analyse(d, tools, rows, U["units"], U["core"])
    print(f"{d.name}: {len(rows)} result rows, {sum(1 for _ in open(d / 'requests.log'))} requests logged")
    report(out, d.name, len(U["units"]))
