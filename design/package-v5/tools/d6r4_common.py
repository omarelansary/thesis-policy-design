"""D6 round 4: per-session table for the FreeInference analyses (Q1, Q2, selection, recurrence). stdlib only; aggregates only are ever printed; the table itself is written to the git-ignored local/ folder and holds per-session numbers, account ids as in the data and tool names (never printed, never committed).
Null policy: the per-provider rule of round 3c ('prov'); dropped requests are excluded from every bill sum.
Per session (top-level and nested records both written; analyses use top-level sessions for 'session start' questions):
  identity/time: uid, harness, wk (index of the weekly file, 0..15), start_ms, end_ms, top (bool), L (requests), n (requests kept under the policy)
  start-of-session features (first request): model, prov, D0 (tool-definition tokens), n0 (exposed names), sys0, user0 (role tokens), p0, cs0 (cached share of the prompt, None if dropped)
  outcomes: U (distinct tool names called), Nx (distinct exposed names, 'other' excluded), Nu (exposed names never called), bill, defbill, S_static (definitions bill of never-called names, equal weight per name = the hindsight static-subset saving), S_append (definitions bill of names not yet called at that request: append-only exposure), evn (tool_definitions change events), evloss (their cache loss in bill units), ncalls
  pre: per exposed name, the definitions bill carried before its first call (all of it if never called); bbar: mean request bill
  first-call positions: fc = list of request indexes of each distinct tool's first call; names = called tool names (local file only)
Run (builds the local file): python3 -I design/package-v5/tools/d6r4_common.py"""
import glob
import json
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3c_fi_common import R, W, walk, bill_of, dtok  # noqa: F401
from d6r3b_fi_common import SLIM

OUT = "design/package-v5/inputs/pilot/local/d6r4/sessions.jsonl"


def build(policy="prov"):
    rows = []
    for wk, fn in enumerate(sorted(glob.glob(SLIM))):
        for line in open(fn):
            s = json.loads(line)
            reqs = s["reqs"]
            if not reqs:
                continue
            q0 = reqs[0]
            rt0 = q0.get("rt") or {}
            first_call = {}
            ncalls = 0
            for i, q in enumerate(reqs):
                for t in q["tc"]:
                    if t and t[0]:
                        ncalls += 1
                        first_call.setdefault(t[0], i)
            exposed = set()
            for q in reqs:
                exposed |= {x for x in (q["defs"] or []) if x != "other"}
            called_exp = {k for k in first_call if k in exposed}
            Ds = sorted(dtok(q) for q in reqs if dtok(q) > 0)
            pre = {}  # exposed name -> definitions cost carried before its first call (never-called: all of it), equal weight per name
            bill = defbill = s_static = s_append = evloss = 0.0
            nkept = evn = 0
            cs0 = None
            for i, q, prev, gap, ca in walk(s, policy):
                if ca is None:
                    continue
                nkept += 1
                b = bill_of(q, ca)
                D = dtok(q)
                dc = min(ca, D)
                d = dc * R + (D - dc) * W
                bill += b
                defbill += d
                names = [x for x in (q["defs"] or []) if x != "other"]
                if names:
                    w_ = d / len(names)
                    for x in names:
                        if (x not in first_call) or first_call[x] > i:
                            pre[x] = pre.get(x, 0.0) + w_
                    never = sum(1 for x in names if x not in first_call)
                    notyet = sum(1 for x in names if (x not in first_call) or first_call[x] > i)
                    s_static += d * never / len(names)
                    s_append += d * notyet / len(names)
                if i == 0 and q["p"]:
                    cs0 = ca / q["p"]
                m = q.get("mut")
                if m and m.get("cause") == "tool_definitions":
                    evn += 1
                    if prev is not None and prev["p"] is not None:
                        pca = min(prev["ca"], prev["p"]) if prev["ca"] is not None else 0
                        evloss += max(0, pca - ca) * (W - R)
            rows.append({"uid": s["uid"], "harness": s["harness"], "wk": wk, "start": s["start"] or (q0["s"] or 0), "end": s["end"] or (reqs[-1]["e"] or 0), "top": s["parent"] is None, "L": len(reqs), "n": nkept,
                         "model": q0["model"], "prov": q0["prov"], "D0": dtok(q0), "Dmin": Ds[0] if Ds else 0, "Dmax": Ds[-1] if Ds else 0, "Dmed": Ds[len(Ds) // 2] if Ds else 0, "n0": len([x for x in (q0["defs"] or []) if x != "other"]), "sys0": rt0.get("system") or 0, "user0": rt0.get("user") or 0, "p0": q0["p"], "cs0": cs0,
                         "U": len(first_call), "Nx": len(exposed), "Nu": len(exposed - called_exp), "bill": bill, "defbill": defbill, "S_static": s_static, "S_append": s_append, "evn": evn, "evloss": evloss, "ncalls": ncalls,
                         "pre": {k: round(v, 1) for k, v in pre.items()}, "bbar": (bill / nkept) if nkept else 0.0, "fc": sorted(first_call.values()), "names": sorted(first_call), "exposed": sorted(exposed)})
    return rows


def main():
    rows = build()
    with open(OUT, "w") as f:
        for r in rows:
            f.write(json.dumps(r, separators=(",", ":")) + "\n")
    top = [r for r in rows if r["top"]]
    print(f"records {len(rows)} (top-level {len(top)}); accounts {len({r['uid'] for r in rows})}; weeks {len({r['wk'] for r in rows})}; requests kept {sum(r['n'] for r in rows)}; bill {sum(r['bill'] for r in rows):.4e}")


def load():
    return [json.loads(l) for l in open(OUT)]


if __name__ == "__main__":
    main()
