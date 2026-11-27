"""D6 (AUTH-067): how often does a test session of ATRBench need a tool that the SAME persona's earlier (learning) sessions used, against other personas' learning sessions as a placebo?
Offline, free, no model: reads the released episodes (data/personas/*/episodes/*.json, downloaded read-only into design/package-v5/inputs/pilot/local/d6/atrbench/). Counts only.
Definitions: tools used in a persona's learning sessions = union of `expected_tools` and the tool names of `gold_trajectory`; the gold tool of a test session = `labels.task_success.required_actions[0].tool`;
'offered' = the tools of the session's `local_env.tools`. Rules whose evidence is in the learning sessions ('signal') are separated from those without ('zero signal'), because recurrence of the former is partly by construction.
Run: python3 -I design/package-v5/tools/d6_atrbench_recurrence.py"""
import glob, json, statistics as st
N = "design/package-v5/inputs/pilot/local/d6/atrbench/"
eps = [json.load(open(f)) for f in sorted(glob.glob(N + "data/personas/*/episodes/*.json"))]
def tname(t): return t["name"] if isinstance(t, dict) and "name" in t else (t if isinstance(t, str) else None)
L, rows = {}, []
for e in eps:
    used = set()
    for s in e["learning_sessions"]:
        used |= set(s.get("expected_tools") or [])
        used |= {x["tool"] for x in s.get("gold_trajectory") or [] if isinstance(x, dict) and "tool" in x}
    L[e["persona_id"]] = used
allt = set().union(*L.values())
for e in eps:
    sig = set(e["metadata"].get("actual_signal_overlap_rules") or [])
    for t in e["test_sessions"]:
        g = t["labels"]["task_success"]["required_actions"][0]["tool"]
        offered = t["local_env"].get("tools") or []
        off = {tname(x) for x in offered} - {None}
        rows.append(dict(p=e["persona_id"], g=g, signal=t["rule_id"] in sig, offered=len(off) or None, in_off=g in off))
n = len(rows); print(f"personas {len(eps)} | test sessions {n} | distinct tools used in any learning session {len(allt)} | median tools per persona's learning sessions {st.median(len(v) for v in L.values())}")
def rates(sel, lab):
    sel = list(sel)
    if not sel: print(lab, "none"); return
    own = sum(r["g"] in L[r["p"]] for r in sel) / len(sel)
    others = [sum(r["g"] in L[q] for r in sel if q != r["p"]) / sum(1 for r in sel if q != r["p"]) for q in L]      # placebo: every other persona's set, one at a time (mean over the other personas)
    plc = st.mean(sum(r["g"] in L[q] for q in L if q != r["p"]) / (len(L) - 1) for r in sel)
    size_own = st.mean(len(L[r["p"]]) for r in sel); size_oth = st.mean(len(L[q]) for q in L)
    print(f"{lab:34s} n={len(sel):3d} | gold tool in the SAME persona's earlier tools: {own:.2f} | in another persona's: {plc:.2f} | mean set size own {size_own:.1f} (placebo sets {size_oth:.1f}) | chance if a random tool of {len(allt)}: {size_own/len(allt):.2f}")
rates(rows, "all test sessions"); rates([r for r in rows if r["signal"]], "rule with evidence in learning"); rates([r for r in rows if not r["signal"]], "rule with no evidence (zero signal)")
offs = [r["offered"] for r in rows if r["offered"]]; print(f"tools offered per test session: median {st.median(offs) if offs else None}, gold tool among them: {sum(r['in_off'] for r in rows)}/{n}")
