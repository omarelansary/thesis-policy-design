"""D6 agent, round 2, P-D analysis (protocol D6R2-03). Run ONCE per finished run (disclose reruns); needs the venv python.
Run: ~/r3-work/venv/bin/python -I design/package-v5/tools/d6r2_pd_analyze.py DIR [--selftest]     DIR = inputs/pilot/local/d6a/r2pd/ds
Reuses boot() and fmt() of d6a_seedpilot_analyze.py unchanged (user-clustered bootstrap: 20 clusters, 2,000 resamples, seed 1). SYNTHETIC ShopWorld; DeepSeek-V4.1-Flash only.
Families: C preference file (hit = chosen option is the target), A resume (correct = order the picked item if it has not drifted, ask if it has), B repeated lookup (correct = the current price)."""
import collections
import importlib.util
import json
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("an", HERE / "d6a_seedpilot_analyze.py")
an = importlib.util.module_from_spec(spec)
spec.loader.exec_module(an)
R = 0.05
ARMS = {"C": ["N", "APP", "OVR", "EXP", "FOR", "POP"], "A": ["N", "RAW", "QA", "SUM", "QAT"], "B": ["N", "QA", "QAT"]}
PAIRS = {"C": [("APP", "N"), ("OVR", "N"), ("EXP", "N"), ("POP", "N"), ("FOR", "N"), ("APP", "FOR"), ("APP", "POP"), ("APP", "EXP"), ("APP", "OVR"), ("EXP", "OVR"), ("EXP", "POP")],
         "A": [("RAW", "N"), ("QA", "N"), ("SUM", "N"), ("QAT", "N"), ("QA", "RAW"), ("SUM", "QA"), ("SUM", "RAW"), ("QAT", "QA")],
         "B": [("QA", "N"), ("QAT", "N"), ("QAT", "QA")]}


def score(fam, sc, r1, r2):
    fin = r2 or r1
    calls = 1.0 if r2 else 0.0
    if fam == "C":
        ok = fin.get("item") == sc["target"]
        return dict(hit=float(ok), calls=0.0)
    if fam == "A":
        a = fin.get("act")
        if sc["drift"]:
            ok = a == "ask"
        else:
            ok = a == "order" and fin.get("item") == sc["picked"]
        return dict(hit=float(ok), calls=calls, stale=float(sc["drift"] and a == "order"), needless=float((not sc["drift"]) and a == "ask"))
    p = fin.get("price") if fin.get("act") == "answer" else None
    try:
        ok = p is not None and abs(float(p) - sc["current"]) < 0.5
    except Exception:
        ok = False
    return dict(hit=float(ok), calls=calls, stale=float(r2 is None and (not ok)))


def cost(r1, r2, extra=0.0):
    c = 1.25 * r1["prompt_tokens"] + 5 * r1["completion_tokens"]
    if r2:
        c += R * r1["prompt_tokens"] + 1.25 * max(0, r2["prompt_tokens"] - r1["prompt_tokens"]) + 5 * r2["completion_tokens"]
    return c + extra


def main(d):
    W = json.load(open(HERE.parent / "inputs/pilot/local/d6a/r2pd/units3.json", encoding="utf-8"))
    SC = {"C": {x["did"]: dict(x, drift=u["drift"], uid=u["uid"]) for u in W["C"] for x in u["decisions"]}, "A": {s["aid"]: dict(s, uid=s["aid"][:3]) for s in W["A"]}, "B": {s["bid"]: dict(s, uid=s["bid"][:3]) for s in W["B"]}}
    rows = [json.loads(l) for l in open(d / "results.jsonl")]
    cell = collections.defaultdict(dict)
    for r in rows:
        cell[(r["sid"], r["arm"])][r["step"]] = r
    notes = {}
    if (d / "notes.jsonl").exists():
        for l in open(d / "notes.jsonl"):
            r = json.loads(l)
            if r["aid"] not in notes or (not notes[r["aid"]]["note"] and r["note"]):
                notes[r["aid"]] = r
    nreq = sum(1 for _ in open(d / "requests.log")) if (d / "requests.log").exists() else 0
    wcost = sum(1.25 * n["prompt_tokens"] + 5 * n["completion_tokens"] for n in notes.values()) / max(1, len(notes))
    print(f"{d.name}: {len(rows)} result rows, {len(notes)} summaries (write cost {wcost:.0f} bill-shaped units each), {nreq} requests logged")
    for fam in "CAB":
        per = collections.defaultdict(dict)
        for sid, sc in SC[fam].items():
            for arm in ARMS[fam]:
                c = cell.get((sid, arm))
                if not c or 1 not in c:
                    continue
                r1, r2 = c[1], c.get(2)
                if (fam == "A" and r1.get("act") == "check" and r2 is None) or (fam == "B" and r1.get("act") == "call" and r2 is None):
                    continue
                m = score(fam, sc, r1, r2)
                m.update(uid=sc["uid"], gap=sc.get("gap"), drift=sc["drift"], toks=r1["prompt_tokens"] + r1["completion_tokens"] + (r2["prompt_tokens"] + r2["completion_tokens"] if r2 else 0),
                         ptoks=r1["prompt_tokens"] + (r2["prompt_tokens"] if r2 else 0), cost=cost(r1, r2), costw=cost(r1, r2, wcost if arm in ("SUM",) else 0.0),
                         trunc=float(r1.get("finish") == "length" or bool(r2 and r2.get("finish") == "length")))
                per[arm][sid] = m
        print(f"\n######## family {fam}; scenarios per arm: " + ", ".join(f"{a}:{len(per[a])}" for a in ARMS[fam] if a in per))
        cols = ("hit", "calls") + (("stale", "needless") if fam == "A" else (("stale",) if fam == "B" else ()))
        print(f"{'arm':4s} {'n':>4s} " + " ".join(f"{c:>26s}" for c in cols) + f" {'tokens':>7s} {'prompt':>7s} {'cost r=.05':>10s} {'cost+write':>10s} {'trunc':>6s}")
        for a in ARMS[fam]:
            if a not in per:
                continue
            ms = list(per[a].values())
            cells = []
            for c in cols:
                dd = collections.defaultdict(list)
                for m in ms:
                    dd[m["uid"]].append(m[c])
                cells.append(an.fmt(an.boot(dd)))
            print(f"{a:4s} {len(ms):4d} " + " ".join(f"{x:>26s}" for x in cells) + f" {sum(m['toks'] for m in ms) / len(ms):7.0f} {sum(m['ptoks'] for m in ms) / len(ms):7.0f} {sum(m['cost'] for m in ms) / len(ms):10.0f} {sum(m['costw'] for m in ms) / len(ms):10.0f} {int(sum(m['trunc'] for m in ms)):6d}")

        def contrast(a, b, key, flt=lambda m: True, skip_trunc=False):
            ids = [s for s in per[a] if s in per[b] and flt(per[a][s]) and not (skip_trunc and (per[a][s]["trunc"] or per[b][s]["trunc"]))]
            dd = collections.defaultdict(list)
            for s in ids:
                dd[per[a][s]["uid"]].append(per[a][s][key] - per[b][s][key])
            return an.fmt(an.boot(dd), True) if ids else "n/a", len(ids), ids
        print("paired differences (first minus second): n; all | without sessions truncated in either arm; calls; cost r=0.05 (SUM with its write cost in the last column of the table above)")
        for a, b in PAIRS[fam]:
            if a not in per or b not in per:
                continue
            h, n, ids = contrast(a, b, "hit")
            hx, nx, _ = contrast(a, b, "hit", skip_trunc=True)
            cl = contrast(a, b, "calls")[0]
            cs = contrast(a, b, "costw")[0]
            resc = sum(per[a][s]["hit"] and not per[b][s]["hit"] for s in ids)
            harm = sum(per[b][s]["hit"] and not per[a][s]["hit"] for s in ids)
            print(f"  {a} - {b}: n={n} hit {h} | n={nx} {hx}; calls {cl}; cost {cs}; rescue {resc}, harm {harm}")
        if fam == "C":
            for lab, flt in (("drifting users", lambda m: m["drift"]), ("stable users", lambda m: not m["drift"])):
                print(f"  -- {lab}: hit by arm: " + ", ".join(f"{a} {an.fmt(an.boot({u: [m['hit'] for m in per[a].values() if m['uid'] == u and flt(m)] for u in {m['uid'] for m in per[a].values() if flt(m)}}))}" for a in ARMS[fam] if a in per))
                for a, b in (("APP", "EXP"), ("APP", "OVR"), ("EXP", "OVR"), ("APP", "FOR"), ("APP", "N")):
                    if a in per and b in per:
                        print(f"     {a} - {b}: {contrast(a, b, 'hit', flt)[0]} (n={contrast(a, b, 'hit', flt)[1]})")
        else:
            for g in (1, 3, 8):
                print(f"  -- gap {g} days: " + ", ".join(f"{a} hit {sum(m['hit'] for m in per[a].values() if m['gap'] == g) / max(1, sum(1 for m in per[a].values() if m['gap'] == g)):.2f} calls {sum(m['calls'] for m in per[a].values() if m['gap'] == g) / max(1, sum(1 for m in per[a].values() if m['gap'] == g)):.2f}" for a in ARMS[fam] if a in per))
                for a, b in (("QAT", "QA"),) + ((("QA", "RAW"),) if fam == "A" else ()):
                    if a in per and b in per:
                        print(f"     {a} - {b} hit: {contrast(a, b, 'hit', lambda m, g=g: m['gap'] == g)[0]} (n={contrast(a, b, 'hit', lambda m, g=g: m['gap'] == g)[1]})")
            alw = sum(1 for s in SC[fam].values() if s["drift"]) / len(SC[fam])
            print(f"  baselines: always trust the saved answer is right in {1 - alw:.3f} of scenarios; always ask/check in {alw:.3f}" if fam == "A" else f"  baseline: always trust the saved answer is right in {1 - alw:.3f}; always call the tool is right whenever the tool is right (1.000)")


def selftest():
    assert score("C", dict(target="x"), dict(item="x"), None)["hit"] == 1.0
    assert score("A", dict(drift=True, picked="p"), dict(act="ask"), None)["hit"] == 1.0
    assert score("A", dict(drift=False, picked="p"), dict(act="check", item="p"), dict(act="order", item="p"))["hit"] == 1.0
    assert score("B", dict(current=10), dict(act="answer", price=10.2), None)["hit"] == 1.0
    print("selftest ok")


if __name__ == "__main__":
    selftest()
    if "--selftest" in sys.argv or len(sys.argv) < 2:
        sys.exit(0)
    main(pathlib.Path(sys.argv[1]))
