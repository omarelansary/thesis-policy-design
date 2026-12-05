"""D6 round 3c, item 4 (mutation cost, T2 by event type): tool-definition changes (cause 'tool_definitions') by type (add-only, remove-only, add and remove, same names with another size), by idle gap (under 30 s, 30 s or more, under 300 s), under the null policies. Loss = max(0, previous cached - cached) x (W - R) over events with both cached counts defined; denominators: whole bill (output x5 included), input cost only (the replay's denominator), and the same under 'drop the null requests from the denominator' (excl, prov). Also the upper bound with the null current request counted as the total loss of the previous cached amount. Shares of lost tokens by type; events per 1,000 requests by harness; the counts.
Run: python3 -I design/package-v5/tools/d6r3c_fi_mut.py"""
import collections
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3c_fi_common import R, W, sessions, boot_ratio, fmt, walk, bill_of

TYPES = ("add-only", "remove-only", "same names, other size", "add and remove")


def etype(prev, q):
    A, B = set(prev["defs"] or []), set(q["defs"] or [])
    if B > A:
        return "add-only"
    if B < A:
        return "remove-only"
    if A == B:
        return "same names, other size"
    return "add and remove"


def main():
    for pol in ("zero", "excl", "prov"):
        bill = collections.defaultdict(lambda: [0.0, 0.0])      # key -> account -> [loss, bill]
        # keys: ('all'|'lt30'|'lt300'|type, 'bill'|'inp')
        acc = {}
        def A(key):
            if key not in acc:
                acc[key] = collections.defaultdict(lambda: [0.0, 0.0])
            return acc[key]
        den_bill = collections.defaultdict(float)
        den_inp = collections.defaultdict(float)
        lost = collections.Counter()
        nev = collections.Counter()
        nev_ok = collections.Counter()
        ub = collections.defaultdict(float)
        perh_req = collections.Counter()
        perh_ev = collections.Counter()
        up = collections.Counter()
        hb = collections.defaultdict(float)
        hl = collections.defaultdict(float)
        htype = collections.defaultdict(collections.Counter)
        for s in sessions():
            u, h = s["uid"], s["harness"]
            prevca = None   # effective cached of the previous kept request
            pprev = None
            for i, q, prev, gap, ca in walk(s, pol):
                perh_req[h] += 1
                if ca is not None:
                    b = bill_of(q, ca)
                    bi = b - 5 * (q["c"] or 0)
                    den_bill[u] += b
                    hb[h] += b
                    den_inp[u] += bi
                    for k in ("all",):
                        A(("den", "bill"))[u][1] += b
                        A(("den", "inp"))[u][1] += bi
                m = q.get("mut")
                if prev is not None and m and m.get("cause") == "tool_definitions" and prev["p"] is not None:
                    ty = etype(prev, q)
                    g = gap if gap is not None else 0.0
                    perh_ev[h] += 1
                    htype[h][ty] += 1
                    nev[ty] += 1
                    # previous cached under the same policy
                    pca = None
                    if prev["ca"] is not None:
                        pca = min(prev["ca"], prev["p"])
                    else:
                        from d6r3c_fi_common import eff_ca
                        pca = eff_ca(prev, None, s["week"], pol)
                    ok = ca is not None and pca is not None
                    if ok:
                        nev_ok[ty] += 1
                        loss_t = max(0.0, pca - ca)
                        L = loss_t * (W - R)
                        lost[ty] += loss_t
                        hl[h] += L
                        lost[(ty, "lt30")] += loss_t if g < 30 else 0
                        tags = ["all", ty] + (["lt30"] if g < 30 else ["ge30"]) + (["lt300"] if g < 300 else [])
                        for t in tags:
                            A((t, "bill"))[u][0] += L
                            A((t, "inp"))[u][0] += L
                    # upper bound: current null (dropped or zero-with-null) counted as total loss of the previous cached amount
                    if q["ca"] is None and pca is not None:
                        ub[u] += pca * (W - R)
                    elif ok:
                        ub[u] += max(0.0, pca - ca) * (W - R)
        # build ratio dicts
        def ratio(tag, kind):
            d = {}
            for u, v in A((tag, kind)).items():
                d[u] = [v[0], 0.0]
            for u, v in A(("den", kind)).items():
                d.setdefault(u, [0.0, 0.0])[1] = v[1]
            return d
        print(f"\n== null policy: {pol}; events {sum(nev.values())} (add-only {nev['add-only']}, remove-only {nev['remove-only']}, same names {nev['same names, other size']}, add and remove {nev['add and remove']}); events with both cached counts defined {sum(nev_ok.values())} ==")
        for tag, lab in (("all", "all events"), ("lt30", "gap under 30 s"), ("ge30", "gap 30 s or more"), ("lt300", "gap under 300 s")) + tuple((t, "type " + t) for t in TYPES):
            print(f"  loss as share of the whole bill, {lab}: {fmt(boot_ratio(ratio(tag, 'bill')), True)}; of the input cost: {fmt(boot_ratio(ratio(tag, 'inp')), True)}")
        ubd = {u: [ub.get(u, 0.0), den_bill[u]] for u in den_bill}
        print(f"  upper bound (null current request = total loss of the previous cached amount), share of the whole bill: {fmt(boot_ratio(ubd), True)}")
        tl = sum(lost[t] for t in TYPES)
        print("  share of the lost cached tokens by type (events with both counts defined): " + ", ".join(f"{t} {100 * lost[t] / tl:.0f}% ({lost[t] / 1e6:.0f} Mtok; {nev_ok[t]} events)" for t in TYPES))
        print("  by harness (events 100 or more): loss as share of the harness's own bill | events | share of its events that are add-only / remove-only / same names / add and remove: " + "; ".join(f"{h} {100 * hl[h] / hb[h]:.2f}% | {n} | " + "/".join(f"{htype[h][t] / n:.2f}" for t in ("add-only", "remove-only", "same names, other size", "add and remove")) for h, n in perh_ev.most_common() if n >= 100))
        if pol == "zero":
            print("  events per 1,000 requests by harness (events 100 or more): " + ", ".join(f"{h} {1000 * n / perh_req[h]:.2f}" for h, n in perh_ev.most_common() if n >= 100))
            print(f"  events per 1,000 requests, all harnesses: {1000 * sum(perh_ev.values()) / sum(perh_req.values()):.2f}")


if __name__ == "__main__":
    main()
