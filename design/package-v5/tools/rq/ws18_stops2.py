"""INT-T-226: correction of ws18_stops.py, which counted a cart as corrected if anything was removed at ANY later time. Here: was a foreign product removed BEFORE the order went through? Every stop before an order, version 4 (60 test tasks and the trial). Offline."""
import collections, contextlib, io, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
with contextlib.redirect_stdout(io.StringIO()): import ws18_repairs as R
T = collections.Counter()
for (m, a, t), (names, ev) in sorted(R.H.items()):
    add = set()
    for i, (n, b, o, x, bad) in enumerate(ev):
        if n.endswith("__add_product_to_cart") and not bad: add.add(b.get("product_id"))
        if n != "amazon__place_order" or not x.startswith("Not run yet."): continue
        f = [int(z) for z in re.findall(r'"product_id":(\d+)', x) if int(z) not in add]; j = next((k for k in range(i + 1, len(ev)) if ev[k][0] == n and not ev[k][4] and not ev[k][3].startswith("Not run")), None)
        rem = [z[0].split("__")[-1] for z in ev[i + 1:j] if not z[4] and (re.match("delete|clear|remove|update|move", z[0].split("__")[-1]) or z[1].get("clear_cart_first"))]
        k = "nothing foreign" if not f else "foreign, removed before the order" if rem else "foreign, ordered with them" if j else "foreign, never ordered"; T[m, k, "solved" if R.OK.get((m, a, t)) else "failed"] += 1
        if f: print(m, t, "foreign", len(f), "|", k, rem[:4], "|", "solved" if R.OK.get((m, a, t)) else "failed")
for k, v in sorted(T.items()): print("  ", *k, v)
