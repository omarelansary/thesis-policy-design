"""Offline test of tools/rq/freeze.py with FAKE ids (never the real test_challenge list) and a scratch output folder."""
import json, os, pathlib, shutil, sys, tempfile
HERE = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(HERE.parent))
import freeze  # noqa: E402
tmp = pathlib.Path(tempfile.mkdtemp(dir=str(freeze.PK / "inputs/rq/ws5/scratch")))
try:
    ids = tmp / "ids.txt"; ids.write_text("".join(f"f{s:05d}_{t}\n" for s in range(139) for t in (1, 2, 3)))
    man, h = freeze.build(40, ids, tmp / "out")
    m = json.loads((tmp / "out/MANIFEST.json").read_text())
    tf = json.loads((tmp / "out/heldout-main-tasks.json").read_text()); ta = json.loads((tmp / "out/heldout-ablation-tasks.json").read_text())
    main, abl = tf["tasks"], ta["tasks"]
    assert len(main) == 120 and len(abl) == 60 and main[:60] == abl, "ablation = first 20 scenarios, nested, permutation order"
    assert all(main[i].rsplit("_", 1)[0] == main[i + 1].rsplit("_", 1)[0] == main[i + 2].rsplit("_", 1)[0] for i in range(0, 120, 3)), "scenario chunks of 3"
    p = json.loads((tmp / "out/heldout-dsflash.json").read_text()); assert p["task_file_sha256"] == freeze.sha(tmp / "out/heldout-main-tasks.json") and p["frozen"]
    ph = json.loads((tmp / "out/phase-FINAL-rq-heldout-gptoss-ablation.json").read_text()); assert ph["task_file_sha256"] == freeze.sha(tmp / "out/heldout-ablation-tasks.json")
    man2, h2 = freeze.build(40, ids, tmp / "out2"); assert man2["seed"] == man["seed"] and man2["draw_sha256"] == man["draw_sha256"] and json.loads((tmp / "out2/heldout-main-tasks.json").read_text())["tasks"] == main, "deterministic"
    assert set(m["frozen_files"]) == set(freeze.FROZEN) and m["versions"].get("sqlmodel") == "0.0.44"
    print("ALL OK")
finally:
    shutil.rmtree(tmp, ignore_errors=True)
