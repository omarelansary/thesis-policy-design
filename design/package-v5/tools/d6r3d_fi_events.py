"""D6 round 3d, item 1: which tool-definition event count is right (round 3's 4,495 against round 3b/3c's 4,554), and harness rates under named denominators.
Definitions compared (all on request records of cause 'tool_definitions' in the slim FreeInference data, all 16 weeks, top-level and nested sessions):
  F_all   = cause tool_definitions, any transition value (rounds 3b, 3c).
  F_mut   = cause tool_definitions AND transition == 'mutation' (round 3, d6r3_fi_analyze.py line 115).
  F_mut_prev = F_mut and a predecessor in the same session record (round 3's toolmut_n).
Prints: counts, the transition values of the extra events, loss as share of the pooled bill under each definition (null = 0 for both numerator and denominator, as round 3; min(cached, prompt)), harness rates per 1,000 requests under three denominators.
Run: python3 -I design/package-v5/tools/d6r3d_fi_events.py"""
import collections
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import R, W, sessions


def main():
    cnt = collections.Counter()
    trans = collections.Counter()
    extra_trans = collections.Counter()
    first_in_session = collections.Counter()
    nested = collections.Counter()
    per_h = {k: collections.Counter() for k in ("all", "pnn", "top")}
    ev_h = {k: collections.Counter() for k in ("F_all", "F_mut")}
    sess_rate = collections.defaultdict(list)   # harness -> per-session event rate (sessions of >= 2 requests)
    acc_ev = collections.defaultdict(lambda: collections.defaultdict(lambda: [0, 0]))  # harness -> account -> [events, requests]
    nsess_h = collections.Counter()
    loss = {k: 0.0 for k in ("F_all", "F_mut", "F_mut_prev_round3")}
    loss_ca_unmin = 0.0
    bill = 0.0
    nreq = 0
    nsess = nnested = 0
    for s in sessions():
        h = s["harness"]
        nsess += 1
        top = s["parent"] is None
        if not top:
            nnested += 1
        prev = None
        nsess_h[h] += 1
        ne = sum(1 for q in s["reqs"] if (q.get("mut") or {}).get("cause") == "tool_definitions")
        if len(s["reqs"]) >= 2:
            sess_rate[h].append(ne / len(s["reqs"]))
        acc_ev[h][s["uid"]][0] += ne
        acc_ev[h][s["uid"]][1] += len(s["reqs"])
        for q in s["reqs"]:
            nreq += 1
            per_h["all"][h] += 1
            if q["p"] is not None:
                per_h["pnn"][h] += 1
            if top:
                per_h["top"][h] += 1
            p = q["p"] or 0
            ca = q["ca"]
            cc = min(ca, p) if ca is not None else 0
            bill += cc * R + (p - cc) * W + 5 * (q["c"] or 0)
            m = q.get("mut")
            if m and m.get("cause") == "tool_definitions":
                t = m.get("transition")
                trans[t] += 1
                cnt["F_all"] += 1
                ev_h["F_all"][h] += 1
                pca = min(prev["ca"], prev["p"]) if (prev is not None and prev["ca"] is not None and prev["p"] is not None) else 0
                l = max(0, pca - cc) * (W - R) if prev is not None else 0.0
                loss["F_all"] += l
                if prev is None:
                    first_in_session["F_all"] += 1
                if t == "mutation":
                    cnt["F_mut"] += 1
                    ev_h["F_mut"][h] += 1
                    loss["F_mut"] += l
                    if prev is not None:
                        cnt["F_mut_prev"] += 1
                        loss["F_mut_prev_round3"] += l
                else:
                    extra_trans[t] += 1
                if not top:
                    nested[t] += 1
            prev = q
    print(f"session records {nsess} (nested {nnested}); requests {nreq}")
    print("counts:", dict(cnt))
    print("transition value of cause tool_definitions requests:", dict(trans))
    print("events with no predecessor in the session record (F_all):", first_in_session["F_all"])
    print("nested-session events by transition:", dict(nested))
    for k, v in loss.items():
        print(f"loss as share of pooled bill, null = 0, min(cached, prompt), {k}: {100 * v / bill:.2f}%")
    print("\nharness rates per 1,000 requests (events / harness requests): definition x denominator")
    print("harness | requests all | requests with prompt count | top-level requests | F_all (all) | F_all (prompt-count) | F_mut (all) | F_mut (prompt-count) | F_mut (top-level)")
    for h, n in sorted(per_h["all"].items(), key=lambda kv: -kv[1]):
        if n < 5000:
            continue
        a, m = ev_h["F_all"][h], ev_h["F_mut"][h]
        print(f"{h} | {n} | {per_h['pnn'][h]} | {per_h['top'][h]} | {1000 * a / n:.2f} | {1000 * a / per_h['pnn'][h]:.2f} | {1000 * m / n:.2f} | {1000 * m / per_h['pnn'][h]:.2f} | {1000 * m / max(1, per_h['top'][h]):.2f}")
    print("\nother named denominators, events per 1,000 requests: mean of per-session rates (sessions of >= 2 requests) | account-equal mean of per-account rates | events per 1,000 requests excluding each session's first request")
    for h in ("copilot", "codex", "hermes", "pi", "openclaw", "opencode", "kilo", "claude-code"):
        sr = sess_rate[h]
        ar = [v[0] / v[1] for v in acc_ev[h].values() if v[1]]
        print(f"{h} | sessions {nsess_h[h]} | {1000 * sum(sr) / max(1, len(sr)):.2f} | accounts {len(ar)}: {1000 * sum(ar) / max(1, len(ar)):.2f} | {1000 * ev_h['F_all'][h] / max(1, per_h['all'][h] - nsess_h[h]):.2f}")
    print("event counts by harness (F_all / F_mut): " + "; ".join(f"{h} {ev_h['F_all'][h]}/{ev_h['F_mut'][h]}" for h, _ in per_h["all"].most_common() if ev_h["F_all"][h]))


if __name__ == "__main__":
    main()


def per_week():
    """events and requests per slim weekly file (files in sorted order = weeks); round 3 used the first file as the exploration week and the other 15 as confirmation"""
    import glob
    import json
    from d6r3b_fi_common import SLIM
    tot_e = tot_r = 0
    print("\nper weekly file: index | sessions | requests | tool_definitions events")
    rows = []
    for i, fn in enumerate(sorted(glob.glob(SLIM))):
        ns = nr = ne = 0
        for line in open(fn):
            s = json.loads(line)
            ns += 1
            nr += len(s["reqs"])
            ne += sum(1 for q in s["reqs"] if (q.get("mut") or {}).get("cause") == "tool_definitions" and (q["mut"].get("transition") == "mutation"))
        rows.append((i, ns, nr, ne))
        print(f"  {i} | {ns} | {nr} | {ne}")
    e15 = sum(r[3] for r in rows[1:])
    r15 = sum(r[2] for r in rows[1:])
    print(f"first file: requests {rows[0][2]}, events {rows[0][3]}; files 2 to {len(rows)}: sessions {sum(r[1] for r in rows[1:])}, requests {r15}, events {e15} ({100 * e15 / r15:.3f}% of requests); all files: events {sum(r[3] for r in rows)} ({100 * sum(r[3] for r in rows) / sum(r[2] for r in rows):.3f}% of {sum(r[2] for r in rows)})")


if __name__ == "__main__":
    per_week()
