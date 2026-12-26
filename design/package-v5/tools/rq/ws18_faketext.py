"""WS18: steps in which the model writes a call or a 'function result' as text and sends no call; per version and model, in all stored logs of WS14, WS15 and WS18. Offline."""
import collections, glob, json, multiprocessing as mp, re
L = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"
def one(f):
    n = 0
    for l in open(f):
        if "function_result" not in l: continue
        d = json.loads(l); o = d.get("output") or {}
        if not o.get("choices"): continue
        m = o["choices"][0]["message"]
        if not m.get("tool_calls") and "<function_result" in (m.get("content") or ""): n += 1
    p = f.split("/"); i = p.index("local"); tag = p[i + 2]; return p[i + 1][5:], tag[2:4], re.search(r"-((?:m\d|pol|a1)[a-z_]*)-p", tag)[1], f.split("/tasks/")[1].split("/")[0], n
if __name__ == "__main__":
    F = [f for r in ("runs-ws14", "runs-ws15", "runs-ws18") for f in glob.glob(f"{L}{r}/sc*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")]
    with mp.get_context("fork").Pool(2) as p: O = p.map(one, F, chunksize=20)
    C = collections.defaultdict(lambda: [0, 0, 0])
    for r, m, a, t, n in O: z = C[r, m, a]; z[0] += 1; z[1] += n > 0; z[2] += n
    print("set, model, version: runs, runs with it, steps"); [print("  ", *k, C[k]) for k in sorted(C) if C[k][1] or k[1] == "gl"]
