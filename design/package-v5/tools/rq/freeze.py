#!/usr/bin/env python3
"""Lead (2026-12-13; AUTH-078/079): freeze step before the held-out run. Offline; reads the test_challenge id LIST only.
  python3 -I tools/rq/freeze.py --G 80 [--ids ~/r3-work/aw-root-tn/data/datasets/test_challenge.txt] [--out-dir design/package-v5/inputs/rq/freeze] [--check]
1. hashes every frozen file (FROZEN below, relative to the workspace root) and records the AppWorld and sqlmodel versions of ~/r3-work/venv;
2. derives the seed from the frozen files (eval_sample.derive_seed; it cannot be tuned after the ids are seen without changing a frozen file);
3. draws the sample (eval_sample.draw: first G scenarios; ablation = first GA = 20; 1 pass) and writes the two task files in permutation order
   (heldout-main-tasks.json, heldout-ablation-tasks.json, via run_split.make_task_file);
4. writes the final plans and phase drafts (heldout-*.json, phase-FINAL-*.json; ceilings = 1.25 x planned requests, scaled to G) with the task-file hashes;
5. writes MANIFEST.json (all hashes, seed, G, versions) and prints the manifest hash.  --check recomputes and compares with an existing manifest."""
import argparse, hashlib, json, os, pathlib, subprocess, sys

WS = pathlib.Path(__file__).resolve().parents[4]
PK = WS / "design/package-v5"
sys.path.insert(0, str(PK / "tools/rq"))
import eval_sample, run_split  # noqa: E402

FROZEN = ["design/package-v5/tools/v5_policy.py", "design/package-v5/tools/rq/policy_config.py", "design/package-v5/tools/rq/policy_exposure.py",
          "design/package-v5/tools/rq/policy_control.py", "design/package-v5/tools/rq/run_hooks.py", "design/package-v5/tools/rq/run_split.py",
          "design/package-v5/tools/rq/run_drive.py", "design/package-v5/tools/rq/run_launch.py", "design/package-v5/tools/rq/eval_analyze.py",
          "design/package-v5/tools/rq/eval_sample.py", "design/package-v5/tools/rq/freeze.py", "design/package-v5/inputs/rq/train-history-v0.json",
          "design/package-v5/inputs/rq/POLICY-V0-2026-12-13.md", "design/package-v5/inputs/rq/ws4/PROTOCOL-DRAFT.md",
          "design/package-v5/inputs/rq/freeze/PROTOCOL-ADDENDUM.md", "design/package-v5/inputs/rq/plans/heldout-dsflash-DRAFT.json",
          "design/package-v5/inputs/rq/plans/heldout-dsflash-ablation-DRAFT.json", "design/package-v5/inputs/rq/plans/heldout-gptoss-DRAFT.json",
          "design/package-v5/inputs/rq/plans/heldout-gptoss-ablation-DRAFT.json",
          "design/package-v5/inputs/rq/plans/heldout-glmflash-DRAFT.json", "design/package-v5/inputs/rq/plans/heldout-glmflash-ablation-DRAFT.json",
          "design/package-v5/inputs/rq/PHASE-B-REQUEST-2026-12-13.md"]
GA = 20
# planned attempts per task, all arms of the plan summed (PHASE-B-REQUEST section 3): pilot attempts per task-pass x 1.365 (1.3 held-out difficulty x 1.05
# retries); arms bounded by the step cap at 55 (GLM a1 loops at the cap; gpt-oss forced control: 3 pilot task-passes only); GLM pol conservative 30 (pilot incomplete)
PER_TASK = {"dsflash": {"main": (13.57 + 10.63 + 10.33) * 1.365, "abl": 13.57 * 1.365}, "gptoss": {"main": (29.47 + 28.10) * 1.365, "abl": 55.0},
            "glmflash": {"main": 55.0 + 30.0, "abl": 30.0}}
MODELS_ALL = ("dsflash", "gptoss", "glmflash")


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def versions():
    py = os.path.expanduser("~/r3-work/venv/bin/python")
    try:
        out = subprocess.run([py, "-c", "import importlib.metadata as m;print(m.version('appworld'), m.version('sqlmodel'))"], capture_output=True, text=True, timeout=120).stdout.split()
        return {"appworld": out[0], "sqlmodel": out[1]}
    except Exception as e:  # noqa: BLE001
        return {"error": type(e).__name__}


def build(G, ids_path, out_dir, frozen=FROZEN, ws=WS, models=MODELS_ALL):
    out_dir = pathlib.Path(out_dir); out_dir.mkdir(parents=True, exist_ok=True)
    paths = [ws / f for f in frozen]
    seed = eval_sample.derive_seed([str(p) for p in paths])
    d = eval_sample.draw(eval_sample.read_ids(ids_path), seed, G, GA, 20, 1, ("a1", "pol_nocon", "pol"), ("pol_noexp",))
    _, tasks = eval_sample.permutation(eval_sample.read_ids(ids_path), seed)
    main_ids = d["sample_tasks"]
    abl_ids = [t for s in d["ablation_scenarios"] for t in tasks[s]]
    mf, af = out_dir / "heldout-main-tasks.json", out_dir / "heldout-ablation-tasks.json"
    run_split.make_task_file(mf, main_ids, f"RQ held-out main sample: first G={G} scenarios of the seeded permutation (seed {seed}), permutation order")
    run_split.make_task_file(af, abl_ids, f"RQ held-out ablation sample: first GA={GA} scenarios of the same permutation (seed {seed})")
    msha, asha = sha(mf), sha(af)
    plans = {}
    for name in [f"heldout-{m}{x}" for m in models for x in ("", "-ablation")]:
        p = json.loads((ws / f"design/package-v5/inputs/rq/plans/{name}-DRAFT.json").read_text())
        mt = [m for m in models if m in name][0]; abl = name.endswith("ablation")
        n = len(abl_ids) if abl else len(main_ids)
        p["task_file"] = str((af if abl else mf).relative_to(ws)); p["task_file_sha256"] = asha if abl else msha
        p["models"][mt]["ceiling"] = int(round(1.25 * n * PER_TASK[mt]["abl" if abl else "main"], -1))
        p.pop("NOTE", None); p["frozen"] = True
        (out_dir / f"{name}.json").write_text(json.dumps(p, indent=1) + "\n"); plans[name] = p
    for mt in models:
        total = plans[f"heldout-{mt}"]["models"][mt]["ceiling"] + plans[f"heldout-{mt}-ablation"]["models"][mt]["ceiling"]
        for abl in (False, True):
            src = ws / f"design/package-v5/inputs/rq/plans/phase-DRAFT-rq-heldout-{mt}{'-ablation' if abl else ''}.json"
            ph = json.loads(src.read_text()); ph["task_file_sha256"] = asha if abl else msha; ph["request_ceiling"] = total
            ph["NOTE"] = "FINAL phase file (freeze); the lead copies it to ~/.e-probe/ under AUTH for phase B only after the human's decision on G"
            (out_dir / f"phase-FINAL-rq-heldout-{mt}{'-ablation' if abl else ''}.json").write_text(json.dumps(ph, indent=1) + "\n")
    man = {"G": G, "GA": GA, "seed": seed, "ids_file": str(ids_path), "ids_file_sha256": eval_sample.sha256_file(ids_path), "draw_sha256": d["sha256_of_draw"],
           "frozen_files": {f: sha(ws / f) for f in frozen}, "task_files": {str(mf.relative_to(ws)): msha, str(af.relative_to(ws)): asha},
           "plans": {f"{k}.json": sha(out_dir / f"{k}.json") for k in plans}, "versions": versions(),
           "n_tasks": {"main": len(main_ids), "ablation": len(abl_ids)}, "models": list(models), "scenario_order_first_G": d["sample_scenarios"]}
    (out_dir / "MANIFEST.json").write_text(json.dumps(man, indent=1, sort_keys=True) + "\n")
    return man, sha(out_dir / "MANIFEST.json")


def main(argv):
    ap = argparse.ArgumentParser(); ap.add_argument("--G", type=int, required=True)
    ap.add_argument("--ids", default=os.path.expanduser("~/r3-work/aw-root-tn/data/datasets/test_challenge.txt")); ap.add_argument("--out-dir", default=str(PK / "inputs/rq/freeze"))
    ap.add_argument("--check", action="store_true"); ap.add_argument("--models", default=",".join(MODELS_ALL))
    a = ap.parse_args(argv)
    if a.check:
        old = json.loads((pathlib.Path(a.out_dir) / "MANIFEST.json").read_text())
        bad = [f for f, h in old["frozen_files"].items() if sha(WS / f) != h]
        print("frozen files unchanged" if not bad else f"CHANGED since the freeze: {bad}"); sys.exit(1 if bad else 0)
    man, h = build(a.G, a.ids, a.out_dir, models=tuple(a.models.split(",")))
    print(json.dumps({"G": man["G"], "seed": man["seed"], "n_tasks": man["n_tasks"], "manifest_sha256": h}))


if __name__ == "__main__":
    main(sys.argv[1:])
