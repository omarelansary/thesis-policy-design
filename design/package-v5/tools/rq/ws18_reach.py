"""WS18: needed tools and the way to them, versions 4 and 3 on the same 60 tasks. For every needed tool: in the start list / only its name in view / nowhere in view; and used, searched for, or never. Offline; needs the stored requests."""
import collections, contextlib, glob, io, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq")
with contextlib.redirect_stdout(io.StringIO()): import ws18_repairs as R
import ws18_faults as W
T = collections.defaultdict(collections.Counter); RUN = collections.defaultdict(lambda: collections.defaultdict(set)); CASE = []
for f in glob.glob(f"{W.L}sc*-m18*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl"):
    tag = f.split("runs-ws18/")[1]; m = tag[2:4]; a = re.search(r"m\d_rabk", tag)[0]; t = f.split("/tasks/")[1].split("/")[0]
    if t not in R.need or (m, a, t) not in R.H: continue
    D = [json.loads(l) for l in open(f) if "Real Task Instruction" in l]; D = [d for d in D if d["input"].get("tools") and (d.get("output") or {}).get("choices")]
    if not D: continue
    desc = next((x["function"]["description"] for x in D[0]["input"]["tools"] if x["function"]["name"] == "tools__search"), ""); names, ev = R.H[m, a, t]; used = {e[0] for e in ev if not e[4]}; tried = {e[0] for e in ev}
    said = " ".join(str(d["output"]["choices"][0]["message"].get(k) or "") for d in D for k in ("reasoning_content", "reasoning", "content")); sr = [e for e in ev if e[2] == "tools__search"]; res = " ".join(e[3] for e in sr)
    for n in R.need[t]:
        w = "in the start list" if n in names else "name in view" if n + "(" in desc else "not in view"; u = "used" if n in used else "tried, refused" if n in tried else "found by search, not used" if n in res else "searched, not found" if sr else "never searched"
        T[m, a, w][u] += 1
        if u != "used": RUN[m, a][w].add(t); CASE.append((m, a, t, n, w, u, len(sr), bool(re.search(r"(no|not|isn't|without)[^.]{0,40}(function|API|tool|endpoint)[^.]{0,40}(for|to|list|exist|avail|provided)", said))))
if __name__ == "__main__":
    for k in sorted(T): print(*k, dict(T[k]))
    print("runs that never use a needed tool, by where the tool was"); [print("  ", *k, {w: len(s) for w, s in v.items()}, "any", len(set().union(*v.values()))) for k, v in sorted(RUN.items())]
    print("gpt-oss, version 4, tool not in the start list and never used:"); [print("  ", *c[2:]) for c in CASE if c[0] == "gp" and c[1] == "m4_rabk" and c[4] != "in the start list"]
    print("in the start list and never used, by tool:"); [print("  ", a, collections.Counter(c[3] for c in CASE if c[0] == "gp" and c[1] == a and c[4] == "in the start list").most_common(9)) for a in ("m4_rabk", "m3_rabk")]
    print("listing: apps in it"); 
