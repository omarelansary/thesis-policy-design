"""Tally the environment messages returned by amazon__place_order calls, per model and arm; and the 'add a new payment card' workaround. Offline."""
import json, os, re, collections
HERE = os.path.dirname(os.path.abspath(__file__)); WS6 = os.path.dirname(HERE); PKG = os.path.dirname(os.path.dirname(os.path.dirname(WS6)))
BLK = re.compile(r"### Environment Interaction (\d+(?:\.\d+)?)\n-+\n```python\n(.*?)\n```\n\n```\n(.*?)\n```", re.S)
tp = [json.loads(l) for l in open(os.path.join(WS6, "data", "taskpasses.jsonl"))]
msgs = collections.defaultdict(collections.Counter); work = collections.defaultdict(lambda: [0, 0, 0, 0]); ex = {}
for r in tp:
    f = os.path.join(PKG, r["folder"], "experiments", "outputs", os.path.basename(r["folder"]), "tasks", r["task"], "logs", "environment_io.md")
    blocks = BLK.findall(open(f, errors="replace").read())
    po = [(c, o) for _, c, o in blocks if c.startswith("print(amazon__place_order(")]
    if not po: continue
    k = (r["model"], r["arm"])
    for c, o in po:
        if o.startswith("Execution failed"):
            m = re.search(r'"message":"([^"]*)"', o); s = (m.group(1) if m else o[-120:].replace("\n", " "))[:90]
            s = re.sub(r"\d+", "N", s)
        elif "Successfully placed" in o: s = "SUCCESS"
        else: s = "other: " + o[:60].replace("\n", " ")
        msgs[k][s] += 1
    added = any(c.startswith("print(amazon__add_payment_card(") and "Added payment card" in o for _, c, o in blocks)
    ok = any("Successfully placed" in o for c, o in po)
    w = work[k]; w[0] += 1; w[1] += ok; w[2] += added; w[3] += (added and ok)
    if ok and not added: pass
for k in sorted(msgs):
    print(k, "tasks with place_order:", work[k][0], "any success:", work[k][1], "added a new card:", work[k][2], "added card and succeeded:", work[k][3])
    for s, n in msgs[k].most_common(6): print("    ", n, s)
