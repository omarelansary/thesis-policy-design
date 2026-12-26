"""INT-T-226: does gpt-oss skip the clock because it takes the date of its own prompt for the date of the task? Runs that need the clock (every solved run of the task used it), version 3 on all 279 tasks (WS14, WS15) and versions 3 and 4 of WS18. Offline.
 real date = the reasoning or an answer names a day or year of the real run (2025, 2026) as today / this year"""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws17_census as C, ws18_faults as W
B = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"; ck = "phone__get_current_date_and_time"; N = {t: s for t, (s, n) in C.need().items() if ck in s}; T = collections.defaultdict(collections.Counter); EX = []
for f in sorted(glob.glob(B + "runs-ws1[458]/*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
    a = re.search(r"m[34]_rabk", f); t = f.split("/tasks/")[1].split("/")[0]
    if not a or t not in N: continue
    D = [json.loads(l) for l in open(f) if "Real Task Instruction" in l]; D = [d for d in D if d["input"].get("tools") and (d.get("output") or {}).get("choices")]
    if not D: continue
    w = f.split("/runs-")[1][:4]; m = f.split("/runs-")[1].split("/")[1][2:4]; names = {x["function"]["name"] for x in D[-1]["input"]["tools"]}; O = [d["output"]["choices"][0]["message"] for d in D]; used = any(W.inner(c)[0] == ck for o in O for c in o.get("tool_calls") or [])
    say = " ".join(re.sub(r"\s+", " ", str(o.get("reasoning_content") or o.get("reasoning") or "") + " " + str(o.get("content") or "")) for o in O); h = re.search(r"[^.]{0,90}\b202[56]\b[^.]{0,60}", say)
    try: ok = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]["success"]
    except (OSError, KeyError): continue
    k = (m, a[0] + " " + ("WS18" if w == "ws18" else "279 tasks"), "clock in the list" if ck in names else "clock not in the list", "used" if used else "not used"); T[k]["runs"] += 1; T[k]["solved"] += bool(ok); T[k]["names a real-world year as now"] += bool(h)
    if h and m == "gp" and not used: EX.append((t, ok, h[0][:170]))
for k in sorted(T): print(*k, dict(T[k]))
print("examples", len(EX)); [print("  ", *e) for e in EX[:9]]
