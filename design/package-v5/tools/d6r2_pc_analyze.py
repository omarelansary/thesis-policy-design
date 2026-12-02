"""D6 agent, round 2, P-C analysis (protocol D6R2-02). Run ONCE per finished run (disclose reruns); needs the venv python (yaml).
Run: ~/r3-work/venv/bin/python -I design/package-v5/tools/d6r2_pc_analyze.py DIR [--selftest]     DIR = inputs/pilot/local/d6a/r2pc/ds
Reuses analyse(), boot(), fmt() of d6a_seedpilot_analyze.py unchanged (scoring rule, token and bill-shaped cost, persona-clustered bootstrap: 20 clusters, 2,000 resamples, seed 1).
Arms: N core only; M rule seeds; X placebo seeds; C seeds converted from tool names in the 10 nearest notes; T the same notes as text; R raw earlier sessions as text. Non-core-gold sessions (all 244 run)."""
import collections
import importlib.util
import json
import pathlib
import re
import sys

HERE = pathlib.Path(__file__).resolve().parent


def load(name, file):
    spec = importlib.util.spec_from_file_location(name, HERE / file)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


an = load("an", "d6a_seedpilot_analyze.py")
tr = load("tr", "d6r2_truncation.py")
an.ARMS = "NMXCTR"
R5 = 0.05
PAIRS = (("C", "N"), ("C", "M"), ("C", "X"), ("C", "T"), ("T", "N"), ("R", "N"), ("R", "T"), ("M", "N"), ("M", "X"), ("M", "T"), ("R", "M"))


def pair(per, a, b, key, ids):
    d = collections.defaultdict(list)
    for s in ids:
        d[per[a][s]["pid"]].append(per[a][s][key] - per[b][s][key])
    return an.boot(d)


def main(d):
    base = HERE.parent / "inputs/pilot/local/d6a"
    U = json.load(open(base / "seedpilot/units.json", encoding="utf-8"))
    U2 = json.load(open(base / "notepilot/units2.json", encoding="utf-8"))
    near = {x["sid"]: x["near"][:10] for x in U2["units"]}
    learn = {x["lid"]: x for x in U2["learn"]}
    tools = an.load_tools()
    core = set(U["core"])
    notes = {}
    for l in open(d / "notes.jsonl"):
        r = json.loads(l)
        if r["lid"] not in notes or (not notes[r["lid"]]["note"] and r["note"]):
            notes[r["lid"]] = r
    rx = {n: re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])") for n in tools}

    def seeds_c(sid):
        cnt = {}
        for i in near[sid]:
            for n, r in rx.items():
                if n not in core and i in notes and r.search(notes[i]["note"]):
                    cnt[n] = cnt.get(n, 0) + 1
        return [n for n, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]

    units = [u for u in U["units"] if not u["gold_core"]]
    for u in units:
        u["seeds"]["C"], u["seeds"]["T"], u["seeds"]["R"] = seeds_c(u["sid"]), [], []
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    per = an.analyse(d, tools, rows, units, U["core"])[1]
    t = tr.trunc_flags(rows)
    nreq = sum(1 for _ in open(d / "requests.log")) if (d / "requests.log").exists() else 0
    print(f"{d.name}: {len(rows)} result rows, {len(notes)} notes, {nreq} requests logged; sessions per arm: " + ", ".join(f"{a}:{len(per[a])}" for a in an.ARMS if a in per))
    print(f"\n{'arm':3s} {'n':>4s} {'final hit':>26s} {'search rate':>26s} {'tokens/session':>15s} {'prompt tokens':>14s} {'cost r=.05':>11s} {'trunc sessions':>15s}")
    for a in an.ARMS:
        if a not in per:
            continue
        ms = list(per[a].values())
        dd = {k: collections.defaultdict(list) for k in ("hit", "search")}
        for m in ms:
            for k in dd:
                dd[k][m["pid"]].append(m[k])
        nt = sum(t[a].get(s, False) for s in per[a])
        print(f"{a:3s} {len(ms):4d} {an.fmt(an.boot(dd['hit'])):>26s} {an.fmt(an.boot(dd['search'])):>26s} {sum(m['toks'] for m in ms) / len(ms):15.0f} {sum(m['ptoks'] for m in ms) / len(ms):14.0f} {sum(m[f'cost{R5}'] for m in ms) / len(ms):11.0f} {nt:15d}")
    ns = [n for n in notes.values() if n["lid"] in {i for ids in near.values() for i in ids}]
    cost_note = sum(1.25 * n["prompt_tokens"] + 5 * n["completion_tokens"] for n in ns) / max(1, len(ns))
    print(f"\nnote writing: {len(ns)} notes used, empty {sum(1 for n in ns if not n['note'])}, per note: prompt {sum(n['prompt_tokens'] for n in ns) / len(ns):.0f} tokens, completion {sum(n['completion_tokens'] for n in ns) / len(ns):.0f} tokens, bill-shaped cost {cost_note:.0f} (steady state: one note per session)")
    print("\npaired differences in hit (all sessions present in both arms | excluding sessions truncated in either arm); tokens; prompt; cost r=0.05 (without write cost); rescue/harm")
    for a, b in PAIRS:
        if a not in per or b not in per:
            continue
        ids = [s for s in per[a] if s in per[b]]
        if not ids:
            continue
        keep = [s for s in ids if not (t[a].get(s) or t[b].get(s))]
        h, hk = pair(per, a, b, "hit", ids), pair(per, a, b, "hit", keep)
        c = pair(per, a, b, f"cost{R5}", ids)
        tk = pair(per, a, b, "toks", ids)[0]
        pt = pair(per, a, b, "ptoks", ids)[0]
        resc = sum(per[a][s]["hit"] and not per[b][s]["hit"] for s in ids)
        harm = sum(per[b][s]["hit"] and not per[a][s]["hit"] for s in ids)
        print(f"  {a} - {b}: n={len(ids)} hit {an.fmt(h, True)} | n={len(keep)} {an.fmt(hk, True)}; tokens {tk:+.0f}; prompt {pt:+.0f}; cost {an.fmt(c, True)}; rescue {resc}, harm {harm}")
    print(f"\ncost with the write counted (steady state, one note per session; r = 0.05): C and T carry +{cost_note:.0f} each; M, X, N, R carry 0")
    for a in "CT":
        if a in per and "M" in per:
            ids = [s for s in per[a] if s in per["M"]]
            d = collections.defaultdict(list)
            for s in ids:
                d[per[a][s]["pid"]].append(per[a][s][f"cost{R5}"] + cost_note - per["M"][s][f"cost{R5}"])
            print(f"  {a} (with write) - M: {an.fmt(an.boot(d), True)}")
    print("\nseed quality (244 non-core sessions): sessions with no C seed; gold among C seeds; gold among M seeds; gold among X seeds")
    nm = sum(1 for u in units if not u["seeds"]["C"])
    print(f"  no C seed {nm}; gold in C seeds {sum(u['gold'] in u['seeds']['C'] for u in units)}; M {sum(u['gold'] in u['seeds']['M'] for u in units)}; X {sum(u['gold'] in u['seeds']['X'] for u in units)}; mean C seeds {sum(len(u['seeds']['C']) for u in units) / len(units):.2f}")
    names = sum(any(x in learn[n['lid']]['tools'] for x in tools if rx[x].search(n['note'])) for n in ns)
    invented = sum(any((x not in learn[n['lid']]['tools']) for x in tools if rx[x].search(n['note'])) for n in ns)
    print(f"  notes naming at least one executed tool: {names} of {len(ns)}; notes naming a catalogue tool that was not executed in that session: {invented}")


def selftest():
    assert an.ARMS == "NMXCTR"
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        sys.exit(0)
    main(pathlib.Path(sys.argv[1]))
