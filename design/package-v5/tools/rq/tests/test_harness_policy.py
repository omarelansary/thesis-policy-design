#!/usr/bin/env python3
"""WS5 offline tests of the policy harness (tools/v5_policy.py), run_split.py, run_hooks.py, the stubs and the driver. Run: python3 -I tools/rq/tests/test_harness_policy.py  -> prints ALL OK.
No model request, no key, no network. Mock runs drive the REAL AppWorld environment (train/dev data, ~/r3-work/venv) with a scripted model, on 2 train tasks and 2 dev tasks.
Held-out mode is tested only with a FAKE root and fake ids in a temporary folder; nothing is run on test_challenge, not even in mock mode, and nothing under any root's data/tasks is opened.
Takes about 2 to 4 minutes (mock runs in parallel)."""
import builtins, concurrent.futures as cf, hashlib, json, os, pathlib, shutil, subprocess, sys, tempfile

PK = pathlib.Path(__file__).resolve().parents[3]
TOOLS, RQ = PK / "tools", PK / "tools/rq"
HARNESS = TOOLS / "v5_policy.py"
VENV_PY = os.path.expanduser("~/r3-work/venv/bin/python")
AW = os.path.expanduser("~/r3-work/aw-root")
sys.path.insert(0, str(RQ))
import run_split, run_hooks  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp(prefix="tmp-tests-", dir=str(PK / "inputs/rq/ws5/scratch")))
FAILS, N = [], [0]


def check(name, cond, detail=""):
    N[0] += 1
    if not cond:
        FAILS.append(f"{name} {detail}")
        print("FAIL", name, detail, flush=True)


def jl(path):
    try:
        return [json.loads(l) for l in open(path) if l.strip()]
    except FileNotFoundError:
        return []


# ---------------------------------------------------------------- split switch (fake roots, fake ids)
def fake_roots():
    aw, tn = TMP / "fake-aw", TMP / "fake-tn"
    for root, files in ((aw, {"dev.txt": ["d_1", "d_2"], "train.txt": ["t_1", "t_2", "t_3"]}), (tn, {"test_challenge.txt": ["h_1", "h_2", "h_3"], "dev.txt": ["d_1", "d_2"], "train.txt": ["t_1", "t_2", "t_3"]})):
        (root / "data/datasets").mkdir(parents=True, exist_ok=True)
        for f, ids in files.items():
            (root / "data/datasets" / f).write_text("\n".join(ids) + "\n")
    return aw, tn


def test_split():
    aw, tn = fake_roots()
    tf = lambda name, ids: (TMP / name, run_split.make_task_file(TMP / name, ids, "fake"))
    opened = []
    real_open = builtins.open
    def spy(f, *a, **k):
        opened.append(str(f))
        return real_open(f, *a, **k)
    builtins.open = spy
    try:
        p, h = tf("held.json", ["h_1", "h_3"])
        r = run_split.resolve_split("test_challenge", p, h, aw_root=aw, test_root=tn)
        check("heldout ok", r["ids"] == ["h_1", "h_3"] and r["heldout"] and r["data_dir"] == str(tn / "data"))
        r = run_split.resolve_split("test_challenge", p, h, ids=["h_3"], aw_root=aw, test_root=tn)
        check("heldout ids subset", r["ids"] == ["h_3"])
        for name, args, kw in (("heldout without hash", ("test_challenge", p, None), {}), ("heldout wrong hash", ("test_challenge", p, "0" * 64), {}), ("heldout split dev", ("dev", p, h), {}),
                               ("heldout ids outside file", ("test_challenge", p, h), {"ids": ["h_2"]})):
            try:
                run_split.resolve_split(*args, aw_root=aw, test_root=tn, **kw)
                check(name + " refused", False)
            except run_split.SplitError:
                check(name + " refused", True)
        pm, hm = tf("mixed.json", ["h_1", "d_1"])
        for split in ("test_challenge", "dev"):
            try:
                run_split.resolve_split(split, pm, hm, aw_root=aw, test_root=tn)
                check(f"mixed dev+heldout refused in {split}", False)
            except run_split.SplitError:
                check(f"mixed dev+heldout refused in {split}", True)
        pd, hd = tf("dev.json", ["d_1", "d_2"])
        r = run_split.resolve_split("dev", pd, aw_root=aw, test_root=tn)
        check("dev ok default root", r["data_dir"] == str(aw / "data") and not r["heldout"])
        try:
            run_split.resolve_split("test_challenge", pd, hd, aw_root=aw, test_root=tn)
            check("dev tasks in heldout refused", False)
        except run_split.SplitError:
            check("dev tasks in heldout refused", True)
        pt, ht = tf("train.json", ["t_1"])
        try:
            run_split.resolve_split("dev", pt, aw_root=aw, test_root=tn)
            check("train tasks in dev split refused", False)
        except run_split.SplitError as e:
            check("train tasks in dev split refused (message points to --split train)", "--split train" in str(e))
        check("train ok", run_split.resolve_split("train", pt, aw_root=aw, test_root=tn)["ids"] == ["t_1"])
        # sample helpers
        ids = [f"s{i}_{j}" for i in range(10) for j in (1, 2, 3)]
        a, b = run_split.seeded_scenario_sample(ids, 4, 7), run_split.seeded_scenario_sample(ids, 4, 7)
        check("seeded scenario sample deterministic, whole scenarios", a == b and len(a) == 12 and len({t.rsplit('_', 1)[0] for t in a}) == 4)
    finally:
        builtins.open = real_open
    check("no path under data/tasks opened", not any("/tasks" in o for o in opened), str([o for o in opened if "/tasks" in o][:3]))
    # CLI wiring with fake roots (check-only: no AppWorld, no run folder)
    def cli(*extra, env=None):
        return subprocess.run([sys.executable, "-I", str(HARNESS), "--check-only", "--tag", "x", "--model", "m/t", "--aw-root", str(aw), "--test-root", str(tn), "--runs-root", str(TMP / "cli-runs"), *extra],
                              capture_output=True, text=True, env=env or {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]})
    r = cli("--arm", "a1", "--split", "test_challenge", "--task-file", str(TMP / "held.json"), "--task-file-sha256", run_split.sha256_file(TMP / "held.json"))
    check("cli heldout check-only ok", r.returncode == 0 and json.loads(r.stdout)["heldout"] is True, r.stdout + r.stderr)
    r = cli("--arm", "a1", "--split", "test_challenge", "--task-file", str(TMP / "held.json"))
    check("cli heldout without hash refused", r.returncode != 0 and "needs --task-file-sha256" in (r.stdout + r.stderr))
    r = cli("--arm", "a1", "--split", "test_challenge", "--task-file", str(TMP / "dev.json"), "--task-file-sha256", run_split.sha256_file(TMP / "dev.json"))
    check("cli dev tasks in heldout refused", r.returncode != 0)
    for arm in ("a1s", "a1sp", "ks", "a1m"):
        r = cli("--arm", arm, "--split", "test_challenge", "--task-file", str(TMP / "held.json"), "--task-file-sha256", run_split.sha256_file(TMP / "held.json"), "--size", "20", "--pad-file", "x", "--memory-file", "x")
        check(f"cli heldout refuses oracle arm {arm}", r.returncode != 0 and "cannot run on held-out" in (r.stdout + r.stderr))
    for flag in ("--mock", "--dry-run"):
        r = subprocess.run([sys.executable, "-I", str(HARNESS), flag, "--tag", "x", "--arm", "a1", "--model", "m/t", "--split", "test_challenge", "--aw-root", str(aw), "--test-root", str(tn), "--runs-root", str(TMP / "cli-runs"),
                            "--task-file", str(TMP / "held.json"), "--task-file-sha256", run_split.sha256_file(TMP / "held.json")], capture_output=True, text=True)
        check(f"cli heldout refuses {flag}", r.returncode != 0 and "refuses --mock and --dry-run" in (r.stdout + r.stderr))
    check("no run folder was created by any refusal", not (TMP / "cli-runs").exists())
    r = cli("--arm", "a1", "--split", "dev", "--task-file", str(TMP / "dev.json"))
    check("cli dev default root", r.returncode == 0 and json.loads(r.stdout)["data_dir"] == str(aw / "data"), r.stdout + r.stderr)
    # the gate (RQ phase file) offline, through --check-only
    base = {"phase": True, "stage": "RQ", "auth": "AUTH-079", "split": "dev", "model": "m/t", "base_url": "http://x/v1", "arms": ["a1", "pol"], "request_ceiling": 100, "min_interval_floor_s": 0.01,
            "max_requests_per_min": 600, "max_parallel": 3, "out_tokens_per_min": 100000, "aggregate_min_interval_s": 0.01, "expires": "2099-01-01", "phase_dir": str(TMP / "phase-gate")}
    def gate(mod, split="dev", tfile="dev.json", arm="a1", extra=()):
        d = {**base, **mod}
        (TMP / "pf.json").write_text(json.dumps(d))
        return cli("--arm", arm, "--split", split, "--task-file", str(TMP / tfile), "--phase-auth", str(TMP / "pf.json"), "--base", "http://x/v1", *extra)
    r = gate({})
    check("gate RQ dev accepted", r.returncode == 0 and json.loads(r.stdout)["gate"] == "accepted", r.stdout + r.stderr)
    check("gate check-only creates no phase dir", not (TMP / "phase-gate").exists())
    for name, mod in (("auth format", {"auth": "AUTH-76"}), ("split mismatch", {"split": "train"}), ("expired", {"expires": "2020-01-01"}), ("unknown stage", {"stage": "X"}), ("model", {"model": "other"})):
        r = gate(mod)
        check(f"gate refuses {name}", r.returncode != 0 and "REFUSED by the phase gate" in (r.stdout + r.stderr), r.stdout + r.stderr)
    hs = run_split.sha256_file(TMP / "held.json")
    r = gate({"split": "test_challenge", "task_file_sha256": hs}, "test_challenge", "held.json", extra=("--task-file-sha256", hs))
    check("gate heldout with pinned hash accepted", r.returncode == 0, r.stdout + r.stderr)
    r = gate({"split": "test_challenge", "task_file_sha256": "1" * 64}, "test_challenge", "held.json", extra=("--task-file-sha256", hs))
    check("gate heldout pinned hash mismatch refused", r.returncode != 0 and "task_file_sha256" in (r.stdout + r.stderr))
    r = gate({"split": "test_challenge"}, "test_challenge", "held.json", extra=("--task-file-sha256", hs))
    check("gate heldout without pinned hash refused", r.returncode != 0)
    r = gate({"stage": "C", "auth": "AUTH-076"})
    check("legacy stage C file admits the Stage C arms on dev", r.returncode == 0, r.stdout + r.stderr)
    r = gate({"stage": "C", "auth": "AUTH-076", "arms": ["pol"]}, arm="pol", extra=("--force-stub",))
    check("stage C file never admits a policy arm", r.returncode != 0 and "stage C files" in (r.stdout + r.stderr))
    r = gate({"data_root": str(TMP / "elsewhere")})
    check("gate pinned data_root mismatch refused", r.returncode != 0 and "data_root" in (r.stdout + r.stderr))


# ---------------------------------------------------------------- hooks and stubs
def test_hooks():
    # loader: real vs stub
    d = TMP / "rqdir"
    d.mkdir()
    for n in ("stub_config", "stub_exposure", "stub_control"):
        shutil.copy(RQ / f"{n}.py", d / f"{n}.py")
    try:
        run_hooks.load_policy(rq_dir=d)
        check("loader refuses a missing real module without a flag", False)
    except run_hooks.PolicyError:
        check("loader refuses a missing real module without a flag", True)
    m, src = run_hooks.load_policy(allow_stub=True, rq_dir=d)
    check("loader falls back to the stubs with the flag", all(v["kind"] == "stub" for v in src.values()))
    (d / "policy_control.py").write_text("class Controller:\n    def __init__(self, params): pass\n    def before_request(self, state): return {'action': 'continue', 'message': None, 'max_tokens': None, 'reason': 'real'}\n")
    m, src = run_hooks.load_policy(allow_stub=True, rq_dir=d)
    check("real module wins over the stub when present", src["control"]["kind"] == "real" and src["config"]["kind"] == "stub")
    m, src = run_hooks.load_policy(force_stub=True, rq_dir=d)
    check("force_stub overrides a real module", src["control"]["kind"] == "stub")
    (d / "policy_config.py").write_text("def other(): pass\n")
    try:
        run_hooks.load_policy(allow_stub=True, rq_dir=d)
        check("loader checks the required attribute", False)
    except run_hooks.PolicyError:
        check("loader checks the required attribute", True)
    # route
    r = run_hooks.route_from_args([0.2, 0.02, 0.6])
    check("route from price", abs(r["r"] - 0.1) < 1e-9 and abs(r["output_weight"] - 3.0) < 1e-9 and r["write_premium"] == 1.0 and r["cache_warm_expected"] is False)
    check("route override", run_hooks.route_from_args([0.2, 0.02, 0.6], 0.08, 1.25, 4.0, True) == {"r": 0.08, "write_premium": 1.25, "output_weight": 4.0, "cache_warm_expected": True})
    # config validation
    good = {"layout": "message", "exposure": "none", "control": "off", "why": "w"}
    check("config good", run_hooks.check_config(good)["control_params"] == {})
    for bad in ({**good, "layout": "x"}, {**good, "exposure": ""}, {**good, "control_params": []}, [], {**good, "exposure_params": {"f": lambda: 1}}):
        try:
            run_hooks.check_config(bad)
            check("config bad refused", False, str(bad))
        except (run_hooks.PolicyError, TypeError):
            check("config bad refused", True)
    cfg = run_hooks.check_config({**good, "exposure": "v", "control": "c"})
    check("components pol", run_hooks.effective_components("pol", cfg) == {"layout": "message", "exposure": True, "control": True})
    check("components pol_noexp", run_hooks.effective_components("pol_noexp", cfg)["exposure"] is False)
    check("aliases pol_noctl = pol_nocon, pol_fixcfg = pol_nolay", run_hooks.effective_components("pol_noctl", cfg)["control"] is False and run_hooks.effective_components("pol_fixcfg", {**cfg, "layout": "array"})["layout"] == "message")
    check("components pol_nocon", run_hooks.effective_components("pol_nocon", cfg)["control"] is False)
    check("components pol_nolay", run_hooks.effective_components("pol_nolay", {**cfg, "layout": "array"})["layout"] == "message")
    # exposure validation
    decl, info = run_hooks.check_exposure({"declare": ["a.b", "a__b", "x__y", "supervisor__show_profile", "zz__q"], "predictor_used": True, "why": "w"}, {"a__b", "x__y"}, {"supervisor__show_profile"}, 1)
    check("exposure normalises, dedups, drops unknown/core, truncates", decl == ["a__b"] and info["duplicates"] == ["a__b"] and info["core_dropped"] == ["supervisor__show_profile"] and info["unknown"] == ["zz__q"] and info["truncated"] == ["x__y"], str((decl, info)))
    try:
        run_hooks.check_exposure({"declare": "no"}, set(), set(), 5)
        check("exposure bad refused", False)
    except run_hooks.PolicyError:
        check("exposure bad refused", True)
    # control validation
    check("control continue", run_hooks.check_control({"action": "continue", "message": "x", "max_tokens": 5, "reason": "r"})["message"] is None)
    for bad in ({"action": "go"}, {"action": "inject", "message": ""}, {"action": "inject", "message": None}, {"action": "continue", "max_tokens": 0}, {"action": "continue", "max_tokens": True}, None):
        try:
            run_hooks.check_control(bad)
            check("control bad refused", False, str(bad))
        except run_hooks.PolicyError:
            check("control bad refused", True)
    st = run_hooks.make_state(1, 2, 3, 4, 5, [{"name": "a", "args_sha": "s", "error": False, "output_chars": 1, "search": False}], 17, 1.5)
    check("state keys", run_hooks.check_state(st))
    po = run_hooks.place_order_summary([{"name": "amazon__place_order", "error": True}, {"name": "amazon__place_order", "error": False}, {"name": "x", "error": True}])
    check("place_order summary", po == {"place_order_calls": 2, "place_order_errors": 1})
    # stubs: A1 identity
    sys.path.insert(0, str(RQ))
    import stub_config, stub_exposure, stub_control
    os.environ.pop("V5P_STUB_PROFILE", None)
    cfg = run_hooks.check_config(stub_config.deployment_config({"r": 0.1, "write_premium": 1.0, "output_weight": 3.0, "cache_warm_expected": False}, "m"))
    check("stub config is A1", (cfg["layout"], cfg["exposure"], cfg["control"]) == ("message", "none", "off"))
    cat = [{"name": n, "app": n.split("__")[0], "description": "", "parameters": {}} for n in ("supervisor__show_profile", "spotify__login", "venmo__a", "venmo__b", "amazon__c", "amazon__d")]
    out = stub_exposure.initial_exposure("i", cat, {}, {"variant": "none"}, None)
    check("stub exposure none declares nothing", out["declare"] == [] and out["predictor_used"] is False)
    seen = []
    out = stub_exposure.initial_exposure("i", cat, {}, {"n": 2}, lambda p: seen.append(p) or "x")
    check("stub exposure fixed uses the predictor once", out["declare"] == ["amazon__c", "amazon__d"] and len(seen) == 1 and out["predictor_used"])
    c = stub_control.Controller({})
    check("stub controller off continues", c.before_request(st)["action"] == "continue")


# ---------------------------------------------------------------- mock runs (real AppWorld environment, scripted model)
def write_taskfile(name, ids):
    p = TMP / name
    run_split.make_task_file(p, ids, "scratch test sample")
    return p


def mock(tag, arm, root, split="train", tf=None, profile="", extra=(), limit=2, phase=None, real=False):
    cmd = [VENV_PY, str(HARNESS), "--mock", "--tag", tag, "--arm", arm, "--model", "m/t", "--base", "http://localhost:1/v1", "--split", split, "--task-file", str(tf),
           "--limit", str(limit), "--price", "0.2,0.02,0.6", "--dump-requests", "--runs-root", str(root), *extra]
    if arm.startswith("pol"):
        cmd += (["--force-stub"] if not real else []) + ["--loo-history"]
    if phase:
        cmd += ["--mock-phase", "--phase-auth", str(phase), "--min-interval", "0.01"]
    env = {"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "V5P_STUB_PROFILE": profile}
    r = subprocess.run(cmd, capture_output=True, text=True, env=env, cwd=str(PK.parents[1]))
    return r, root / tag


def stripped(rows):
    drop = {"ts", "latency_s", "run", "id", "gen"}
    return [{k: v for k, v in r.items() if k not in drop} for r in rows]


def build_original(dev_tf):
    """The Stage C harness with its two path constants moved into TMP (so that its mock runs write nothing in the package)."""
    s = (TOOLS / "v5_phasec.py").read_text()
    s = s.replace('WS = pathlib.Path(__file__).resolve().parents[3]', f'WS = pathlib.Path("{PK.parents[1]}")')
    s = s.replace('PILOT = WS / "design/package-v5/inputs/pilot"', f'PILOT = pathlib.Path("{TMP / "orig-pilot"}")')
    (TMP / "v5_phasec_patched.py").write_text(s)
    (TMP / "orig-pilot/local").mkdir(parents=True)


def run_original(tag, arm, dev_ids):
    tf = TMP / "orig-pilot/tasks.json"
    tf.write_text(json.dumps({"tasks": dev_ids}))
    cmd = [VENV_PY, str(TMP / "v5_phasec_patched.py"), "--mock", "--tag", tag, "--arm", arm, "--model", "m/t", "--base", "http://localhost:1/v1", "--task-file", str(tf), "--limit", "2", "--price", "0.2,0.02,0.6"]
    r = subprocess.run(cmd, capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"]}, cwd=str(PK.parents[1]))
    return r, TMP / "orig-pilot/local/runs-scads" / tag


REAL_OK = all((RQ / f"{n}.py").exists() for n in ("policy_config", "policy_exposure", "policy_control"))


def test_mock_runs():
    train = [l.strip() for l in open(AW + "/data/datasets/train.txt") if l.strip()][:4]
    dev = [l.strip() for l in open(AW + "/data/datasets/dev.txt") if l.strip()][:4]
    tf, dtf = write_taskfile("train4.json", train), write_taskfile("dev4.json", dev)
    build_original(dtf)
    R = TMP / "runs"
    if REAL_OK:      # real modules (WS1 to WS3), exercised with a named variant of each through the offline-only override: exposure 'retrieve' (no predictor), control 'guard-safe' plus a nudge
        import policy_control
        (TMP / "real-override.json").write_text(json.dumps({"exposure": "retrieve", "exposure_params": {"variant": "retrieve", "k": 5}, "control": "guard-safe",
                                                             "control_params": policy_control.variant_params("guard-safe", inject_at_step=3, inject_message="[real] nudge", max_tokens=4000)}))
    jobs = {
        "a1": lambda: mock("t-a1", "a1", R, tf=tf),
        "pol_a1": lambda: mock("t-pol-a1", "pol", R, tf=tf, profile=""),
        "exp": lambda: mock("t-exp", "pol", R, tf=tf, profile="expose"),
        "arr": lambda: mock("t-arr", "pol", R, tf=tf, profile="array,expose"),
        "inj": lambda: mock("t-inj", "pol", R, tf=tf, profile="inject"),
        "stop": lambda: mock("t-stop", "pol", R, tf=tf, profile="stop"),
        "stoperr": lambda: mock("t-stoperr", "pol", R, tf=tf, profile="stoperr"),
        "noexp": lambda: mock("t-noexp", "pol_noexp", R, tf=tf, profile="expose,inject"),
        "nocon": lambda: mock("t-nocon", "pol_nocon", R, tf=tf, profile="expose,inject"),
        "nolay": lambda: mock("t-nolay", "pol_nolay", R, tf=tf, profile="array,expose"),
        "boom": lambda: mock("t-boom", "pol", R, tf=tf, profile="boom"),
        "boom_ok": lambda: mock("t-boom-ok", "pol", R, tf=tf, profile="boom", extra=("--max-policy-errors", "9")),
        "noloo": lambda: subprocess.run([VENV_PY, str(HARNESS), "--mock", "--tag", "t-noloo", "--arm", "pol", "--model", "m/t", "--split", "train", "--task-file", str(tf), "--force-stub", "--runs-root", str(R)],
                                        capture_output=True, text=True, env={"PATH": os.environ["PATH"], "HOME": os.environ["HOME"], "V5P_STUB_PROFILE": "expose"}),
        **({"real": lambda: mock("t-real", "pol", R, tf=tf, real=True, extra=("--config-override", str(TMP / "real-override.json")))} if REAL_OK else {}),
        "scds": lambda: mock("scds-c1-pol-p1-c1", "pol", R, tf=tf, profile="expose,inject"),
        "n_a1": lambda: mock("n-a1", "a1", R, split="dev", tf=dtf),
        "n_ta": lambda: mock("n-ta", "ta", R, split="dev", tf=dtf),
        "n_h": lambda: mock("n-h", "h", R, split="dev", tf=dtf),
        "o_a1": lambda: run_original("o-a1", "a1", dev[:2]),
        "o_ta": lambda: run_original("o-ta", "ta", dev[:2]),
        "o_h": lambda: run_original("o-h", "h", dev[:2]),
    }
    res = {}
    with cf.ThreadPoolExecutor(4) as ex:
        futs = {k: ex.submit(f) for k, f in jobs.items()}
        for k, f in futs.items():
            res[k] = f.result()
    out = lambda k: (res[k][0].stdout + res[k][0].stderr)[-600:] if isinstance(res[k], tuple) else (res[k].stdout + res[k].stderr)[-600:]
    rc = lambda k: res[k][0].returncode if isinstance(res[k], tuple) else res[k].returncode
    path = lambda k: res[k][1]
    for k in jobs:
        if k not in ("boom", "noloo"):
            check(f"run {k} exits 0", rc(k) == 0, out(k))
    # 1. pol with the A1 stubs reproduces A1 exactly
    a, p = jl(path("a1") / "trace/requests.jsonl"), jl(path("pol_a1") / "trace/requests.jsonl")
    check("pol(A1 stubs) body hashes equal A1's", len(a) == len(p) > 5 and [(x["task"], x["body_sha"], x["max_tokens"]) for x in a] == [(x["task"], x["body_sha"], x["max_tokens"]) for x in p])
    check("pol(A1 stubs) calls.jsonl equals A1's (modulo ts/latency/run/id)", stripped(jl(path("a1") / "trace/calls.jsonl")) == [dict(x, arm="a1") for x in stripped(jl(path("pol_a1") / "trace/calls.jsonl"))])
    pol = jl(path("pol_a1") / "trace/policy.jsonl")
    check("policy.jsonl: config, exposure(off), task summaries", [r["kind"] for r in pol].count("config") == 1 and [r["kind"] for r in pol].count("exposure") == 2 and [r["kind"] for r in pol].count("task_summary") == 2 and not any(r["kind"] == "control" for r in pol))
    # 2. new harness vs the Stage C harness for a1, ta, h
    for arm in ("a1", "ta", "h"):
        o, n = stripped(jl(path(f"o_{arm}") / "trace/calls.jsonl")), stripped(jl(path(f"n_{arm}") / "trace/calls.jsonl"))
        check(f"{arm}: calls.jsonl identical to Stage C harness output", o == n and len(o) > 5, f"{len(o)} vs {len(n)}")
        so, sn = json.load(open(path(f"o_{arm}") / "stats.json"))["tasks"], json.load(open(path(f"n_{arm}") / "stats.json"))["tasks"]
        drop = {"seconds", "place_order_calls", "place_order_errors"}
        check(f"{arm}: stats.json records identical apart from new additive keys", all({k: v for k, v in so[t].items() if k not in drop} == {k: v for k, v in sn[t].items() if k not in drop} for t in so), arm)
        eo, en = json.load(open(path(f"o_{arm}") / "evaluation.json"))["individual"], json.load(open(path(f"n_{arm}") / "evaluation.json"))["individual"]
        check(f"{arm}: evaluation success flags identical", {t: v["success"] for t, v in eo.items()} == {t: v["success"] for t, v in en.items()} and len(eo) == 2)
        check(f"{arm}: events and queries files identical", [r for r in jl(path(f"o_{arm}") / "events.jsonl")] == [r for r in jl(path(f"n_{arm}") / "events.jsonl")] and jl(path(f"o_{arm}") / "queries.jsonl") == jl(path(f"n_{arm}") / "queries.jsonl"))
        check(f"{arm}: no policy file for a non-policy arm", not (path(f"n_{arm}") / "trace/policy.jsonl").exists())
        check(f"{arm}: place_order counts present", all("place_order_calls" in sn[t] for t in sn))
    # 3. exposure: predictor request, declared list in the trace and in the tools array
    c = jl(path("exp") / "trace/calls.jsonl")
    ex = [r for r in jl(path("exp") / "trace/policy.jsonl") if r["kind"] == "exposure"]
    check("exposure: one predictor request with no tools, then 20 tools", c[0]["n_tools"] == 0 and {r["n_tools"] for r in c[1:7]} == {20} and len(ex) == 2 and ex[0]["declared"] and ex[0]["predictor_used"] and ex[0]["predictor_calls"] == 1)
    check("exposure: loo flag passes the task's scenario", ex[0]["exclude_scenarios"] == [ex[0]["task"].rsplit("_", 1)[0]])
    st = json.load(open(path("exp") / "stats.json"))["tasks"]
    check("exposure: stats carry the declared names", all(len(r["declared_names"]) == 20 and r["policy"]["info"]["declared_n"] == 3 for r in st.values()))
    # 4. array layout: definitions appended to the tools array after a search
    ca = [r["n_tools"] for r in jl(path("arr") / "trace/calls.jsonl")]
    check("array layout: tools array grows after a search (20 -> 23) and prefix hash differs per size", 20 in ca and 23 in ca and ca.index(23) > ca.index(20))
    check("array layout: appended recorded", all(r.get("appended_n", 0) >= 1 for r in json.load(open(path("arr") / "stats.json"))["tasks"].values()))
    # 5. inject and max_tokens reach the request and persist
    rq = [r for r in jl(path("inj") / "trace/requests.jsonl") if r["task"] == train[0]]
    msg = "[stub] reminder"
    check("inject: a user turn with the message is in the request after step 3", any(r["last_role"] == "user" and (r["last_head"] or "").startswith(msg) for r in rq))
    check("inject: the message persists in later requests (message count does not drop)", [r["n_messages"] for r in rq] == sorted(r["n_messages"] for r in rq) and rq[3]["n_messages"] - rq[2]["n_messages"] >= 3)
    check("max_tokens: 16384 before step 2, 777 from step 2 on", [r["max_tokens"] for r in rq] == [16384, 16384] + [777] * (len(rq) - 2), str([r["max_tokens"] for r in rq]))
    ctl = [r for r in jl(path("inj") / "trace/policy.jsonl") if r["kind"] == "control" and r["task"] == train[0]]
    check("inject: every controller decision is in policy.jsonl", [r["step"] for r in ctl] == list(range(len(ctl))) and [r["action"] for r in ctl].count("inject") == 1 and ctl[3]["message"].startswith(msg))
    check("controller sees growing cumulative tokens and the calls list", ctl[2]["state"]["prompt_tokens"] > ctl[1]["state"]["prompt_tokens"] and ctl[4]["state"]["n_calls"] == 4 and ctl[0]["state"]["declared_n"] == 17)
    # 6. stop ends the task, is recorded, and the task is still evaluated
    for k, why in (("stop", "stub stop at step 5"), ("stoperr", "2 calls ended in an error")):
        st = json.load(open(path(k) / "stats.json"))["tasks"]
        tr = jl(path(k) / "trace/calls.jsonl")
        check(f"{k}: terminated policy_stop with reason, no exception", all(r["terminated"] == "policy_stop" and r["exception"] is None and why in r["policy_stop"]["reason"] for r in st.values()), str(list(st.values())[0].get("policy_stop")))
        check(f"{k}: no request after the stop", all(r["calls"] == r["policy_stop"]["step"] for r in st.values()) and len(tr) == sum(r["calls"] for r in st.values()))
        check(f"{k}: stopped tasks are evaluated", set(json.load(open(path(k) / "evaluation.json"))["individual"]) == set(st))
        check(f"{k}: policy_stop line in policy.jsonl", sum(1 for r in jl(path(k) / "trace/policy.jsonl") if r["kind"] == "policy_stop") == 2)
    sc = [r for r in jl(path("stoperr") / "trace/policy.jsonl") if r["kind"] == "control"]
    check("stoperr: the controller saw errored calls in state['calls'] (stop only after the second)", [r["action"] for r in sc].count("stop") == 2 and all(r["step"] >= 3 for r in sc if r["action"] == "stop"))
    # 7. ablations
    c = jl(path("noexp") / "trace/calls.jsonl")
    check("pol_noexp: no predictor request, 17 tools, control still active", all(r["n_tools"] == 17 for r in c) and any(r["kind"] == "control" for r in jl(path("noexp") / "trace/policy.jsonl")) and any(r["last_role"] == "user" and (r["last_head"] or "").startswith(msg) for r in jl(path("noexp") / "trace/requests.jsonl")))
    c = jl(path("nocon") / "trace/calls.jsonl")
    check("pol_nocon: exposure on, no controller decisions, 16384 caps", c[0]["n_tools"] == 0 and not any(r["kind"] == "control" for r in jl(path("nocon") / "trace/policy.jsonl")) and {r["max_tokens"] for r in jl(path("nocon") / "trace/requests.jsonl")} == {16384})
    c = [r["n_tools"] for r in jl(path("nolay") / "trace/calls.jsonl")]
    check("pol_nolay: exposure on but layout forced to message (never above 20 tools)", max(c) == 20 and 23 not in c)
    # 8. fail fast and tolerance
    check("controller exception stops the run (rc 3) and is logged", rc("boom") == 3 and any(r["kind"] == "error" and r["where"] == "controller" for r in jl(path("boom") / "trace/policy.jsonl")))
    check("--max-policy-errors tolerates and continues", rc("boom_ok") == 0 and sum(1 for r in jl(path("boom_ok") / "trace/policy.jsonl") if r["kind"] == "error") == 2)
    check("train run with exposure refuses without --loo-history", res["noloo"].returncode != 0 and "--loo-history" in (res["noloo"].stdout + res["noloo"].stderr))
    if REAL_OK:
        ex = [r for r in jl(path("real") / "trace/policy.jsonl") if r["kind"] == "exposure"]
        ct = [r for r in jl(path("real") / "trace/policy.jsonl") if r["kind"] == "control" and r["task"] == train[0]]
        pe = jl(path("real") / "trace/policy.jsonl")[0]
        check("real modules: sources recorded as real", all(v["kind"] == "real" for v in pe["sources"].values()))
        check("real exposure 'retrieve': 5 tools declared from the harness' catalogue, no predictor, scenario left out", all(len(r["declared"]) == 5 and not r["unknown"] and r["predictor_calls"] == 0 and r["exclude_scenarios"] for r in ex) and len(ex) == 2, str(ex[:1])[:400])
        check("real control 'guard-safe': decisions logged, the nudge injected at step 3, cap 4000 reaches the request", [r["action"] for r in ct].count("inject") == 1 and {r["max_tokens"] for r in jl(path("real") / "trace/requests.jsonl")} == {4000})
    # 9. traces load in stagec_analysis
    chk = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, {str(TOOLS)!r}); import stagec_analysis as A; d=A.load('dsflash','pol','c1'); "
                          f"k=sorted(d); print(len(d), all(len(v['ok'])>3 for v in d.values()), round(A.bill(d[k[0]]['ok']),0)>0, sorted(set(v['tag'] for v in d.values())))"],
                         capture_output=True, text=True, env={"PATH": os.environ["PATH"], "STAGEC_RUNS": str(R)})
    check("traces load in stagec_analysis (load, bill)", chk.returncode == 0 and chk.stdout.startswith("2 True True"), chk.stdout + chk.stderr)
    return R, tf


def test_mock_phase(R, tf):
    """The live machinery (gate, shared limiter, request ceiling, ledgers) against the scripted model."""
    pd = TMP / "phase-mock"
    pf = TMP / "phase-mock.json"
    base = {"phase": True, "stage": "RQ", "auth": "AUTH-079", "split": "train", "model": "m/t", "base_url": "http://localhost:1/v1", "arms": ["a1", "pol"], "request_ceiling": 8, "min_interval_floor_s": 0.01,
            "max_requests_per_min": 6000, "max_parallel": 3, "out_tokens_per_min": 1000000, "aggregate_min_interval_s": 0.01, "expires": "2099-01-01", "phase_dir": str(pd)}
    pf.write_text(json.dumps(base))
    r, run = mock("ph-pol", "pol", R, tf=tf, phase=pf, limit=4)
    out = r.stdout + r.stderr
    check("mock-phase: the request ceiling stops the run (rc 3)", r.returncode == 3 and "ceiling" in out, out[-400:])
    ledger = [json.loads(l) for l in open(pd / "ledger-ph-pol.jsonl")]
    check("mock-phase: ledger holds the 8 done lines of the ceiling", sum(1 for x in ledger if x["kind"] == "done") == 8 and sum(1 for x in ledger if x["kind"] == "pending") >= 8)
    st = json.load(open(pd / "limiter-state.json"))
    check("mock-phase: shared limiter counted the attempts", st["issued"] >= 8 and not st["inflight"])
    pf.write_text(json.dumps({**base, "request_ceiling": 5000}))
    r, run = mock("ph-pol2", "pol", R, tf=tf, phase=pf, limit=2)
    check("mock-phase: runs to completion under the ceiling", r.returncode == 0, (r.stdout + r.stderr)[-400:])
    (pd / "STOP-m-t").write_text("{}")
    r, run = mock("ph-pol3", "pol", R, tf=tf, phase=pf, limit=2)
    check("mock-phase: a stop flag halts the run", r.returncode == 3 and "stop flag" in (r.stdout + r.stderr))
    pf.write_text(json.dumps({**base, "split": "dev"}))
    r, run = mock("ph-pol4", "pol", R, tf=tf, phase=pf, limit=2)
    check("mock-phase: split mismatch refused by the gate", r.returncode != 0 and "REFUSED by the phase gate" in (r.stdout + r.stderr))


def test_driver():
    sys.path.insert(0, str(RQ))
    import run_drive
    run_drive.selftest(TMP / "drive")
    check("driver selftest", True)


if __name__ == "__main__":
    try:
        test_split()
        test_hooks()
        R, tf = test_mock_runs()
        test_mock_phase(R, tf)
        if (RQ / "run_drive.py").exists():
            test_driver()
    finally:
        keep = os.environ.get("WS5_KEEP_TMP")
        if not keep:
            shutil.rmtree(TMP, ignore_errors=True)
    if FAILS:
        print(f"{len(FAILS)} FAILED of {N[0]} checks")
        sys.exit(1)
    print(f"{N[0]} checks")
    print("ALL OK")
