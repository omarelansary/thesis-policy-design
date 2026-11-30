"""D6 agent, P-B analysis (protocol D6C-02). Run ONCE per finished run (disclose reruns); needs the venv python (yaml).
Run: ~/r3-work/venv/bin/python design/package-v5/tools/d6c_notepilot_analyze.py DIR [--selftest]     DIR = inputs/pilot/local/d6a/notepilot/ds
Reuses analyse() of d6a_seedpilot_analyze.py unchanged (scoring rule, token and bill-shaped cost, persona-clustered bootstrap: 20 clusters, 2,000 resamples, seed 1).
Arms: N core only; M text store seeds (3 tool names, as P-A); F the 10 nearest notes; G the 3 nearest notes; Z 10 placebo notes (other personas, random). Non-core-gold sessions unless stated."""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)
an.ARMS = "NMFGZ"
R = 0.05
PAIRS = (("F", "N"), ("G", "N"), ("M", "N"), ("Z", "N"), ("F", "Z"), ("G", "Z"), ("M", "Z"), ("M", "F"), ("M", "G"), ("F", "G"))


def pair_stats(per, a, b, key):
    d = collections.defaultdict(list)
    ids = [s for s in per[a] if s in per[b] and not per[a][s]["gold_core"]]
    for s in ids:
        d[per[a][s]["pid"]].append(per[a][s][key] - per[b][s][key])
    return an.boot(d), ids


def note_stats(notes, learn, units2):
    ids = {i for u in units2 for i in u["near"] + u["placebo"]}
    rows = [notes[i] for i in ids if i in notes]
    named = sum(any(t in n["note"] for t in learn[n["lid"]]["tools"]) for n in rows if n["note"])
    empty = sum(1 for n in rows if not n["note"])
    p = sum(n["prompt_tokens"] for n in rows)
    c = sum(n["completion_tokens"] for n in rows)
    cost = sum(1.25 * n["prompt_tokens"] + 5 * n["completion_tokens"] for n in rows)
    return len(ids), len(rows), empty, named, p, c, cost


def main(d):
    U = json.load(open(HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json", encoding="utf-8"))
    U2 = json.load(open(HERE.parent / "inputs/pilot/local/d6a/notepilot/units2.json", encoding="utf-8"))
    units = U["units"]
    for u in units:
        for a in "FGZ":
            u["seeds"][a] = []
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    notes = {}
    for l in open(d / "notes.jsonl"):
        r = json.loads(l)
        if r["lid"] not in notes or (not notes[r["lid"]]["note"] and r["note"]):
            notes[r["lid"]] = r
    learn = {x["lid"]: x for x in U2["learn"]}
    out = an.analyse(d, an.load_tools(), rows, units, U["core"])
    print(f"{d.name}: {len(rows)} result rows, {len(notes)} notes, {sum(1 for _ in open(d / 'requests.log'))} requests logged")
    for rep, per in out.items():
        print(f"\n######## replicate {rep}; sessions per arm: " + ", ".join(f"{a}:{len(per[a])}" for a in an.ARMS if a in per))
        print(f"{'arm':3s} {'n':>4s} {'final hit':>26s} {'search rate':>26s} {'tokens/session':>15s} {'prompt tokens':>14s} {'cost r=.05':>11s}")
        for a in an.ARMS:
            if a not in per:
                continue
            ms = [m for m in per[a].values() if not m["gold_core"]]
            dd = {k: collections.defaultdict(list) for k in ("hit", "search")}
            for m in ms:
                for k in dd:
                    dd[k][m["pid"]].append(m[k])
            print(f"{a:3s} {len(ms):4d} {an.fmt(an.boot(dd['hit'])):>26s} {an.fmt(an.boot(dd['search'])):>26s} {sum(m['toks'] for m in ms) / len(ms):15.0f} {sum(m['ptoks'] for m in ms) / len(ms):14.0f} {sum(m[f'cost{R}'] for m in ms) / len(ms):11.0f}")
        print("\npaired differences (non-core sessions): hit; tokens/session; prompt tokens; cost r=0.05; rescue/harm of the first arm against the second")
        for a, b in PAIRS:
            if a not in per or b not in per:
                continue
            h, ids = pair_stats(per, a, b, "hit")
            if not ids:
                continue
            t = pair_stats(per, a, b, "toks")[0][0]
            p = pair_stats(per, a, b, "ptoks")[0][0]
            c = pair_stats(per, a, b, f"cost{R}")
            resc = sum(per[a][s]["hit"] and not per[b][s]["hit"] for s in ids)
            harm = sum(per[b][s]["hit"] and not per[a][s]["hit"] for s in ids)
            print(f"  {a} - {b}: n={len(ids)} hit {an.fmt(h, True)}; tokens {t:+.0f}; prompt {p:+.0f}; cost {an.fmt(c[0], True)}; rescue {resc}, harm {harm}")
    print("\nnote writing (all notes used by some session): learning sessions needed, notes stored, empty, notes that name an executed tool, write prompt tokens, completion tokens, bill-shaped write cost (r-free: 1.25 x prompt + 5 x completion)")
    n, k, e, nm, p, c, cost = note_stats(notes, learn, U2["units"])
    print(f"  {n}, {k}, {e}, {nm}, {p}, {c}, {cost:.0f}; per note {cost / max(1, k):.0f}; spread over the {len(units)} test sessions {cost / len(units):.0f} per session (compare the arm cost differences above)")
    print("\nnote block coverage: share of non-core sessions whose 10 (3) nearest notes mention the gold tool by name (F, G); placebo (Z); M's seeds hold the gold in the sessions counted for M")
    nc = [u for u in units if not u["gold_core"]]
    def cov(ids_of):
        return sum(any(u["gold"] in notes.get(i, {"note": ""})["note"] for i in ids_of(u)) for u in nc)
    near = {x["sid"]: x for x in U2["units"]}
    print(f"  F {cov(lambda u: near[u['sid']]['near'][:10])} of {len(nc)}; G {cov(lambda u: near[u['sid']]['near'][:3])}; Z {cov(lambda u: near[u['sid']]['placebo'][:10])}; M seeds {sum(u['gold'] in u['seeds']['M'] for u in nc)}")


def selftest():
    assert an.ARMS == "NMFGZ"
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        sys.exit(0)
    main(pathlib.Path(sys.argv[1]))
