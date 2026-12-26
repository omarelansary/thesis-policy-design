"""INT-T-226: refused repeats that were wrong: 'nothing has been changed since', although a changing call ran earlier in the SAME step (the stop only looks at changes when the step is over). All stored runs of version 3 (WS13 to WS15, WS18) and version 4 (WS18). Offline."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
B = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"; READ = re.compile(r"__(show|search)_|__login$|__(search|gather)$|get_current|_exists$")
N = collections.defaultdict(collections.Counter); RUN = collections.defaultdict(set); L = []
for f in glob.glob(B + "runs-ws1[3-8]/*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
    g = re.search(r"m[34]_rabk|m3_abk", f)
    if not g: continue
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and "Not run: you" in l: last = l
    tag = f.split("/runs-")[1].split("/")[1]; m = tag[2:4]; k = (f.split("/runs-")[1][:4], g[0], m); t = f.split("/tasks/")[1].split("/")[0]; N[k]["runs"] += 1
    if not last: continue
    ms = json.loads(last)["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); res = {q.get("tool_call_id"): str(q["content"]) for q in ms[i:] if q["role"] == "tool"}
    try: ok = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]["success"]
    except (OSError, KeyError): ok = None
    for q in ms[i:]:
        if q["role"] != "assistant": continue
        ch = []
        for c in q.get("tool_calls") or []:
            n = W.inner(c)[0]; r = res.get(c["id"], "")
            if r.startswith("Not run: you made exactly"):
                N[k]["refused reads"] += 1; same = [x for x in ch if x.split("__")[0] == n.split("__")[0]]
                if same: N[k]["wrong"] += 1; RUN[k].add((t, ok)); L.append((*k, t, ok, n, same))
            elif not READ.search(n) and r and not r.startswith(("Execution failed", "error", "Not run")): ch.append(n)
if __name__ == "__main__":
    for k in sorted(N): print(*k, dict(N[k]), "| runs with a wrong refusal", len(RUN[k]), "solved", sum(bool(o) for _, o in RUN[k]))
    for x in L[:14]: print("  ", *x)
