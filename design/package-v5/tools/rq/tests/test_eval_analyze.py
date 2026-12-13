#!/usr/bin/env python3
"""Offline test of tools/rq/eval_analyze.py on synthetic runs in the Stage C folder format. Prints ALL OK.
Planted truth: arm 'pol' bills 0.80 of 'a1' in expectation, equal accuracy; scenario, task and pass random effects; a few capped runaways (more in a1);
one policy stop; a rerun folder; a 'Stop' record that must be skipped; place_order tasks. Also checks the variance-component estimator on a large planted design,
the exact reproduction of a hand-computed bill, the margins report and the design row."""
import json, math, os, random, shutil, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import eval_analyze as E


def make_world(rng, G, T=3):
    w = {}
    for s in range(G):
        se = rng.gauss(0, 0.25)
        for t in range(1, T + 1):
            te = rng.gauss(0, 0.2)
            w[f"{s:07x}_{t}"] = {"base": math.exp(se + te), "n": rng.choice([8, 10, 12, 14]), "po": rng.random() < 0.1, "p_ok": 0.8 - 0.1 * rng.random()}
    return w


def write_run(root, prefix, arm, p, tasks, spec, suffix="c0", stop=()):
    d = os.path.join(root, f"{prefix}-{arm}-p{p}-{suffix}"); os.makedirs(d + "/trace"); st = {}; ev = {}; rows = []
    for tid, rec in tasks.items():
        n = rec["n"]; steps = n
        term = rec["term"]
        st[tid] = {"exception": "Stop" if tid in stop else None, "terminated": term, "steps": steps, "called_names": (["amazon__place_order"] if rec["po"] else ["spotify__login"]),
                   "refused_400": False}
        ev[tid] = {"success": rec["success"], "difficulty": 2}
        for i in range(n):
            prompt = int(rec["scale"] * (4000 + 300 * i)); cached = int(0.9 * prompt) if i else 0
            rows.append({"task": tid, "id": f"{prefix}-{arm}-p{p}-{suffix}-{len(rows) + 1}", "status": "ok", "prompt": prompt, "cached": cached, "completion": int(rec["scale"] * 100), "n_tools": 17,
                         "ts": f"2026-12-20T{(len(rows) // 3600) % 24:02d}:{(len(rows) // 60) % 60:02d}:{len(rows) % 60:02d}Z"})
        rows.append({"task": tid, "id": f"{prefix}-{arm}-p{p}-{suffix}-{len(rows) + 1}", "status": "error"})
    json.dump({"tasks": st}, open(d + "/stats.json", "w")); json.dump({"individual": ev}, open(d + "/evaluation.json", "w"))
    with open(d + "/trace/calls.jsonl", "w") as f:
        for r in rows: f.write(json.dumps(r) + "\n")


def synth(root, seed, G=40, true_ratio=0.8, prefix="syn", caps=(0.06, 0.02)):
    rng = random.Random(seed); w = make_world(rng, G)
    arms = {"a1": 1.0, "pol": true_ratio}
    for p in (1, 2):
        for arm, f in arms.items():
            tasks = {}
            for tid, x in w.items():
                noise = math.exp(rng.gauss(0, 0.3) - 0.045)          # mean-1 pass noise
                capped = rng.random() < (caps[0] if arm == "a1" else caps[1])
                n = 50 if capped else x["n"]
                scale = (x["base"] * f * noise) * (1.0 if not capped else 1.0)
                succ = (not capped) and rng.random() < x["p_ok"]
                tasks[tid] = {"n": n, "scale": scale, "term": "step_cap" if capped else "completed_called", "success": succ, "po": x["po"]}
            write_run(root, prefix, arm, p, tasks, None)


def main():
    root = tempfile.mkdtemp()
    try:
        # 1. coverage of the planted ratio over repeated synthetic worlds (scenario-clustered bootstrap) and accuracy equality
        cover = 0; reps = 10; accs = []
        for sd in range(reps):
            r = os.path.join(root, f"w{sd}"); os.makedirs(r); synth(r, 100 + sd, caps=(0.0, 0.0))
            rep = E.analyze(r, "syn", ["a1", "pol"], [("pol", "a1")], boot=200)
            c = rep["contrasts"]["pol/a1"]; lo, hi = c["headline_bill_ratio_ref"]["boot95"]
            cover += lo <= 0.80 <= hi          # no caps in these worlds: the planted ratio is the truth in expectation
            accs.append(c["accuracy_difference"]["diff"])
            assert c["matched_task_passes"] == 240 and c["scenarios"] == 40
            assert 0.65 < c["headline_bill_ratio_ref"]["ratio"] < 0.95, c["headline_bill_ratio_ref"]
            assert c["headline_bill_ratio_ref"]["ratio"] == c["headline_bill_ratio_ref"]["ratio"]
            assert set(c["accuracy_difference"]["vs_margins"]) == {"0.05", "0.075", "0.1"}
            assert c["price_sweep_r"]["r=0.08"]["ratio"] == c["headline_bill_ratio_ref"]["ratio"]
        assert cover >= reps - 2, cover        # nominal 95%: allow two misses in ten
        assert abs(sum(accs) / len(accs)) < 0.05, accs        # equal planted accuracy

        # 2. hand-computed bill, cold-first, classes
        x = {"ok": [{"prompt": 1000, "cached": 0, "completion": 10, "n_tools": 0}, {"prompt": 1100, "cached": 900, "completion": 20, "n_tools": 17}, {"prompt": 1200, "cached": 1000, "completion": 5, "n_tools": 17}],
             "term": "completed_called", "exception": False, "refused": False, "policy_stop": False}
        exp = (1000 + 40) + ((1100 - 900) + 0.08 * 900 + 80) + ((1200 - 1000) + 0.08 * 1000 + 20); assert abs(E.bill(x) - exp) < 1e-9, (E.bill(x), exp)
        assert abs(E.bill(x, cold_first=True) - ((1000 + 40) + (1100 + 80) + ((1200 - 1000) + 80 + 20))) < 1e-9       # predictor request (n_tools 0) and the next one cold
        assert abs(E.bill(x, r=1.0, out_w=1.0) - (1000 + 10 + 1100 + 20 + 1200 + 5)) < 1e-9
        assert E.klass(x) == "completed"; assert E.klass(dict(x, term="step_cap")) == "capped"; assert E.klass(dict(x, term="policy_stop:loop", policy_stop=True)) == "policy_stop"
        assert E.klass(dict(x, refused=True)) == "capped" and E.runaway(dict(x, policy_stop=True))

        # 3. loader: rerun fills only missing tasks, Stop skipped, error rows excluded from bill
        r = os.path.join(root, "ld"); os.makedirs(r)
        t1 = {"aaa0001_1": {"n": 5, "scale": 1.0, "term": "completed_called", "success": True, "po": False}, "aaa0001_2": {"n": 5, "scale": 1.0, "term": "completed_called", "success": True, "po": False}}
        write_run(r, "ld", "a1", 1, t1, None, "c0", stop=("aaa0001_2",))
        t2 = {"aaa0001_2": {"n": 6, "scale": 2.0, "term": "completed_called", "success": False, "po": True}, "aaa0001_1": {"n": 9, "scale": 9.0, "term": "step_cap", "success": False, "po": False}}
        write_run(r, "ld", "a1", 1, t2, None, "c0-r2")
        d = E.load_arm(r, "ld", "a1")
        assert set(d) == {(1, "aaa0001_1"), (1, "aaa0001_2")} and len(d[(1, "aaa0001_1")]["ok"]) == 5 and len(d[(1, "aaa0001_2")]["ok"]) == 6 and d[(1, "aaa0001_1")]["n_all"] == 6
        assert d[(1, "aaa0001_2")]["place_order"] and not d[(1, "aaa0001_1")]["place_order"]

        # 4. policy stop handled separately; place_order sensitivity present; strata and contemporaneity keys
        r = os.path.join(root, "ps"); os.makedirs(r); synth(r, 5)
        sdir = os.path.join(r, "syn-pol-p1-c0"); st = json.load(open(sdir + "/stats.json")); k0 = sorted(st["tasks"])[0]; st["tasks"][k0]["terminated"] = "policy_stop:repeat"; json.dump(st, open(sdir + "/stats.json", "w"))
        rep = E.analyze(r, "syn", ["a1", "pol"], [("pol", "a1")], boot=200); c = rep["contrasts"]["pol/a1"]
        assert rep["arms"]["pol"]["policy_stop"] == 1 and c["two_part"]["policy_stop_rate_A"] > 0
        assert "excluding_place_order_tasks" in c and c["strata"]["cap_prone_tasks"] >= 1 and rep["contemporaneity"]["task_passes_with_two_or_more_arms"] > 0
        assert rep["pass_to_pass"]["a1"]["tasks_with_two_passes"] == 120 and rep["estimation_only"] is True
        assert c["cold_first_request"]["ratio"] >= c["headline_bill_ratio_ref"]["ratio"] - 0.2

        # 5. variance components recovered from a large planted nested design; projection reproduces the planted variance
        rng = random.Random(3); ss, st_, sp = 0.5 ** 2, 0.4 ** 2, 0.7 ** 2; vals = {}
        for s in range(3000):
            a = rng.gauss(0, math.sqrt(ss))
            for t in range(3):
                b = rng.gauss(0, math.sqrt(st_))
                for p in (1, 2): vals[(f"s{s}", f"s{s}_{t}", p)] = 10 + a + b + rng.gauss(0, math.sqrt(sp))
        c = E.nested_components(vals)
        assert abs(c["sigma_scenario2"] - ss) < 0.03 and abs(c["sigma_task2"] - st_) < 0.03 and abs(c["sigma_pass2"] - sp) < 0.03, c
        v1 = E.project_var_cluster_mean(c, 3, 1); assert abs(v1 - (ss + st_ / 3 + sp / 3)) < 0.03, v1
        assert abs(E.se_at(c, 100, 3, 1) - math.sqrt(v1 / 100)) < 1e-9 and E.se_at(c, 100, 3, 2) < E.se_at(c, 100, 3, 1)
        row = E.design_row(c, c, 139, 1, se_infl=1.0); assert row["tasks"] == 417 and row["se_log_ratio"] > 0 and 0 < row["p_interval_excludes_1_if_true_saving_10pct"] < 1

        # 6. accuracy report against margins on a deterministic example: 10 scenarios x 3 tasks x 1 pass, B loses 3 of 30
        A = {(1, f"s{s}_{t}"): {"scen": f"s{s}", "success": True} for s in range(10) for t in (1, 2, 3)}
        B = {k: dict(v) for k, v in A.items()}
        for k in [(1, "s0_1"), (1, "s3_2"), (1, "s7_3")]: B[k]["success"] = False
        a = E.acc_diff(B, A, boot=500); assert a["n_task_passes"] == 30 and abs(a["diff"] + 0.1) < 1e-9 and a["only_B_succeeds"] == 3 and a["only_A_succeeds"] == 0
        assert a["vs_margins"]["0.05"]["point_above_-m"] is False and a["vs_margins"]["0.1"]["point_above_-m"] is False
        # CLI
        out = os.path.join(root, "o.json"); E.main(["analyze", "--runs", r, "--prefix", "syn", "--arms", "a1,pol", "--boot", "100", "--out", out]); assert "pol/a1" in json.load(open(out))["contrasts"]
        # 7. lead 2026-12-13: an arm from another prefix (ablation phase label) via ARM@PREFIX; matched to the base arm by task-pass
        shutil.copytree(os.path.join(r, "syn-pol-p1-c0"), os.path.join(r, "synx-pol-p1-c0"))
        rep2 = E.analyze(r, "syn", ["a1", "pol@synx"], [("pol@synx", "a1")], boot=100, passes=(1,)); c2 = rep2["contrasts"]["pol@synx/a1"]
        rep3 = E.analyze(r, "syn", ["a1", "pol"], [("pol", "a1")], boot=100, passes=(1,))
        assert abs(c2["headline_bill_ratio_ref"]["ratio"] - rep3["contrasts"]["pol/a1"]["headline_bill_ratio_ref"]["ratio"]) < 1e-12
        print("ALL OK")
    finally:
        shutil.rmtree(root, ignore_errors=True)


main()
