"""Per-task AppWorld vectors for the D6 round-3b power and variance work (AUTH-071 amendment 1, R3-A2; the lead; read-only on the run logs).
Run from the repository root:  python3 -I design/package-v5/tools/extract_aw_vectors.py
Reads (never writes) design/package-v5/inputs/pilot/local/runs, runs-scads, runs-d5 with the same collectors and counting rules as the committed analyses
(groupb_analyze.collect, d4_analyze.collect_scads, d5_analyze.collect, a copy of deepseek_analyze.collect): a task counts only if it is done (recorded without an
exception other than the per-task cost stop) and, where success is stored, scored. Writes design/package-v5/inputs/d6/aw-vectors/aw-per-task-vectors.csv.
Content-free: ids, pass/fail, token counts, request counts. Task ids of the 57 main-study tasks are kept; ids of any other task set (the D5 held-out split) are replaced
by a salted hash so they are not published. No task text, no model output. D5 stores no per-task success (evaluation.json has only n_pass): `passed` is blank there.
Token components per task over its counted requests: fresh_input = prompt - cached - cache_write; cache_read = cached; cache_write; output = completion (reasoning included).
"""
import csv
import glob
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
sys.path.insert(0, os.path.join(HERE, "bill_analysis"))
import groupb_analyze as G  # noqa: E402
import d4_analyze as D4  # noqa: E402
import d5_analyze as D5  # noqa: E402

PILOT = "design/package-v5/inputs/pilot"
MAIN = set(json.load(open("design/package-v5/inputs/main/MAIN-TASKS.json"))["tasks"])
OUT = "design/package-v5/inputs/d6/aw-vectors"
SC = f"{PILOT}/local/runs-scads"


def hid(t):
    return "h" + hashlib.sha256(("d6vec|" + t).encode()).hexdigest()[:10]


def ident(t):
    if t in MAIN:
        return t, t.split("_")[0], "plain"
    return hid(t), hid(t.split("_")[0]), "hashed"


def ds_collect(arm, pas):
    rows, per, success = [], {}, {}
    for d in sorted(glob.glob(f"{SC}/d{pas}-ds-{arm}-c*")):
        if not (os.path.exists(f"{d}/stats.json") and os.path.exists(f"{d}/evaluation.json")):
            continue
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        drop = {t for t, r in st.items() if r.get("exception") not in (None, "TaskCap")}
        rows += [r for r in map(json.loads, open(f"{d}/trace/calls.jsonl")) if r.get("task") not in drop]
        evj = json.load(open(f"{d}/evaluation.json"))
        for t, rec in st.items():
            if t not in drop:
                per[t] = rec
                success[t] = bool(evj["individual"].get(t, {}).get("success"))
    return rows, per, success


def emit(w, study, model, design, pas, rows, per, success, counted=None):
    agg = {}
    for r in rows:
        t = r.get("task")
        if t not in per:
            continue
        a = agg.setdefault(t, dict(ok=0, fail=0, fresh=0, cr=0, cw=0, out=0, reas=0, pred=0))
        if r.get("status") == "ok" or r.get("status") is None:
            a["ok"] += 1
            p, c, cw = r.get("prompt", 0) or 0, r.get("cached", 0) or 0, r.get("cache_write", 0) or 0
            a["fresh"] += p - c - cw
            a["cr"] += c
            a["cw"] += cw
            a["out"] += r.get("completion", 0) or 0
            a["reas"] += r.get("reasoning_tokens", 0) or 0
            a["pred"] += 1 if r.get("predictor_call") else 0
        else:
            a["fail"] += 1
    for t in sorted(per):
        a = agg.get(t, dict(ok=0, fail=0, fresh=0, cr=0, cw=0, out=0, reas=0, pred=0))
        tid, scen, kind = ident(t)
        s = per[t]
        passed = "" if success is None else int(bool(success.get(t)))
        w.writerow([study, model, design, pas, tid, scen, kind, passed, a["ok"], a["fail"], a["fresh"], a["cr"], a["cw"], a["out"], a["reas"], a["pred"],
                    s.get("searches", ""), s.get("steps", ""), s.get("terminated", "")])


def main():
    os.makedirs(OUT, exist_ok=True)
    path = f"{OUT}/aw-per-task-vectors.csv"
    n = 0
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("study model design pass task scenario id_kind passed requests_ok requests_failed fresh_input cache_read cache_write output reasoning predictor_calls searches steps terminated".split())
        # main study and group B (MiniMax-M3 mm, GLM-5.3 glm on OpenRouter)
        for model in ("mm", "glm"):
            for arm, passes in G.PASSES.items():
                for pas in passes:
                    rows, per, succ, _ = G.collect(model, arm, pas)
                    if per:
                        emit(w, "main_groupb", model, arm, pas, rows, per, succ)
        # D4 (GLM-5.3 on ScaDS): pass 1 and 2 for a1, ps, ca; K0 one pass
        for arm in ("a1", "ps", "ca"):
            for pas, pref in ((1, D4.PREFIX), (2, D4.PREFIX2)):
                rows, per, succ, _ = D4.collect_scads(arm, pref)
                if per:
                    emit(w, "d4", "glm_scads", arm, pas, rows, per, succ)
        rows, per, succ, _ = D4.collect_scads("k0", D4.PREFIXK)
        if per:
            emit(w, "d4", "glm_scads", "k0", 1, rows, per, succ)
        # DeepSeek study (DeepSeek-V4.1-Flash on ScaDS): d1 and d2 passes
        for arm in ("a1", "ps", "ca", "k0"):
            for pas in (1, 2):
                rows, per, succ = ds_collect(arm, pas)
                if per:
                    emit(w, "deepseek", "ds_scads", arm, pas, rows, per, succ)
        # D5 (DeepSeek-V4.1-Flash, held-out split, ids hashed): no per-task success stored
        for arm in D5.ARMS:
            for pas, pref in ((1, D5.PREFIX), (2, D5.PREFIX2)):
                rows, per, _, _, _ = D5.collect(arm, pref)
                if per:
                    emit(w, "d5", "ds_scads", arm, pas, rows, per, None)
    with open(path) as f:
        n = sum(1 for _ in f) - 1
    print("wrote", path, n, "task rows")


if __name__ == "__main__":
    main()
