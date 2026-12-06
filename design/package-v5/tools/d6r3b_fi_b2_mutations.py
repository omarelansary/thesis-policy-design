"""D6 round 3b, B2: anatomy of the tool-definition changes (cause 'tool_definitions') in the FreeInference trace; descriptive.
For each such request with a predecessor in the same session record: the type of change from the exposed-name lists (add-only, remove-only, add+remove, same names with a different definition size); the cache retained (cached tokens over the previous prompt), by type, harness and idle gap; and the cost of the loss under two denominators: the whole bill (as R3-R1: output x5 included) and the INPUT cost only (the independent cache-replay researcher's denominator). Loss = max(0, previous cached - cached) x (w - r), only where both counts are non-null (R3-R1 convention); a second line counts null-cached mutation requests as total loss of the previous cached amount (upper bound).
The dataset lists names in sorted order, so the position of a changed tool in the real prompt is NOT observable here; what is observable is how much of the previous cache the provider retained.
Run: python3 -I design/package-v5/tools/d6r3b_fi_b2_mutations.py"""
import collections
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import R, W, sessions, dtok, boot_ratio, fmt


def main():
    ev = []  # (type, harness, uid, gap_s, prev_p, prev_ca, ca, p, loss_nonnull)
    bill = inp = 0.0
    nreq = 0
    per_h_req = collections.Counter()
    acc_bill = collections.defaultdict(lambda: [0.0, 0.0])
    acc_inp = collections.defaultdict(lambda: [0.0, 0.0])
    loss_acc = collections.defaultdict(lambda: [0.0, 0.0])      # vs bill
    loss_acc_inp = collections.defaultdict(lambda: [0.0, 0.0])  # vs input cost
    loss_acc_up = collections.defaultdict(lambda: [0.0, 0.0])   # null as total loss, vs bill
    for s in sessions():
        u, h = s["uid"], s["harness"]
        prev = None
        for q in s["reqs"]:
            p = q["p"]
            if p is None:
                prev = q
                continue
            ca = q["ca"]
            cc = min(ca, p) if ca is not None else 0
            b_in = cc * R + (p - cc) * W
            b = b_in + 5 * (q["c"] or 0)
            bill += b
            inp += b_in
            acc_bill[u][1] += b
            acc_inp[u][1] += b_in
            loss_acc[u][1] += b
            loss_acc_inp[u][1] += b_in
            loss_acc_up[u][1] += b
            nreq += 1
            per_h_req[h] += 1
            m = q.get("mut")
            if prev is not None and m and m.get("cause") == "tool_definitions" and prev["p"] is not None:
                A, B = set(prev["defs"] or []), set(q["defs"] or [])
                if B > A:
                    ty = "add-only"
                elif B < A:
                    ty = "remove-only"
                elif A == B:
                    ty = "same names, other size"
                else:
                    ty = "add and remove"
                gap = max(0.0, (q["s"] - prev["e"]) / 1000.0) if (q["s"] and prev["e"]) else 0.0
                pca = min(prev["ca"], prev["p"]) if prev["ca"] is not None else None
                nn = ca is not None and pca is not None
                loss = max(0.0, pca - cc) * (W - R) if nn else 0.0
                up = max(0.0, pca - cc) * (W - R) if (pca is not None) else 0.0
                loss_acc[u][0] += loss
                loss_acc_inp[u][0] += loss
                loss_acc_up[u][0] += up if ca is not None else (pca or 0) * (W - R)
                ev.append((ty, h, u, gap, prev["p"], pca, (min(ca, p) if ca is not None else None), p, nn))
            prev = q
    n = len(ev)
    print(f"requests {nreq}; tool-definition change events {n} ({n / nreq:.4f} of requests); events with both cached counts non-null {sum(1 for e in ev if e[8])}")
    print(f"cost of the loss, share of the whole bill: {fmt(boot_ratio(loss_acc), True)}; share of the INPUT cost only: {fmt(boot_ratio(loss_acc_inp))}; upper bound with null cached counted as total loss: {fmt(boot_ratio(loss_acc_up))}")
    for lab, test in (("all gaps", lambda e: True), ("gap under 30 s", lambda e: e[3] < 30), ("gap 30 s or more", lambda e: e[3] >= 30)):
        sub = [e for e in ev if test(e)]
        print(f"\n== by type, {lab} ==")
        for ty in ("add-only", "remove-only", "add and remove", "same names, other size"):
            es = [e for e in sub if e[0] == ty]
            ok = [e for e in es if e[8] and e[4]]
            if not es:
                continue
            ret = sorted((min(e[6], e[4]) / e[4]) for e in ok if e[4] > 0)
            lost = sum(max(0.0, e[5] - e[6]) for e in ok)
            print(f"  {ty}: events {len(es)} ({len(es) / max(1, len(sub)):.2f}); non-null {len(ok)}; cached retained of the previous prompt: median {ret[len(ret) // 2] if ret else float('nan'):.2f}, p25 {ret[len(ret) // 4] if ret else float('nan'):.2f}, p75 {ret[3 * len(ret) // 4] if ret else float('nan'):.2f}; share of events retaining under 0.2: {sum(1 for x in ret if x < 0.2) / max(1, len(ret)):.2f}; tokens lost per event: {lost / max(1, len(ok)):.0f}")
    print("\n== by harness (events with 100 or more; all gaps): events per 1,000 requests | share of events that are remove-only | share of non-null events retaining under 0.2 | loss as share of that harness's whole bill (point) ==")
    hb = collections.defaultdict(float)
    for s in sessions():
        for q in s["reqs"]:
            if q["p"] is not None:
                cc = min(q["ca"], q["p"]) if q["ca"] is not None else 0
                hb[s["harness"]] += cc * R + (q["p"] - cc) * W + 5 * (q["c"] or 0)
    bh = collections.defaultdict(list)
    for e in ev:
        bh[e[1]].append(e)
    for h, es in sorted(bh.items(), key=lambda kv: -len(kv[1])):
        if len(es) < 100:
            continue
        ok = [e for e in es if e[8] and e[4]]
        low = sum(1 for e in ok if min(e[6], e[4]) / e[4] < 0.2) / max(1, len(ok))
        lossh = sum(max(0.0, e[5] - e[6]) * (W - R) for e in ok)
        print(f"  {h}: events {len(es)}; per 1,000 requests {1000 * len(es) / per_h_req[h]:.1f}; remove-only {sum(1 for e in es if e[0] == 'remove-only') / len(es):.2f}; retained under 0.2: {low:.2f}; loss {100 * lossh / hb[h]:.2f}% of its bill")
    # concentration
    cu = collections.Counter(e[2] for e in ev)
    top = sorted(cu.values(), reverse=True)
    print(f"\nconcentration: accounts with at least one event {len(cu)}; top 5 accounts hold {sum(top[:5]) / n:.2f} of events, top 10 {sum(top[:10]) / n:.2f}")


if __name__ == "__main__":
    main()
