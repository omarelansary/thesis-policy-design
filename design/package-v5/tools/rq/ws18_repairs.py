"""WS18: what each repair of version 4 did, against version 3 today and its old runs. Offline.
 1 missing tools: needed tools in the start list, reached although not in it  2 refused ids: next steps, end with a success of the same call
 3 extra prediction: cost, needed tools it brought in  4 stops: what the agent did next, end of the task"""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W, ws17_census as C, ws18_bill as BL
need = {t: s for t, (s, n) in C.need().items()}; Q = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/rq/ws18/"; OK = {(o["m"], o["arm"], o["t"]): o["ok"] for o in json.load(open(Q + "live-result.json"))}; H = {}
for f in glob.glob(f"{W.L}sc*-m18*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l:
            d = json.loads(l); last = d if d["input"].get("tools") else last
    if not last: continue
    ms = last["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); K = {}; ev = []
    for q in ms[i:]:
        if q["role"] == "assistant":
            for c in q.get("tool_calls") or []: K[c["id"]] = (*W.inner(c), c["function"]["name"], c["function"]["arguments"] or "")
        elif q["role"] == "tool":
            n, a, o, raw = K.get(q.get("tool_call_id"), ("?", {}, "?", "")); x = str(q["content"]); ev.append((C.opened(n, raw) if n == "tools__gather" else n, a, o, x, x.startswith(("Execution failed", "error", "Not run")) or "Traceback" in x[:200]))
    tag = f.split("runs-ws18/")[1]; H[tag[2:4], re.search(r"m\d_rabk", tag)[0], f.split("/tasks/")[1].split("/")[0]] = ({x["function"]["name"] for x in last["input"]["tools"]}, ev)
print("1 and 3. needed tools (used in every solved run of the task, 2 or more solved runs known)")
for m in ("ds", "gl", "gp"):
    for a in ("m4_rabk", "m3_rabk"):
        n = st = re_ = mi = 0; full = 0; var = collections.Counter()
        for (x, b, t), (names, ev) in H.items():
            if (x, b) != (m, a) or t not in need: continue
            u = {e[0] for e in ev if not e[4]}; s = need[t]; n += len(s); st += len(s & names); re_ += len((s - names) & u); mi += len(s - names - u); full += s <= names; var[t[-1]] += s <= names
        print(f"   {m} {a}: needed {n}, in the start list {st}, not in it but used {re_}, not in it and never used {mi} | tasks with a complete start list {full} (by variant {dict(sorted(var.items()))}) | predictor cost per task {sum(BL.R[m, a, t][k] for (x, b, t) in H if (x, b) == (m, a) for k in ('pred new', 'pred cached', 'pred out')) / 60:.0f}")
print("2. refused ids")
for m in ("gl", "gp"):
    for a in ("m4_rabk", "m3_rabk"):
        r = collections.Counter()
        for (x, b, t), (names, ev) in H.items():
            if (x, b) != (m, a): continue
            for i, e in enumerate(ev):
                if e[4] and re.search(r"The given [a-z_ ]+ does not (exist|belong)|with id [^ ]+ does not exist", e[3]): r["refused"] += 1; r["next call is a listing call"] += bool(i + 1 < len(ev) and re.search(r"__(show|search)_", ev[i + 1][0])); r["same tool succeeds later"] += any(z[0] == e[0] and not z[4] for z in ev[i + 1:])
        print("  ", m, a, dict(r))
print("4. stops, and actions that cannot be undone without a look in version 3")
S = collections.Counter()
for (m, a, t), (names, ev) in sorted(H.items()):
    if a == "m4_rabk":
        for i, e in enumerate(ev):
            if e[3].startswith("Not run yet."):
                j = next((k for k in range(i + 1, len(ev)) if ev[k][0] == e[0]), None); mid = [z[0].split("__")[1] for z in ev[i + 1:j] if not z[4]] if j else [z[0] for z in ev[i + 1:]]; ch = [z for z in mid if re.match(r"(delete|clear|remove|update|add|move)", z)]
                k = "changed the items first" if ch else "looked further, then the same" if mid and j else "called it again at once" if j else "did not call it again"; S[m, e[0].split("__")[1], k, "solved" if OK[m, a, t] else "failed"] += 1
    else:
        lk = ""
        for n, b, o, x, bad in ev:
            if n in W.ST and not bad and not any(z in lk for z in ([W.ST[n]] if isinstance(W.ST[n], str) else W.ST[n])): S[m, n.split("__")[1], "VERSION 3: ran without a look", "solved" if OK[m, a, t] else "failed"] += 1
            lk += " " + n + " " + json.dumps(b)
for k, v in sorted(S.items()): print("  ", *k, v)
