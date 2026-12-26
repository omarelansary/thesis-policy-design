"""INT-T-228, exploratory, added after test 2 was read: the step where gpt-oss NOTICES that a tool is missing (its reasoning says so), in the 58 runs that never searched. The first such step per run. Offline part: find and print."""
import collections, glob, json, pickle, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws19_ask as A
S = A.S; s = pickle.load(open(A.TMP, "rb")); T = {t: i["missing"] for m, t, x, a, i in s["giveup"]}
P = re.compile(r"(no (?:direct |specific |such |explicit )?(?:api|function|tool|endpoint)s?\b[^.]{0,60}|not (?:in the |in our |in )?(?:list|listed|provided|available)\b[^.]{0,60}|(?:don't|do not|doesn't|does not) (?:have|see|provide|exist)[^.]{0,30}(?:api|function|tool|endpoint)[^.]{0,40}|there(?:'s| is) no [^.]{0,60}(?:api|function|tool|endpoint))", re.I)
out = []
for t in sorted(T):
    fs = [f for r in ("runs-ws14", "runs-ws15") for f in glob.glob(f"{S.C.L}{r}/sc*gp*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl")] or [f for r in ("runs-ws14", "runs-ws15") for f in glob.glob(f"{S.C.L}{r}/sc*m3_rabk*/experiments/outputs/*/tasks/{t}/logs/lm_calls.jsonl") if '"openai/gpt-oss-120b"' in open(f).read(3000000)[:3000000]]
    for f in fs[:1]:
        L = [json.loads(l) for l in open(f)]; L = [(d["input"], d["output"]["choices"][0]["message"]) for d in L if d.get("output")]
        for i, (x, a) in enumerate(L):
            w = a.get("reasoning_content") or a.get("reasoning") or ""; h = P.search(w)
            if h: out.append((t, i, len(L), x, a, h[0][:110])); break
if __name__ == "__main__":
    pickle.dump(out, open(A.TMP.replace("states", "critical"), "wb")); print("runs", len(T), "with a step that names a missing tool", len(out))
    for t, i, n, x, a, h in out: print("  ", t, f"step {i + 1} of {n}", "|", h.replace("\n", " "), "| missing:", ", ".join(q.split("__")[1] for q in T[t]), "| then:", [S.inner(c)[0] for c in a.get("tool_calls") or []][:2])
