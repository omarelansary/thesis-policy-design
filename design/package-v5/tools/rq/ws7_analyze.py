#!/usr/bin/env python3
"""WS7 (AUTH-082): analysis of the follow-up runs against the same-day controls and the phase B runs on the same tasks. Offline, no model request.
  python3 -I tools/rq/ws7_analyze.py grade    grade finished task-passes that have no evaluation record (tools/rq/ws6_rescore.py; nothing written into run folders)
  python3 -I tools/rq/ws7_analyze.py report   per-arm summaries and paired contrasts -> inputs/rq/ws7/results.json
Selection of task-passes: eval_analyze.load_arm (first folder wins; Stop records skipped), restricted to the WS7 task set. Success: the stored
evaluation, or the offline grade where the folder has none (inputs/rq/ws7/rescore.json). Bill: eval_analyze.bill (r = 0.08, w = 4).
Intervals: scenario-clustered percentile bootstrap over paired tasks, B = 2000, seed 20261213 (as phase B)."""
import collections, json, os, pathlib, random, subprocess, sys

PK = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "tools/rq"))
import eval_analyze as EA

RUNS = str(PK / "inputs/pilot/local/runs-rq-heldout")
OUT = PK / "inputs/rq/ws7"
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
TASKS = {"deepseek": json.load(open(OUT / "heldout-first30-tasks.json"))["tasks"],
         "glm": json.load(open(PK / "inputs/rq/freeze/heldout-ablation-tasks.json"))["tasks"]}
ARMS = {"deepseek": {"A1_B": ("scds-c1", "a1"), "H_B": ("scds-c1", "pol_nocon"), "pol_B": ("scds-c1", "pol"),
                     "pol_today": ("scds-pr", "pol"), "pol_cheap_today": ("scds-pc", "pol")},
        "glm": {"A1_B": ("scgl-c1", "a1"), "pol_B": ("scgl-c1", "pol"), "A1_today": ("scgl-ct", "a1"), "static_today": ("scgl-st9", "pol")}}
CONTRASTS = {"deepseek": [("pol_cheap_today", "pol_today", "main: cheaper predictor vs policy as frozen, same day"),
                          ("pol_today", "pol_B", "noise floor: identical configuration, 19 Dec vs 14-18 Dec"),
                          ("pol_cheap_today", "pol_B", "cheaper predictor vs phase B policy"),
                          ("pol_cheap_today", "A1_B", "cheaper predictor vs phase B default"),
                          ("pol_today", "A1_B", "policy today vs phase B default"),
                          ("pol_B", "A1_B", "phase B pol/A1 on these 90 tasks (reference)")],
             "glm": [("static_today", "A1_today", "main: static list vs default, same day"),
                     ("A1_today", "A1_B", "drift: default 19 Dec vs 14 Dec"),
                     ("static_today", "A1_B", "static vs phase B default"),
                     ("pol_B", "static_today", "phase B policy vs static"),
                     ("pol_B", "A1_B", "phase B pol/A1 on these 60 tasks (reference)")]}
RESCORE = OUT / "rescore.json"


def folders_and_records(prefix, arm, tasks):
    """{task: (folder, stats record)} with load_arm's selection rule."""
    out = {}
    for p, d in EA.discover(RUNS, prefix, arm, (1,)):
        try:
            st = json.load(open(d + "/stats.json"))["tasks"]
        except Exception:
            continue
        for t, rec in st.items():
            if rec.get("exception") == "Stop" or t in out or t not in tasks:
                continue
            out[t] = (d, rec)
    return out


def ungraded():
    todo = collections.defaultdict(list)
    for m, arms in ARMS.items():
        for lab, (prefix, arm) in arms.items():
            for t, (d, rec) in folders_and_records(prefix, arm, set(TASKS[m])).items():
                try:
                    ev = json.load(open(d + "/evaluation.json"))["individual"]
                except Exception:
                    ev = {}
                if t not in ev:
                    todo[d].append(t)
    return todo


def grade():
    res = json.load(open(RESCORE)) if RESCORE.exists() else {}
    for d, ts in ungraded().items():
        ts = [t for t in ts if f"{os.path.basename(d)}|{t}" not in res]
        if not ts:
            continue
        r = subprocess.run([VENV_PY, str(PK / "tools/rq/ws6_rescore.py"), d, ",".join(ts)], capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]})
        line = [l for l in r.stdout.splitlines() if l.startswith("{")]
        if not line:
            print("grading failed", d, r.stderr[-500:])
            continue
        g = json.loads(line[-1])["graded"]
        for t, v in g.items():
            res[f"{os.path.basename(d)}|{t}"] = v
        print("graded", os.path.basename(d), {t: v.get("success") for t, v in g.items()})
    json.dump(res, open(RESCORE, "w"), indent=1)


def load(m, lab):
    prefix, arm = ARMS[m][lab]
    tasks = set(TASKS[m])
    recs = {t: x for (p, t), x in EA.load_arm(RUNS, prefix, arm, passes=(1,)).items() if t in tasks}
    fr = folders_and_records(prefix, arm, tasks)
    res = json.load(open(RESCORE)) if RESCORE.exists() else {}
    out = {}
    for t, x in recs.items():
        d, st = fr[t]
        k = f"{os.path.basename(d)}|{t}"
        succ = res[k]["success"] if k in res else x["success"]
        names = st.get("called_names") or []
        out[t] = {"bill": EA.bill(x), "success": bool(succ), "regraded": k in res, "requests": x["n_all"], "ok": x["ok"],
                  "pred_bill": sum((q["prompt"] - q["cached"]) + EA.R_REF * q["cached"] + EA.OUT_W * q["completion"] for q in x["ok"] if q["n_tools"] == 0),
                  "capped": EA.klass(x) == "capped", "policy_stop": EA.klass(x) == "policy_stop",
                  "wrapper_used": "tools__call" in names, "searches": sum(1 for n in names if n == "tools__search"), "folder": d}
    return out


def boot(keys, f, B=2000, seed=20261213):
    by = collections.defaultdict(list)
    for k in keys:
        by[k.split("_")[0]].append(k)
    sc = sorted(by)
    rnd = random.Random(seed)
    est = f(keys)
    v = []
    for _ in range(B):
        ks = [k for _ in sc for k in by[sc[rnd.randrange(len(sc))]]]
        v.append(f(ks))
    v.sort()
    return [round(est, 3), round(v[int(0.025 * B)], 3), round(v[int(0.975 * B) - 1], 3)]


def report():
    out = {"note": __doc__.split("\n")[3:7], "arms": {}, "contrasts": {}}
    data = {}
    for m, arms in ARMS.items():
        for lab in arms:
            a = load(m, lab)
            data[(m, lab)] = a
            n = len(a)
            out["arms"][f"{m} {lab}"] = {"n": n, "success": round(sum(x["success"] for x in a.values()) / n, 3) if n else None,
                                         "regraded": sum(x["regraded"] for x in a.values()), "bill_per_task": round(sum(x["bill"] for x in a.values()) / n) if n else None,
                                         "requests_per_task": round(sum(x["requests"] for x in a.values()) / n, 1) if n else None,
                                         "predictor_bill_per_task": round(sum(x["pred_bill"] for x in a.values()) / n) if n else None,
                                         "capped": sum(x["capped"] for x in a.values()), "policy_stops": sum(x["policy_stop"] for x in a.values()),
                                         "wrapper_never_used": sum(not x["wrapper_used"] for x in a.values()),
                                         "searches_per_task": round(sum(x["searches"] for x in a.values()) / n, 2) if n else None}
    for m, cs in CONTRASTS.items():
        for x, y, what in cs:
            A, Bm = data[(m, x)], data[(m, y)]
            keys = sorted(set(A) & set(Bm))
            if not keys:
                continue
            ratio = boot(keys, lambda ks: sum(A[k]["bill"] for k in ks) / sum(Bm[k]["bill"] for k in ks))
            acc = boot(keys, lambda ks: (sum(A[k]["success"] for k in ks) - sum(Bm[k]["success"] for k in ks)) / len(ks))
            agree = sum(A[k]["success"] == Bm[k]["success"] for k in keys) / len(keys)
            disc = (sum(A[k]["success"] and not Bm[k]["success"] for k in keys), sum(Bm[k]["success"] and not A[k]["success"] for k in keys))
            out["contrasts"][f"{m} {x}/{y}"] = {"what": what, "n_tasks": len(keys), "n_scenarios": len({k.split('_')[0] for k in keys}), "bill_ratio": ratio,
                                                "success_diff": acc, "success_agreement": round(agree, 3), "discordant_only_first_only_second": disc}
    # seeds of the two DeepSeek policy runs today: size and overlap with phase B seeds
    seeds = {}
    for lab, prefix in (("pol_today", "scds-pr"), ("pol_cheap_today", "scds-pc"), ("pol_B", "scds-c1")):
        s = {}
        for p, d in EA.discover(RUNS, prefix, "pol", (1,)):
            try:
                for l in open(d + "/trace/policy.jsonl"):
                    e = json.loads(l)
                    if e.get("kind") == "exposure" and e.get("task") in TASKS["deepseek"] and e["task"] not in s:
                        s[e["task"]] = set(e.get("declared") or [])
            except FileNotFoundError:
                pass
        seeds[lab] = s
    j = lambda a, b: round(sum(len(a[t] & b[t]) / max(1, len(a[t] | b[t])) for t in set(a) & set(b)) / max(1, len(set(a) & set(b))), 3)
    out["deepseek_seeds"] = {"mean_size": {k: round(sum(len(v) for v in s.values()) / max(1, len(s)), 2) for k, s in seeds.items()},
                             "jaccard_pol_today_vs_pol_B": j(seeds["pol_today"], seeds["pol_B"]),
                             "jaccard_cheap_vs_pol_today": j(seeds["pol_cheap_today"], seeds["pol_today"]),
                             "cheap_seeds_subset_share_of_pol_today": round(sum(len(seeds["pol_cheap_today"][t] & seeds["pol_today"][t]) for t in set(seeds["pol_cheap_today"]) & set(seeds["pol_today"])) /
                                                                            max(1, sum(len(seeds["pol_today"][t]) for t in set(seeds["pol_cheap_today"]) & set(seeds["pol_today"]))), 3)}
    json.dump(out, open(OUT / "results.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    {"grade": grade, "report": report}[sys.argv[1]]()
