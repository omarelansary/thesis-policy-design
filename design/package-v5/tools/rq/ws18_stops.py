"""WS18: every stop before an order in version 4: products in the cart that the agent did not add in this task, what it did next, end of the task; and the same for version 3's orders. Offline."""
import collections, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_repairs as R
T = collections.Counter()
for (m, a, t), (names, ev) in sorted(R.H.items()):
    add = set(); shown = None
    for i, (n, b, o, x, bad) in enumerate(ev):
        if n.endswith("__add_product_to_cart") and not bad: add.add(b.get("product_id"))
        if n != "amazon__place_order": continue
        if x.startswith("Not run yet."):
            ids = [int(z) for z in re.findall(r'"product_id":(\d+)', x)]; shown = [z for z in ids if z not in add]; nx = [(z[0].split("__")[-1], "refused" if z[4] else "ok") for z in ev[i + 1:i + 5]]
            print(m, t, "cart", len(ids), "products, foreign", len(shown), "| cut" if "(cut)" in x else "|", "next", nx, "|", "solved" if R.OK[m, a, t] else "failed"); T[m, "foreign items" if shown else "nothing foreign", "removed something" if any(re.match("delete|clear|remove|update", z[0].split("__")[-1]) for z in ev[i + 1:]) else "left as it was", "solved" if R.OK[m, a, t] else "failed"] += 1
for k, v in sorted(T.items()): print("  ", *k, v)
