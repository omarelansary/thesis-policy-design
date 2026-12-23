#!/usr/bin/env python
"""[RQ-PROGRAMME POLICY HARNESS (WS5, 2026-12-13; AUTH-078 programme, live use needs the human's phase file). Copy of tools/v5_phasec.py (Stage C): ledger, limiter, retry policy, logging and trace format (trace/calls.jsonl, stats.json, evaluation.json, queries.jsonl, events.jsonl) are unchanged; arms a1, ta, h, ps, ca, k0 and the Stage C oracle arms keep their code paths. Added: (1) arm `pol` = A1 with the three policy modules of contract v1.1 (tools/rq/policy_config.py, policy_exposure.py, policy_control.py) called at their decision points: deployment_config once per run, initial_exposure once per task before the first agent request, Controller.before_request before every agent request; ablations pol_noexp (exposure off), pol_nocon = pol_noctl (control off), pol_nolay = pol_fixcfg (layout forced to the default message layout); (2) --split dev|train|test_challenge with the frozen, hashed task file for held-out (tools/rq/run_split.py); (3) trace/policy.jsonl: every policy decision; (4) gate: stage "RQ" phase files; (5) offline flags --check-only, --mock-phase, --dump-requests. Stubs (tools/rq/stub_*.py) only with --allow-stub/--force-stub and never live.]
[ScaDS + H COPY (AUTH-072, INT-T-113, Option A0 of design/package-v5/19-provisional-experimental-designs.md). Source 1: design/package-v5/tools/v5_pilot_scads.py (sha256 309eff835a69a78e8c7dae912aa536d3945f1bcd9dcc2165d702debeb6cf0b1b), the pinned harness of the DeepSeek study. Source 2: the group-B diff of design/package-v5/tools/v5_pilot_gb.py against v5_pilot.py (arm `h`, the staged hybrid of AUTH-047 including the AU5 corrections), applied by patch (seven clean hunks; the docstring and the OpenRouter cap hunks are replaced by the changes below). Changes against the ScaDS harness: (1) the new arm `h`: stage 1 is the benchmark's predictor (one billed call, up to 20 tools, as in ps), stage 2 is A1's fixed surface (15 core tools, tools__search, tools__call) plus the predicted non-core tools, constant within a task; a failed predictor call stops the run (AU5); (2) its own ledger `local/ledger-scads-h.jsonl` and a request ceiling of 2,400 (AUTH-072). No other arm's code path is changed.]
V5 pilot harness (AUTH-038, INT-T-062): K0 (every definition declared) against A1 (fixed tool surface) on AppWorld dev tasks.

AppWorld's own `simplified_function_calling` agent, its prompts as shipped (instructions.txt, demos.json), step cap 50, its evaluator and a
new AppWorld root per run (issue #203), as in `p1_memory.py`. The API predictor is not used. Differences between the arms, and only these:
  k0  all definitions except AppWorld's own `api_docs` app (469) declared in AppWorld's own order.
  a1  a constant tools array (`tools/fixed_surface/`): the 15 core definitions (every supervisor API and every login), `tools__search`
      and `tools__call`. A search returns the top-k BM25 definitions as TEXT; any tool is run through `tools__call(name, arguments)`. A
      discovered tool called by its own name is intercepted (not run) and counted, because in a real deployment an undeclared tool cannot
      be called; the error names `tools__call`. Core tools may be called directly. Optional `--surface-note` appends one paragraph that
      describes the surface to A1's system message (off by default; see the pre-run reviews: the shipped prompt and demos call tools directly).
Spend safety (AUTH-038, absolute maximum $10): a ledger (`--ledger`, live runs only the default path, which must exist: `--init-ledger`)
holds a "pending" estimate line before every request and a "done" line with the larger of the provider-billed and the computed cost after
it; the total is read before EVERY request and the run stops if total plus reserve would pass `--global-cap` (at most 9.50). Failed attempts are
ledgered at a pessimistic estimate. Spend anomalies (usage or cost missing, zero, negative, non-finite, a non-GMICloud provider) stop the run.
The provider's own key usage (GET /key, no model request) is compared with the ledger at the start of every task. SDK retries are off
(`max_retries=0`); AppWorld's own retry loop is limited by `--max-retries`; both arms send the same `max_tokens`.
Isolation: only the task ids of `--task-file` (dev; the pilot's five scenarios) may run; the AppWorld data root is the train/dev install; the
test_normal root is never referenced. `--dry-run` sends nothing; `--mock` drives the real environment with a scripted model (no key, no network,
own ledger; `--mock-fault` injects spend and HTTP faults to verify the stops).
Keys only from the environment (`--key-env`), never printed or written; the variable is popped from the environment after use. Run live from a
scrubbed environment (see `run_scripts/pilot_run.sh`).
"""
import argparse, collections, copy, datetime, hashlib, json, math, os, pathlib, random, re, sys, time, traceback

WS = pathlib.Path(__file__).resolve().parents[3]
AW = pathlib.Path(os.path.expanduser("~/r3-work"))
sys.path.insert(0, str(WS / "design/package-v5/tools/fixed_surface"))
sys.path.insert(0, str(WS / "design/package-v5/tools/rq"))
import run_split, run_hooks  # noqa: E402  (pure Python; no AppWorld)
PILOT = WS / "design/package-v5/inputs/pilot"
DEFAULT_LEDGER = PILOT / "local/ledger-scads-h.jsonl"      # ScaDS copy: its own ledger, in REFERENCE UNITS (not money; ScaDS is free)
BASELINE = PILOT / "local/scads-baseline.json"
RUNS_DIR = "local/runs-scads"
SEARCH, CALL = "tools__search", "tools__call"
SURFACE_NOTE = ("Tool access in this session: the tools you can call directly are the supervisor APIs and the login APIs, plus two helper "
                f"tools. All other APIs of the apps are not listed. Use {SEARCH} with keywords to find the tool you need; it returns the full "
                f"definitions of the best matches. Then run any tool, including those a search returned, with {CALL}(name=..., arguments=...). "
                "Tools that are not listed cannot be called by their own name.")

ap = argparse.ArgumentParser()
ap.add_argument("--tag")
ap.add_argument("--arm", choices=["k0", "a1", "ks", "ps", "a1m", "ca", "h", "ta", "a1s", "a1sp", "pol", "pol_noexp", "pol_nocon", "pol_nolay", "pol_noctl", "pol_fixcfg", "pol_mtool", "pol_mproc", "pol_mwrong", "pol_mnote", "pol_full", "pol_mwchk"], help="pol the policy arm (A1 surface plus the three policy modules); pol_noexp/pol_nocon/pol_nolay switch exposure/control/layout off; h the staged hybrid (predictor, then A1's surface plus the predicted tools; AUTH-047); ca the benchmark's ReAct code agent (no tools declared); k0 all declared; a1 fixed surface; ks catalogue of --size (core + required + random distractors); ps benchmark predicted subset; a1m a1 + seeds from --memory-file")
ap.add_argument("--size", type=int, default=0, help="ks only: declared tools in total")
ap.add_argument("--dist-seed", type=int, default=20261111, help="ks only: constant of the per-task distractor permutation")
ap.add_argument("--phase-auth", default=os.environ.get("E_PHASE_AUTH_FILE", ""), help="Stage C live runs: the human's phase authorisation file (JSON; see inputs/stagec/)")
ap.add_argument("--pad-file", default="", help="a1sp only: JSON {task id: total number of declared non-core tools (needed plus distractors), at most 12}")
ap.add_argument("--check-params", default="", help="check-step arms only: JSON overriding the guard defaults (policy_waste_guard.DEFAULT) and recheck_until")
ap.add_argument("--memory-file", default="", help="a1m only: JSON {task id: [seed tool names]} built by build_memory_seeds.py")
ap.add_argument("--mem-file", default="", help="pol_m* arms only (WS8, AUTH-093; train/dev only): JSON {task: {tools: [names] or null, user_text: str, system_text: str}}; tools replaces the predictor call for that task, the texts are appended to the task message / the system message; a task without an entry runs as pol_nocon")
ap.add_argument("--split", default="dev", choices=list(run_split.SPLITS), help="dev (default) and train: data root aw-root; test_challenge: the held-out root, only with a frozen task file and --task-file-sha256")
ap.add_argument("--task-file-sha256", default="", help="sha256 of the task file (required for test_challenge; checked in every split when given)")
ap.add_argument("--aw-root", default=run_split.DEFAULT_AW_ROOT, help="train/dev AppWorld install (tests use a fake one)")
ap.add_argument("--test-root", default=run_split.DEFAULT_TEST_ROOT, help="held-out AppWorld install")
ap.add_argument("--runs-root", default="", help="folder of the run directories (default local/runs-scads for dev, local/runs-rq-train, local/runs-rq-heldout under inputs/pilot)")
ap.add_argument("--route-r", type=float, default=None, help="pol: cached-read price / fresh price (default from --price)")
ap.add_argument("--route-write-premium", type=float, default=1.0, help="pol: cache-write price / fresh price")
ap.add_argument("--route-output-weight", type=float, default=None, help="pol: output price / fresh price (default from --price)")
ap.add_argument("--route-cache-warm", action="store_true", help="pol: requests of consecutive sessions are expected to share a warm prefix")
ap.add_argument("--allow-stub", action="store_true", help="offline only: use tools/rq/stub_*.py where the real policy module is missing")
ap.add_argument("--force-stub", action="store_true", help="offline only: use the stubs even when the real modules exist (A1-equivalence tests)")
ap.add_argument("--history-file", default="", help="pol: JSON built by policy_exposure.build_history from the TRAIN split only; passed to initial_exposure")
ap.add_argument("--loo-history", action="store_true", help="pol: exposure_params['exclude_scenarios'] = [the task's scenario] (contract v1.1; required for any train-task pilot)")
ap.add_argument("--policy-mode", default="v0", choices=["v0", "v0_forcectl", "resolved", "point", "static"], help="pol*: mode passed to deployment_config (v0 = POLICY-V0; v0_forcectl = v0 with control guard-safe forced, the gpt-oss ablation check)")
ap.add_argument("--config-override", default="", help="offline only (--mock/--check-only/--dry-run): JSON file merged over deployment_config's result, to exercise a chosen exposure/control variant of the real modules; never live")
ap.add_argument("--predictor-extra-body", default="", help="pol*: JSON object merged into extra_body of the exposure predictor request only (WS7, AUTH-082; e.g. {\"chat_template_kwargs\": {\"thinking\": false}}); empty = nothing sent (phase B behaviour)")
ap.add_argument("--max-policy-errors", type=int, default=0, help="policy-module exceptions tolerated before the run stops (default 0: fail fast)")
ap.add_argument("--max-declared", type=int, default=40, help="pol: safety cut of the exposure module's declared list (recorded when it bites)")
ap.add_argument("--dump-requests", action="store_true", help="write trace/requests.jsonl: body hash, max_tokens, message count and the last message head of every request (local file)")
ap.add_argument("--check-only", action="store_true", help="validate split, task file, gate arguments and policy modules, print a summary and exit (no AppWorld, no run folder, no request)")
ap.add_argument("--mock-phase", action="store_true", help="with --mock: apply the phase gate, the limiter and the request ceiling to the scripted model (offline test of the live machinery)")
ap.add_argument("--model")
ap.add_argument("--base", default=os.environ.get("SCADS_BASE_URL", ""))
ap.add_argument("--key-env", default="SCADS_API_KEY")
ap.add_argument("--provider", default="scads", help="unused on ScaDS (no provider pin)")
ap.add_argument("--temperature", type=float, default=0.0)
ap.add_argument("--seed", type=int, default=100)
ap.add_argument("--timeout", type=float, default=300.0)
ap.add_argument("--max-retries", type=int, default=2, help="AppWorld's own retry loop (default there is 500)")
ap.add_argument("--max-tokens", type=int, default=16384, help="sent in both arms; bounds the cost of one request")
ap.add_argument("--k", type=int, default=3, help="matches per search (a1)")
ap.add_argument("--surface-note", action="store_true", help="a1 only: append SURFACE_NOTE to the system message")
ap.add_argument("--reasoning-effort", default="", help="sent as reasoning.effort (GLM-5.3); empty = not sent")
ap.add_argument("--reasoning-enabled", action="store_true", help="sent as reasoning.enabled=true (MiniMax-M3)")
ap.add_argument("--price", default="", help="input,cached_input,output dollars per million tokens (required for live runs)")
ap.add_argument("--task-file", default=str(PILOT / "PILOT-TASKS.json"))
ap.add_argument("--ids", nargs="*")
ap.add_argument("--limit", type=int)
ap.add_argument("--ledger", default=str(DEFAULT_LEDGER))
ap.add_argument("--global-cap", type=float, default=40.0, help="reference units, not money (ScaDS is free)")
ap.add_argument("--task-cap", type=float, default=0.75)
ap.add_argument("--reserve", type=float, default=0.10)
ap.add_argument("--max-calls", type=int, default=800)
ap.add_argument("--min-interval", type=float, default=8.0, help="seconds between two requests (AUTH-042: at most 10 requests per minute; the harness is sequential, one in flight)")
ap.add_argument("--out-tokens-per-min", type=int, default=7000, help="sliding-window pacing on output tokens (the key allows 10,000 per minute)")
ap.add_argument("--max-requests-total", type=int, default=900, help="requests in the ScaDS ledger in all (AUTH-042: at most about 900)")
ap.add_argument("--key-headroom", type=float, default=0.45, help="stop cleanly before a task when the key's own limit has less than this left (at least 0.10)")
ap.add_argument("--init-ledger", action="store_true", help="create the live ledger and the provider-usage baseline, then exit")
ap.add_argument("--credit", action="store_true", help="print the ledger total, the provider-side usage since the pilot began and the key limit, then exit")
ap.add_argument("--funds", action="store_true", help="print the account balance and the key's limit headroom (GET /credits and /key; no model request), then exit")
ap.add_argument("--dry-run", action="store_true")
ap.add_argument("--mock", action="store_true")
ap.add_argument("--mock-fault", default="none", choices=["none", "cost_missing", "cost_zero", "cost_negative", "cost_string", "usage_missing",
                                                          "http_402", "http_400", "http_400_big", "http_400_ctx", "timeout_always", "other_provider", "no_provider", "ntools"])
args = ap.parse_args()

# ---- validation before anything is created
live = not (args.dry_run or args.mock or args.init_ledger or args.credit or args.funds or args.check_only)
POLICY = args.arm in run_hooks.POL_ARMS
PRED_EXTRA = json.loads(args.predictor_extra_body) if args.predictor_extra_body else {}
if PRED_EXTRA and not (isinstance(PRED_EXTRA, dict) and POLICY):
    sys.exit("--predictor-extra-body needs a JSON object and a pol* arm; nothing was run")
HELDOUT = args.split == "test_challenge"
MEM_ARM = args.arm in run_hooks.MEM_ARMS
if MEM_ARM != bool(args.mem_file) or (MEM_ARM and HELDOUT):
    sys.exit("--mem-file goes with the pol_m* arms, and only on train or dev tasks; nothing was run")
MEM = json.load(open(args.mem_file)) if MEM_ARM else {}
CHECK = args.arm in run_hooks.CHECK_ARMS      # the check step: wasted batches are named to the model, an early search after a memory hit asks the predictor
CHECK_P = {"recheck_until": 5, **(json.loads(args.check_params) if args.check_params else {})}
if args.check_params and not CHECK:
    sys.exit("--check-params goes with the arms that have the check step; nothing was run")
if args.global_cap > 150.0:
    sys.exit("the global cap may not exceed 150 reference units (AUTH-044; the ScaDS ledger is in reference units, not money; the pilot's AUTH-042 allowed 40); nothing was run")
if not (args.init_ledger or args.credit or args.funds) and not (args.tag and args.arm and args.model):
    sys.exit("--tag, --arm and --model are required; nothing was run")
if args.surface_note and args.arm != "a1":
    sys.exit("--surface-note applies to a1 only; nothing was run")
if args.arm == "ks" and args.size < 20:
    sys.exit("--size (at least 20) is required for ks; nothing was run")
if args.arm == "a1sp" and not args.pad_file:
    sys.exit("--pad-file is required for a1sp; nothing was run")
if args.arm == "a1m" and not args.memory_file:
    sys.exit("--memory-file is required for a1m; nothing was run")
if args.mock_phase and not args.mock:
    sys.exit("--mock-phase needs --mock; nothing was run")
if (args.allow_stub or args.force_stub) and not (args.mock or args.check_only or args.dry_run):
    sys.exit("policy stubs are for offline runs only (--mock, --check-only or --dry-run); nothing was run")
if (args.allow_stub or args.force_stub or args.history_file or args.loo_history or args.config_override) and not POLICY:
    sys.exit("the policy flags apply to the pol arms only; nothing was run")
if HELDOUT and (args.mock or args.dry_run):
    sys.exit("held-out mode (test_challenge) refuses --mock and --dry-run: they would open held-out task content; nothing was run")
if HELDOUT and args.arm in run_split.HELDOUT_REFUSED_ARMS:
    sys.exit(f"arm {args.arm} reads ground truth or a memory file and cannot run on held-out tasks; nothing was run")
SPLIT_INFO = None
if not (args.init_ledger or args.credit or args.funds):
    try:
        SPLIT_INFO = run_split.resolve_split(args.split, args.task_file, args.task_file_sha256 or None, ids=args.ids, limit=args.limit, aw_root=args.aw_root, test_root=args.test_root)
    except run_split.SplitError as e:
        sys.exit(f"REFUSED by the split check: {e}; nothing was run")
RUNS_ROOT = pathlib.Path(args.runs_root) if args.runs_root else PILOT / {"dev": RUNS_DIR, "train": "local/runs-rq-train", "test_challenge": "local/runs-rq-heldout"}[args.split]
PHASE = False
PHASE_CFG = {}
PHASE_STOP = None
if live or (args.mock and args.mock_phase) or (args.check_only and args.phase_auth):      # Stage C and RQ live runs: the human's phase authorisation file; --mock-phase / --check-only exercise the same gate offline
    if not args.phase_auth:
        sys.exit("a live run of the policy harness needs --phase-auth (or E_PHASE_AUTH_FILE): the human's phase authorisation file; nothing was run")
    try:
        PHASE_CFG = json.load(open(args.phase_auth))
    except Exception as e:
        sys.exit(f"the phase authorisation file cannot be read ({type(e).__name__}); nothing was run")
    _c = PHASE_CFG
    _bad = []
    if _c.get("phase") is not True: _bad.append("phase")
    if _c.get("stage") == "C":         # the Stage C gate, unchanged; it never admits a policy arm, a train split or held-out tasks
        if _c.get("auth") != "AUTH-076": _bad.append("auth")
        if args.split != "dev" or POLICY: _bad.append("stage C files admit dev tasks and the Stage C arms only")
    elif _c.get("stage") == "RQ":     # RQ programme: any AUTH-nnn written by the human; the file names the split it authorises; held-out also pins the frozen task file
        if not re.fullmatch(r"AUTH-\d{3}", str(_c.get("auth", ""))): _bad.append("auth")
        if _c.get("split") != args.split: _bad.append("split")
        if HELDOUT and str(_c.get("task_file_sha256", "")).lower() != SPLIT_INFO["task_file_sha256"]: _bad.append("task_file_sha256")
        if _c.get("data_root") and str(pathlib.Path(_c["data_root"]).resolve()) != str(pathlib.Path(SPLIT_INFO["data_dir"]).parent.resolve()): _bad.append("data_root")
    else:
        _bad.append("stage")
    if _c.get("model") != args.model: _bad.append("model")
    if not args.base or _c.get("base_url", "").rstrip("/") != args.base.rstrip("/"): _bad.append("base_url")
    if args.arm not in (_c.get("arms") or []): _bad.append("arm")
    if not isinstance(_c.get("request_ceiling"), int) or _c["request_ceiling"] < 1: _bad.append("request_ceiling")
    if args.min_interval < float(_c.get("min_interval_floor_s", 1e9)): _bad.append("min_interval below the floor")
    if str(_c.get("expires", "")) < datetime.date.today().isoformat(): _bad.append("expired")
    if not _c.get("phase_dir"): _bad.append("phase_dir")
    for _k in ("max_requests_per_min", "max_parallel", "out_tokens_per_min", "aggregate_min_interval_s"):
        if not isinstance(_c.get(_k), (int, float)) or _c[_k] <= 0: _bad.append(_k)
    if args.max_calls > 800 or args.max_tokens > 16384: _bad.append("max_calls/max_tokens")
    if _bad:
        sys.exit("REFUSED by the phase gate: " + ", ".join(_bad) + "; nothing was run")
    PHASE = True
    _pd = pathlib.Path(_c["phase_dir"])
    _pd = _pd if _pd.is_absolute() else WS / _pd
    if not args.check_only:
        _pd.mkdir(parents=True, exist_ok=True)
        args.ledger = str(_pd / f"ledger-{args.tag}.jsonl")
    PHASE_STOP = _pd / ("STOP-" + re.sub(r"[^A-Za-z0-9]+", "-", args.model))      # a 429 on this model writes this flag; every process of the model refuses to send while it exists

# ---- the policy modules (arm pol*): contract v1.1; the real modules, or the stubs only with an explicit offline flag
POLICY_MODS, POLICY_SRC, RUNCFG, COMP, ROUTE, HISTORY, HISTORY_SHA = None, None, None, None, None, {}, None
if POLICY:
    try:
        POLICY_MODS, POLICY_SRC = run_hooks.load_policy(allow_stub=args.allow_stub, force_stub=args.force_stub)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"REFUSED: the policy modules cannot be loaded ({type(e).__name__}: {e}); nothing was run")
    if live and any(v["kind"] == "stub" for v in POLICY_SRC.values()):
        sys.exit("a live run never uses policy stubs; nothing was run")
    _pr = [float(x) for x in args.price.split(",")] if args.price else [0.0, 0.0, 0.0]
    ROUTE = run_hooks.route_from_args(_pr, args.route_r, args.route_write_premium, args.route_output_weight, args.route_cache_warm)
    try:
        _raw = POLICY_MODS["config"].deployment_config(dict(ROUTE), args.model, mode=args.policy_mode)
        if args.config_override:
            if live:
                sys.exit("--config-override is for offline runs only; nothing was run")
            _raw = {**_raw, **json.load(open(args.config_override))}
        RUNCFG = run_hooks.check_config(_raw)
    except Exception as e:  # noqa: BLE001
        sys.exit(f"REFUSED: deployment_config failed ({type(e).__name__}: {e}); nothing was run")
    COMP = run_hooks.effective_components(args.arm, RUNCFG)
    if args.history_file:
        try:
            _hb = open(args.history_file, "rb").read()
            HISTORY = json.loads(_hb)
            HISTORY_SHA = hashlib.sha256(_hb).hexdigest()
        except Exception as e:  # noqa: BLE001
            sys.exit(f"the history file cannot be read ({type(e).__name__}); nothing was run")
        if isinstance(HISTORY, dict) and HISTORY.get("source_split") not in (None, "train"):
            sys.exit(f"the history file says source_split {HISTORY.get('source_split')!r}; history may be built from the train split only; nothing was run")
    if args.split == "train" and COMP["exposure"] and not args.loo_history:
        sys.exit("train-task runs with exposure on need --loo-history (the task's own scenario must be left out of the train history); nothing was run")
if args.check_only:
    print(json.dumps({"check": "ok", "split": SPLIT_INFO["split"], "data_dir": SPLIT_INFO["data_dir"], "tasks": len(SPLIT_INFO["ids"]), "task_file_sha256": SPLIT_INFO["task_file_sha256"], "heldout": SPLIT_INFO["heldout"],
                      "arm": args.arm, "gate": "accepted" if PHASE else "not checked (no --phase-auth)", "policy_sources": POLICY_SRC, "config": RUNCFG, "components_on": COMP, "runs_root": str(RUNS_ROOT)}))
    sys.exit(0)
if (args.mock or args.dry_run) and not PHASE:
    args.ledger = str(RUNS_ROOT / "_ledger-mock.jsonl")
LEDGER = pathlib.Path(args.ledger)
LEDGER.parent.mkdir(parents=True, exist_ok=True)
if PHASE and not LEDGER.exists():
    LEDGER.write_text(json.dumps({"kind": "init", "note": "policy-harness phase ledger"}) + "\n")
if (args.mock or args.dry_run) and not LEDGER.exists():
    LEDGER.write_text(json.dumps({"kind": "init", "note": "mock ledger (offline runs only)"}) + "\n")


_START_WALL = datetime.datetime.now(datetime.timezone.utc)
_START_EL = os.times().elapsed


def now():
    return os.times().elapsed  # AppWorld freezes the clock inside a task


def utc():
    return (_START_WALL + datetime.timedelta(seconds=now() - _START_EL)).strftime("%Y-%m-%dT%H:%M:%SZ")


class Stop(BaseException):
    """Ends the whole run."""


class TaskCap(BaseException):
    """Ends the current task only (the per-task safety stop); the task counts as failed with its spend so far."""


class PolicyStop(BaseException):
    """RQ programme: the controller's "stop" ends the current task only; AppWorld scores whatever state exists. Recorded as terminated=policy_stop (never an exception of the run)."""


class TaskRefused(BaseException):
    """A0 amendment of 2026-12-06 (AUTH-072): ends the current task only when the route refuses a request with HTTP 400 after the task's own prompt had grown to at least 100,000 tokens
    (a runaway generation loop); the task counts as failed with its spend so far and is labelled `refused_400`. Any other HTTP 400, or a second refused task in a row, still stops the run."""


key = os.environ.get(args.key_env, "")
if (live or args.init_ledger or args.credit) and not key:
    sys.exit(f"{args.key_env} is not set; nothing was run")
os.environ.pop(args.key_env, None)
_KEY = key or "no-key-offline"
del key
PRICE = [float(x) / 1e6 for x in args.price.split(",")] if args.price else [0.0, 0.0, 0.0]


def credit():
    """ScaDS has no key-usage endpoint (the key-info route returns 404): nothing to compare with the ledger."""
    return {"usage": 0.0, "limit": None, "limit_remaining": None}


if args.init_ledger:
    if DEFAULT_LEDGER.exists() or BASELINE.exists():
        sys.exit("the ledger or the baseline already exists; nothing was changed")
    c = credit()
    DEFAULT_LEDGER.write_text(json.dumps({"kind": "init", "ts": utc(), "note": "live pilot ledger (AUTH-038)"}) + "\n")
    BASELINE.write_text(json.dumps({"ts": utc(), **c}, indent=1))
    print(f"ledger and baseline created; provider-side usage at start ${c['usage']:.4f}, limit {c['limit']}, remaining {c['limit_remaining']}")
    sys.exit(0)

if args.funds:
    import urllib.request
    def _get(path):
        req = urllib.request.Request(args.base.rstrip("/") + path, headers={"Authorization": "Bearer " + _KEY})
        with urllib.request.urlopen(req, timeout=30) as r:
            return json.load(r)["data"]
    try:
        cr, ky = _get("/credits"), _get("/key")
        lim = ky.get("limit_remaining")
        print(f"balance {cr['total_credits'] - cr['total_usage']:.4f} headroom {lim if lim is not None else 999999:.4f}")
    except Exception as e:  # noqa: BLE001
        print(f"balance unknown headroom unknown ({type(e).__name__})")
    sys.exit(0)

if args.credit:
    c = credit()
    base = json.load(open(BASELINE))["usage"]
    tot = 0.0
    for l in open(DEFAULT_LEDGER):
        r = json.loads(l)
        tot += r.get("spend", 0.0) if r["kind"] == "done" else 0.0
    pend_est, done_ids = {}, set()
    for l in open(DEFAULT_LEDGER):                     # one linear pass (the earlier nested scan was quadratic in the ledger length)
        r = json.loads(l)
        if r["kind"] == "pending":
            pend_est[r["id"]] = r.get("est", 0)
        elif r["kind"] == "done":
            done_ids.add(r.get("id"))
    pend = sum(v for k, v in pend_est.items() if k not in done_ids)
    print(f"ledger (done lines) ${tot:.4f}; unmatched pending estimates ${pend:.4f}; provider-side usage since the pilot began "
          f"${c['usage'] - base:.4f}; key limit {c['limit']}, remaining {c['limit_remaining']}")
    sys.exit(0)
RUN = RUNS_ROOT / args.tag
if RUN.exists():
    sys.exit(f"{RUN} already exists: every run needs a new tag; nothing was run")
DATA = pathlib.Path(SPLIT_INFO["data_dir"])
allowed = SPLIT_INFO["allowed"]
ids = SPLIT_INFO["ids"]
(RUN / "trace").mkdir(parents=True)
os.symlink(DATA, RUN / "data")     # the install named by the split: train/dev root, or the held-out root only for test_challenge (never opened in mock or dry-run)
os.environ.update({"APPWORLD_ROOT": str(RUN), "PYTHON_DOTENV_DISABLED": "1", "OPENAI_BASE_URL": args.base, "MODEL_SERVER_URL": args.base,
                   "OPENAI_API_BASE": args.base, "APPWORLD_EXPERIMENT_PROMPTS_PATH": str(AW / "appworld-src/experiments/prompts"),
                   "OPENAI_API_KEY": _KEY})


def log(msg):
    with open(RUN / "progress.log", "a") as f:
        f.write(f"{utc()} {msg}\n")
    print(f"{utc()} {msg}", file=sys.__stderr__, flush=True)


def is_core(api):
    app, name = re.split(r"\.|__", api, maxsplit=1)
    return app == "supervisor" or name == "login"


NEED_OK = not HELDOUT      # held-out mode never opens a task's ground truth: needed-tool fields are null there
NEED = {t: ({a.replace(".", "__") for a in json.load(open(DATA / "tasks" / t / "ground_truth" / "required_apis.json")) if not is_core(a)} if NEED_OK else set()) for t in ids}
sys.stdout = open(RUN / "console.log", "a", buffering=1)  # agent output holds task text: local file only

# ---- the ledger: pending estimate before a request, done line after; strict parsing; cross-checked against the run traces
_SEQ = [0]


def _append(rec):
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")
        f.flush()
        os.fsync(f.fileno())


import fcntl


class PhaseLimiter:
    """Aggregate limiter shared by every process of one model (Stage C, AUTH-076): ceiling reservation, requests per minute, output tokens per minute, requests in flight and the minimum gap between any two sends, all under one file lock in the phase directory. Every attempt that reaches the wrapper (including AppWorld's own retries of a failed call) acquires first. Times are the harness clock now() (os.times based; shared by all processes of the machine; AppWorld freezes the wall clock inside a task)."""

    def __init__(self, d, cfg):
        self.lockp, self.statep, self.cfg = d / "limiter.lock", d / "limiter-state.json", cfg
        self.held = None

    def _locked(self):
        f = open(self.lockp, "a+")
        fcntl.flock(f, fcntl.LOCK_EX)
        return f

    def _load(self):
        try:
            return json.load(open(self.statep))
        except Exception:
            return {"issued": 0, "sends": [], "outs": [], "inflight": {}, "mean_out": 600.0}

    def _save(self, st):
        tmp = self.statep.with_suffix(".tmp")
        tmp.write_text(json.dumps(st))
        os.replace(tmp, self.statep)

    def acquire(self, rid):
        t_start = now()
        while True:
            f = self._locked()
            try:
                st = self._load()
                t = now()
                st["issued"] = max(st["issued"], ledger_requests())            # never trust a smaller counter than the ledgers
                st["sends"] = [x for x in st["sends"] if t - x[0] < 60]
                st["outs"] = [x for x in st.get("outs", []) if t - x[0] < 60]      # output tokens by COMPLETION time: the route counts a response when it arrives (2026-12-07: one 5,000-token reply exhausted a 4,000-token minute)
                st["inflight"] = {k: v for k, v in st["inflight"].items() if t - v < args.timeout + 30}     # a crashed process frees its slot after the timeout
                ceil = self.cfg["request_ceiling"]
                if any(PHASE_STOP.parent.glob("STOP-*")):
                    raise Stop(f"stop flag {PHASE_STOP.name} exists (a 429 on this model)")
                if st["issued"] >= ceil:
                    raise Stop(f"the shared counter holds {st['issued']} attempts; the human's ceiling is {ceil}")
                mult = float(st.get("spacing_mult", 1.0))
                rpm, par, tok = float(self.cfg["max_requests_per_min"]), float(self.cfg["max_parallel"]), float(self.cfg["out_tokens_per_min"])
                try:      # the route's own latest limits (response headers) can only tighten the human's phase file
                    ob = json.load(open(self.statep.parent / "observed-limits.json")); rpm, par, tok = min(rpm, ob["limit_requests"]), min(par, ob["limit_parallel"]), min(tok, 0.9 * ob["limit_tokens"])
                    # 2026-12-08: a third 429 (retry-after 5 s, not 60 s) came at below the counted request limit with the shared key: keep headroom below the observed limits (tightening only)
                    if rpm >= 4: rpm = 0.7 * rpm
                    par = max(1.0, par - 1.0)
                except Exception:
                    pass
                est_out = min(st["mean_out"], tok / 2)
                wait = 0.0
                if len(st["sends"]) >= rpm:
                    wait = max(wait, 60 - (t - st["sends"][0][0]) + 0.5)
                if len(st["inflight"]) >= par:
                    wait = max(wait, 1.0)
                used = sum(x[1] for x in st["outs"]) + est_out * len(st["inflight"])
                if used + est_out > tok and (st["outs"] or st["inflight"]):
                    wait = max(wait, (60 - (t - st["outs"][0][0]) + 0.5) if st["outs"] else 2.0)
                if st["sends"]:      # gap: the configured spacing (times the resume multiplier) and 1.05 x 60/rpm, so that no sliding minute holds more than rpm sends
                    wait = max(wait, max(self.cfg["aggregate_min_interval_s"] * mult, 63.0 / rpm) - (t - max(x[0] for x in st["sends"])))
                if wait <= 0:
                    st["issued"] += 1
                    st["sends"].append([t, est_out, rid])
                    st["inflight"][rid] = t
                    self._save(st)
                    self.held = rid
                    return
                self._save(st)
            finally:
                f.close()
            if now() - t_start > 6 * 3600:      # 2026-12-09: with one request in flight (observed parallel limit 2, minus one) a waiting process can be passed over for 30+ minutes by the others; this is an operational wait, not a stop reason
                raise Stop("the limiter could not admit a request within 6 hours")
            time.sleep(min(max(wait, 0.2), 5.0))

    def release(self, rid, completion=None):
        f = self._locked()
        try:
            st = self._load()
            st["inflight"].pop(rid, None)
            if completion is not None:
                st.setdefault("outs", []).append([now(), completion])
                st["mean_out"] = 0.9 * st["mean_out"] + 0.1 * max(1, completion)
            self._save(st)
        finally:
            f.close()
            self.held = None


LIMITER = PhaseLimiter(PHASE_STOP.parent, PHASE_CFG) if PHASE else None


def ledger_total():
    if not LEDGER.exists():
        raise Stop("the ledger is missing")
    pend, done = {}, {}
    for n, l in enumerate(open(LEDGER), 1):
        try:
            r = json.loads(l)
            kind = r["kind"]
            if kind == "pending":
                pend[r["id"]] = float(r["est"])
            elif kind == "done":
                c = float(r["spend"])
                if not math.isfinite(c) or c < 0:
                    raise ValueError("bad spend")
                done[r["id"]] = c
            elif kind != "init":
                raise ValueError("unknown kind")
        except Exception:
            raise Stop(f"ledger line {n} is unreadable; stopping rather than guessing the spend") from None
    total = sum(done.values()) + sum(e for i, e in pend.items() if i not in done)
    if live and not PHASE:      # cross-check against the traces of live runs: never trust a smaller ledger
        tr = 0.0
        for p in (PILOT / RUNS_DIR).glob("*/trace/calls.jsonl"):
            meta = p.parent.parent / "run-meta.json"
            try:
                if json.load(open(meta)).get("mock"):
                    continue
            except Exception:
                continue
            for l in open(p):
                try:
                    r = json.loads(l)
                    tr += max(float(r.get("cost") or 0), float(r.get("computed_cost") or 0))
                except Exception:
                    pass
        total = max(total, tr)
    return total


def ledger_requests():
    """Number of requests recorded in the ScaDS ledger (done lines): the request cap of AUTH-042 counts them. In phase mode: every ledger in the phase directory (the human's ceiling counts all processes of the model)."""
    n = 0
    files = sorted(pathlib.Path(LEDGER).parent.glob("ledger-*.jsonl")) if PHASE else [LEDGER]
    for l in (l for f in files for l in open(f)):
        try:
            if json.loads(l).get("kind") == "done":
                n += 1
        except Exception:
            pass
    return n


_LAST_SENT = [0.0]
_OUT_WIN = []                                              # (time, completion tokens) of the last minute
CUR = {"task": None, "task_spend": 0.0, "run_spend": 0.0, "calls": 0, "fail_streak": 0, "surface": None, "called": [], "queries": [],
       "declared": None, "appended": [], "mock_step": 0, "last_prompt": 80000, "events": 0, "gaps": [],
       "ctl": None, "ctl_calls": [], "ctl_by_id": {}, "agent_reqs": 0, "t_prompt": 0, "t_cached": 0, "t_out": 0, "t_last_out": 0, "t0": 0.0, "ctl_n": {}, "policy_info": None, "guard": None, "rechecked": False}
BASE_USAGE = json.load(open(BASELINE))["usage"] if (live and not PHASE) else None


def provider_check(label):
    if PHASE:
        return None
    c = credit()
    spent = c["usage"] - BASE_USAGE
    if spent + args.reserve > args.global_cap:
        raise Stop(f"provider-side usage since the pilot began is ${spent:.4f}; with the reserve it would pass the cap ({label})")
    rem = c.get("limit_remaining")
    if isinstance(rem, (int, float)) and rem < args.key_headroom:      # the key's own limit (set outside this repository) would refuse the next task mid-way: stop cleanly instead
        raise Stop(f"key limit headroom ${rem:.2f} is below ${args.key_headroom:.2f} ({label}); the key limit is the human's to raise")
    return c, spent


import appworld_agents.code.simplified.language_model as lmm  # noqa: E402
from appworld import AppWorld  # noqa: E402
from appworld.evaluator import evaluate_tasks  # noqa: E402
from appworld_agents.code.simplified.agent import Agent, Status  # noqa: E402
from appworld_agents.code.common.usage_tracker import Usage  # noqa: E402
from appworld_agents.code.simplified.function_calling_agent import SimplifiedFunctionCallingAgent  # noqa: E402
from appworld_agents.code.simplified.react_code_agent import SimplifiedReActCodeAgent  # noqa: E402
import fixed_surface as FS  # noqa: E402
import policy_waste_guard as WASTE  # noqa: E402

NAME_OK = re.compile(r"^[a-z][a-z0-9_]*__[a-z][a-z0-9_]*$")
ARRAY = args.arm == "ta" or (POLICY and COMP["layout"] == "array")      # native append of discovered definitions to the tools array (TA); pol with layout "array" behaves like TA on top of its declared tools
POLICY_ERRORS = [0]
PLACE_ORDER = "amazon__place_order"      # the sqlmodel issue makes every amazon place_order fail: counted per task in every arm


def policy_event(rec):
    with open(RUN / "trace" / "policy.jsonl", "a") as f:
        f.write(json.dumps({"ts": utc(), "task": CUR["task"], **rec}, default=str) + "\n")


def policy_error(where, e):
    """Fail fast (--max-policy-errors, default 0): a policy-module exception stops the run so that nothing silently degrades to A1."""
    POLICY_ERRORS[0] += 1
    policy_event({"kind": "error", "where": where, "error": f"{type(e).__name__}: {e}"[:500], "n": POLICY_ERRORS[0]})
    if POLICY_ERRORS[0] > args.max_policy_errors:
        raise Stop(f"policy module error in {where} ({type(e).__name__}: {str(e)[:200]}); --max-policy-errors is {args.max_policy_errors}") from None


def ctl_add(ei, name, call_args, search=False):
    """The controller's view of a call (contract v1.1 `calls`): the tool really invoked (the inner name for tools__call), a hash of its arguments, error and output size once the result is back."""
    e = {"name": name, "args_sha": run_hooks.args_sha(call_args), "error": False, "output_chars": 0, "search": bool(search)}
    CUR["ctl_calls"].append(e)
    CUR["ctl_by_id"][ei.metadata.get("id")] = e


def is_needed(name, tid):
    return (name in NEED[tid]) if NEED_OK else None


def event(rec):
    with open(RUN / "events.jsonl", "a") as f:
        f.write(json.dumps({"task": CUR["task"], **rec}) + "\n")


MEMORY = json.load(open(args.memory_file)) if args.arm == "a1m" else {}
PAD = json.load(open(args.pad_file)) if args.arm == "a1sp" else {}


@Agent.register("v5_pilot_function_calling")
class PilotAgent(SimplifiedFunctionCallingAgent):  # type: ignore[misc]
    def _clean(self, d):
        d = json.loads(json.dumps(d))
        for _, info in d["function"].get("parameters", {}).get("properties", {}).items():
            for k in self.remove_function_property_keys:
                info.pop(k, None)
        return d

    def initialize(self, world):
        super().initialize(world)
        if args.arm == "a1" and args.surface_note:
            self.messages[0]["content"] = self.messages[0]["content"] + "\n\n" + SURFACE_NOTE
        if MEM_ARM:
            m_ = MEM.get(CUR["task"]) or {}
            if m_.get("system_text"):
                self.messages[0]["content"] = self.messages[0]["content"] + "\n\n" + m_["system_text"]
            if m_.get("user_text"):
                if self.messages[-1]["role"] != "user":
                    raise Stop("the last message before the first request is not the task message; the memory text has no place")
                self.messages[-1]["content"] = self.messages[-1]["content"] + "\n\n" + m_["user_text"]
            policy_event({"kind": "memory", "hit": bool(m_), "tools": m_.get("tools"), "user_chars": len(m_.get("user_text") or ""), "system_chars": len(m_.get("system_text") or ""), "source": m_.get("source")})
        CUR["prefix_sha"] = hashlib.sha256(json.dumps(self.messages[:1], sort_keys=True).encode()).hexdigest()[:16]
        if CHECK:
            self._install_check()
        if POLICY and COMP["control"]:
            try:
                CUR["ctl"] = POLICY_MODS["control"].Controller(copy.deepcopy(RUNCFG["control_params"]))
            except Exception as e:  # noqa: BLE001
                policy_error("controller_init", e)
            lm = self.language_model
            if not getattr(lm, "_v5_policy_hook", False):
                gen = lm.generate

                def generate(messages, tools=None, cache_control_at=None, **kw):
                    ctl = CUR.get("ctl")
                    if ctl is not None and CUR["declared"] is not None:
                        st = run_hooks.make_state(CUR["agent_reqs"], CUR["t_prompt"], CUR["t_cached"], CUR["t_out"], CUR["t_last_out"], CUR["ctl_calls"], CUR["declared"], now() - CUR["t0"])
                        try:
                            d = run_hooks.check_control(ctl.before_request(st))
                        except Stop:
                            raise
                        except Exception as e:  # noqa: BLE001
                            policy_error("controller", e)
                            d = {"action": "continue", "message": None, "max_tokens": None, "reason": "controller error tolerated"}
                        policy_event({"kind": "control", "step": st["step"], "action": d["action"], "message": d["message"], "max_tokens": d["max_tokens"], "reason": d["reason"],
                                      "state": {k: v for k, v in st.items() if k != "calls"} | {"n_calls": len(st["calls"])}})
                        CUR["ctl_n"][d["action"]] = CUR["ctl_n"].get(d["action"], 0) + 1
                        if d["action"] == "stop":
                            raise PolicyStop(d["reason"] or "controller stop")
                        if d["action"] == "inject":
                            messages.append({"role": "user", "content": d["message"]})      # persists in the agent's own message list, after the tool results
                        if d["max_tokens"] is not None:
                            kw["max_tokens"] = min(d["max_tokens"], args.max_tokens)        # the policy can only lower the cap
                            CUR["ctl_n"]["capped"] = CUR["ctl_n"].get("capped", 0) + 1
                    return gen(messages, tools=tools, cache_control_at=cache_control_at, **kw)
                lm.generate = generate
                lm._v5_policy_hook = True

    def _install_check(self):
        """Check step, alarm 1: before each agent request the guard sees the calls so far; on a wasted batch one message is appended and the output cap is lowered from then on."""
        CUR["guard"] = WASTE.WasteGuard({k: v for k, v in CHECK_P.items() if k != "recheck_until"})
        lm = self.language_model
        if getattr(lm, "_v5_check_hook", False):
            return
        gen = lm.generate

        def generate(messages, tools=None, cache_control_at=None, **kw):
            g = CUR.get("guard")
            if g is not None and CUR["declared"] is not None:
                d = g.before_request({"step": CUR["agent_reqs"], "calls": CUR["ctl_calls"]})
                if d["action"] == "inject":
                    messages.append({"role": "user", "content": d["message"]})
                    policy_event({"kind": "check", "alarm": "wasted", "step": CUR["agent_reqs"], "reason": d["reason"]})
                if d["max_tokens"] is not None:
                    kw["max_tokens"] = min(d["max_tokens"], args.max_tokens)
            return gen(messages, tools=tools, cache_control_at=cache_control_at, **kw)
        lm.generate = generate
        lm._v5_check_hook = True

    def _recheck(self):
        """Check step, alarm 2: the agent searches within its first requests although a memory gave it its tools. The predictor is asked now; what it adds is shown as text with the search result (tool list and cached prefix unchanged)."""
        if not CHECK or CUR.get("rechecked") or not (MEM.get(CUR["task"]) or {}).get("tools") or CUR["agent_reqs"] > CHECK_P["recheck_until"]:
            return ""
        CUR["rechecked"], held, info = True, CUR["declared"], CUR["policy_info"]
        CUR["declared"] = None      # the predictor request carries no tools and is not an agent request, as at task start
        try:
            cleaned = list(self._cleaned_by_name.values())
            pred = self._policy_exposure(cleaned, set(self._cleaned_by_name), set(self.surface.core), use_memory=False)
        finally:
            CUR["declared"] = held
        CUR["policy_info"] = {**(info or {}), "predictor_calls": 1, "rechecked": True}
        new = [n for n in pred if n not in self.surface.core and n not in self.surface.shown]
        self.surface.shown.update(new)
        policy_event({"kind": "check", "alarm": "early search", "step": CUR["agent_reqs"], "predicted": pred, "added": new})
        if not new:
            return ""
        return f"\n\nThe tools you started with may not fit this task. These were predicted for it; call them with {CALL}:\n" + json.dumps([self._cleaned_by_name[n] for n in new], sort_keys=True)

    def _policy_exposure(self, cleaned, names, core, use_memory=True):
        """Arm pol: initial_exposure once per task, before the first agent request. Returns the declared non-core tool names."""
        if not COMP["exposure"]:
            policy_event({"kind": "exposure", "exposure": "off", "variant": RUNCFG["exposure"], "ablated": args.arm == "pol_noexp", "declared": []})
            return []
        if use_memory and MEM_ARM and (MEM.get(CUR["task"]) or {}).get("tools") is not None:      # memory hit: the remembered list replaces the prediction, no predictor request
            declared = [n for n in dict.fromkeys(MEM[CUR["task"]]["tools"]) if n in names and n not in core][:args.max_declared]
            policy_event({"kind": "exposure", "declared": declared, "predictor_used": False, "why": "memory hit"})
            CUR["policy_info"] = {"exposure": "memory", "predictor_calls": 0, "declared_n": len(declared)}
            return declared
        cat = [{"name": d["function"]["name"], "app": d["function"]["name"].split("__")[0], "description": d["function"].get("description", ""),
                "parameters": json.loads(json.dumps(d["function"].get("parameters", {})))} for d in cleaned]
        calls = [0]

        def predictor(prompt):
            calls[0] += 1
            out = self.api_predictor.language_model.generate([{"role": "user", "content": str(prompt)}])      # one billed request through the same ledgered, limited wrapper (no tools)
            if out.get("error"):
                raise Stop("the exposure predictor call failed; a failed predictor must not count as a finished task (AU5)")
            return out.get("content") or ""
        params = copy.deepcopy(RUNCFG["exposure_params"])
        if args.loo_history:
            params["exclude_scenarios"] = [CUR["task"].rsplit("_", 1)[0]]
        try:
            out = POLICY_MODS["exposure"].initial_exposure(self.world.task.instruction, cat, copy.deepcopy(HISTORY), params, predictor)
            declared, info = run_hooks.check_exposure(out, set(names), set(core), args.max_declared)
        except Stop:
            raise
        except Exception as e:  # noqa: BLE001
            policy_error("exposure", e)
            declared, info = [], {"error": True}
        info.update(predictor_calls=calls[0], exposure=RUNCFG["exposure"], exclude_scenarios=params.get("exclude_scenarios"))
        policy_event({"kind": "exposure", "declared": declared, **info})
        CUR["policy_info"] = {"exposure": RUNCFG["exposure"], "predictor_calls": calls[0], "declared_n": len(declared)}
        return declared

    def first_execution_inputs_usage_and_status(self):
        docs = [d for d in self.world.task.api_docs.function_calling() if not d["function"]["name"].startswith("api_docs__")]
        cleaned = [self._clean(d) for d in docs]
        names = [d["function"]["name"] for d in cleaned]
        core = [n for n in names if is_core(n)]
        if args.arm == "k0":
            self.functions, self.surface = cleaned, None
        elif args.arm == "ks":
            need = sorted(n for n in NEED[CUR["task"]] if n in names)
            rest = sorted(n for n in names if n not in core and n not in need)
            random.Random(hashlib.sha256(f"{args.dist_seed}|{CUR['task']}".encode()).hexdigest()).shuffle(rest)
            keep = set(core) | set(need) | set(rest[:max(0, args.size - len(core) - len(need))])
            self.functions, self.surface = [d for d in cleaned if d["function"]["name"] in keep], None
            CUR["expected"] = max(args.size, len(core) + len(need))     # independent of the array: the wrapper checks every request against it
            if len(self.functions) != max(args.size, len(core) + len(need)):
                raise Stop(f"ks declared {len(self.functions)} tools, expected {max(args.size, len(core) + len(need))}")
        elif args.arm == "ps":
            _, usage, status = super().first_execution_inputs_usage_and_status()     # the benchmark's own predictor (one billed call), then its subset
            if status.failed:
                return [], usage, status
            self.functions = [d for d in self.functions if not d["function"]["name"].startswith("api_docs__")]
            self.surface = None
            if not 1 <= len(self.functions) <= 20:
                raise Stop(f"the predictor left {len(self.functions)} tools declared (expected 1 to 20)")
            CUR.update(declared=len(self.functions), declared_names=[d["function"]["name"] for d in self.functions])
            return [], usage, status
        elif args.arm == "h":
            _, usage, status = super().first_execution_inputs_usage_and_status()     # stage 1: the benchmark's own predictor (one billed call), as in ps
            if status.failed:        # AU5: a failed stage 1 must not end the task quietly (it would count as finished at a low cost): stop the run so that the lead classifies it
                raise Stop("the predictor call failed (stage 1 of h); a failed stage 1 must not count as a finished task")
            predicted = [d["function"]["name"] for d in self.functions if not d["function"]["name"].startswith("api_docs__")]
            if not 1 <= len(predicted) <= 20:
                raise Stop(f"the predictor left {len(predicted)} tools (expected 1 to 20)")
            extra = [n for n in predicted if n in names and n not in core][:20]       # stage 2: A1's fixed surface plus the predicted non-core tools, constant for the task
            self.surface = FS.FixedSurface(cleaned, core + extra, None, k=args.k, search_name=SEARCH, call_name=CALL)
            self.functions = self.surface.tools()
            self.surface.assert_request_tools(self.functions)
            CUR.update(seeds=extra, surface=self.surface, declared=len(self.functions), declared_names=[d["function"]["name"] for d in self.functions], predicted_n=len(predicted))
            return [], usage, status
        else:
            self._cleaned_by_name = {d["function"]["name"]: d for d in cleaned}
            if args.arm in ("a1s", "a1sp"):      # Stage C factorial: A1's surface plus the task's NEEDED non-core tools declared up front (a1s); a1sp pads them with distractors (per-task permutation as in ks) to the padded size
                need = sorted(n for n in NEED[CUR["task"]] if n in names and n not in core)
                total = max(len(need), min(12, int(PAD[CUR["task"]]))) if args.arm == "a1sp" else len(need)
                rest = sorted(n for n in names if n not in core and n not in need)
                random.Random(hashlib.sha256(f"{args.dist_seed}|{CUR['task']}".encode()).hexdigest()).shuffle(rest)
                seeds = (need + rest)[:min(12, total)] if args.arm == "a1sp" else need[:12]
            elif POLICY:
                seeds = self._policy_exposure(cleaned, set(names), set(core))
            else:
                seeds = [n for n in (MEMORY.get(CUR["task"], []) if args.arm == "a1m" else []) if n in names and n not in core][:12]
            self.surface = FS.FixedSurface(cleaned, core + seeds, None, k=args.k, search_name=SEARCH, call_name=CALL)
            self.functions = self.surface.tools()
            self.surface.assert_request_tools(self.functions)
            CUR.update(seeds=seeds)
        CUR.update(surface=self.surface, declared=len(self.functions), declared_names=[d["function"]["name"] for d in self.functions])
        return [], Usage(), Status(failed=False)

    def second_onwards_execution_inputs_usage_and_status(self, last_execution_outputs):
        step = self.step_number
        for o in last_execution_outputs or []:
            c = getattr(o, "content", "") or ""
            err_ = ("Traceback" in c) or c.startswith("Execution failed") or c.startswith("error:")
            event({"type": "result", "step": step - 1, "name": o.metadata.get("function_name"), "chars": len(c), "error": err_})
            e_ = CUR["ctl_by_id"].get(o.metadata.get("id"))
            if e_ is not None:
                e_["output_chars"], e_["error"] = len(c), bool(err_)
        inputs, usage, status = super().second_onwards_execution_inputs_usage_and_status(last_execution_outputs)
        calls = {tc.get("call_id", tc.get("id")): tc for tc in (self.messages[-1].get("tool_calls") or [])} if self.messages else {}
        for ei in inputs:
            name = ei.metadata["function_name"]
            CUR["called"].append(name)
            ev = {"type": "call", "step": step, "name": name}
            if not NAME_OK.match(name):      # never splice an odd model-written name into code (either arm)
                ei.content = "print('error: invalid tool name')"
                ev["route"] = "invalid_name"
                ctl_add(ei, name, None)
                event(ev)
                continue
            if self.surface is None:
                ev["route"] = "declared"
                try:
                    ctl_add(ei, name, json.loads(calls[ei.metadata["id"]]["function"]["arguments"]))
                except Exception:
                    ctl_add(ei, name, None)
                event(ev)
                continue
            self.surface.assert_request_tools(self.functions[:len(self.functions) - len(CUR["appended"])] if ARRAY else self.functions)   # a1: the array actually sent is the constant surface (V5-R12); ta: its prefix is the constant surface and only appended definitions follow
            try:
                parsed = json.loads(calls[ei.metadata["id"]]["function"]["arguments"])
            except Exception:
                parsed = None
            if ARRAY and name in CUR["appended"]:      # a native call of an appended definition: the base class has already built print(name(**arguments))
                ev["route"] = "native_appended"
                ev.update(shown_before=True, needed=is_needed(name, CUR["task"]))
                CUR["native_calls"] = CUR.get("native_calls", 0) + 1
                ctl_add(ei, name, parsed)
                event(ev)
                continue
            p = self.surface.plan(name, parsed)
            ev["route"] = p["kind"]
            if ARRAY and p["kind"] == "search":
                got = list(self.surface.searches[-1][1]) if self.surface.searches else []
                new = [n for n in got if n not in CUR["appended"] and n in self._cleaned_by_name]
                for n in new:
                    self.functions.append(json.loads(json.dumps(self._cleaned_by_name[n])))     # the definition goes into the tools array, at the end
                    CUR["appended"].append(n)
                p["text"] = ("Added to your tool list (call them directly by their own names): " + ", ".join(got)) if got else p["text"]
            if p["kind"] == "search":
                ctl_add(ei, SEARCH, parsed, True)
                q = str((parsed or {}).get("query", ""))[:300]
                names = list(self.surface.searches[-1][1]) if self.surface.searches else []
                CUR["queries"].append({"query": q, "returned": names})
                ev["returned"] = len(names)
                p["text"] = str(p["text"]) + self._recheck()
            if p["kind"] == "run":
                inner = p["inner"]
                ev.update(inner=inner, shown_before=inner in self.surface.shown or inner in self.surface.core, needed=is_needed(inner, CUR["task"]))
                ctl_add(ei, inner, p["args"])
                if not NAME_OK.match(inner) or not isinstance(p["args"], dict):
                    ei.content = "print('error: invalid tool call')"
                else:
                    ei.content = f"print({inner}(**{p['args']!r}))"
            else:
                ei.content = f"print({p['text']!r})"
                ev["error_text"] = p["kind"] == "text"
                if p["kind"] != "search":
                    ctl_add(ei, name, parsed)
            event(ev)
        return inputs, usage, status


@Agent.register("v5_pilot_react_code")
class PilotReactAgent(SimplifiedReActCodeAgent):  # type: ignore[misc]
    """The benchmark's ReAct code agent, unchanged except for the event log (code steps and the APIs named in the code) and the prefix hash."""

    def initialize(self, world):
        super().initialize(world)
        CUR["prefix_sha"] = hashlib.sha256(json.dumps(self.messages[:1], sort_keys=True).encode()).hexdigest()[:16]
        CUR.update(declared=0)
        lm = self.language_model
        if not getattr(lm, "_v5_none_reasoning_fix", False):      # compatibility fix, see EXTENSION-PROTOCOL.md "CA amendment": the shipped agent calls
            gen = lm.generate                                       # output.get("reasoning_content", "").strip(), which crashes when the provider sends None
            def generate(*a, **k):
                out = gen(*a, **k)
                if isinstance(out, dict) and "reasoning_content" in out and out["reasoning_content"] is None:
                    out.pop("reasoning_content")                    # None means absent; nothing the model sees changes
                return out
            lm.generate = generate
            lm._v5_none_reasoning_fix = True

    def next_execution_inputs_usage_and_status(self, last_execution_outputs):
        step = self.step_number
        for o in last_execution_outputs or []:
            c = getattr(o, "content", "") or ""
            event({"type": "result", "step": step - 1, "chars": len(c), "error": ("Traceback" in c) or c.startswith("Execution failed")})
        inputs, usage, status = super().next_execution_inputs_usage_and_status(last_execution_outputs)
        for ei in inputs:
            code = ei.content or ""
            names = [f"{a}__{b}" for a, b in re.findall(r"apis\.([a-z][a-z0-9_]*)\.([a-z][a-z0-9_]*)\s*\(", code)]
            CUR["called"].extend(names)
            event({"type": "code", "step": step, "names": names, "chars": len(code)})
        return inputs, usage, status


_OpenAI = lmm.OpenAI
if PHASE:      # record the rate-limit headers of the first responses (no extra request): C0's quota check
    import httpx
    _HDR = {"n": 0}

    def _hook(resp):
        if _HDR["n"] < 3:
            _HDR["n"] += 1
            h = {k: v for k, v in resp.headers.items() if k.lower().startswith(("x-ratelimit", "retry-after", "x-litellm", "ratelimit"))}
            with open(PHASE_STOP.parent / f"headers-{args.tag}.jsonl", "a") as f:
                f.write(json.dumps({"ts": utc(), "status": resp.status_code, "headers": h}) + "\n")
        try:      # one compact line per response (2026-12-09): is the limit lower in working hours? limits and remaining counters with the time, every response, 429s included
            hh = resp.headers; pre = "x-ratelimit-model_per_key-"
            with open(PHASE_STOP.parent / "limits-series.jsonl", "a") as f:
                f.write(json.dumps({"ts": utc(), "st": resp.status_code, "lim": [hh.get(pre + "limit-requests"), hh.get(pre + "limit-max_parallel_requests"), hh.get(pre + "limit-tokens")], "rem": [hh.get(pre + "remaining-requests"), hh.get(pre + "remaining-max_parallel_requests"), hh.get(pre + "remaining-tokens")], "ra": hh.get("retry-after")}) + "\n")
        except Exception:
            pass
        try:      # the route's own limits are dynamic (2026-12-07: 2 requests/min and 1 parallel for DeepSeek, 10 and 2 for gpt-oss, against 60 and 6, 20 and 4 on 2026-11-16): the limiter follows the latest observed values, never above the phase file
            g = lambda k: float(resp.headers.get("x-ratelimit-model_per_key-" + k, "nan"))
            o = {"limit_requests": g("limit-requests"), "limit_tokens": g("limit-tokens"), "limit_parallel": g("limit-max_parallel_requests"), "ts": utc()}
            if all(v == v for k, v in o.items() if k != "ts"):
                tmp = PHASE_STOP.parent / f"observed-limits.{os.getpid()}.tmp"
                tmp.write_text(json.dumps(o)); os.replace(tmp, PHASE_STOP.parent / "observed-limits.json")
        except Exception:
            pass
    lmm.OpenAI = lambda **kw: _OpenAI(timeout=args.timeout, max_retries=0, http_client=httpx.Client(timeout=args.timeout, event_hooks={"response": [_hook]}), **kw)
else:
    lmm.OpenAI = lambda **kw: _OpenAI(timeout=args.timeout, max_retries=0, **kw)     # no hidden SDK retries
_orig_get = lmm.get_raw_lm_caller


def _mock_response(ckw):
    """A scripted model for --mock: exercises the real environment, wrapper and logging without any request."""
    from openai.types.chat import ChatCompletion
    if (args.arm in ("ps", "h") or POLICY) and not ckw.get("tools") and CUR["declared"] is None:       # the predictor call: a text answer, not a tool call
        content = "supervisor.show_profile\nsupervisor.complete_task\nspotify.login" + ("\nspotify.show_playlist_library" if args.arm == "h" else "")     # h: one predicted non-core tool
        u = {"prompt_tokens": 24000, "completion_tokens": 30, "total_tokens": 24030, "prompt_tokens_details": {"cached_tokens": 0},
             "completion_tokens_details": {"reasoning_tokens": 5}, "cost": round((24000 * 0.70 + 30 * 2.2) / 1e6, 8)}
        return ChatCompletion.model_validate({"id": "mock-pred", "object": "chat.completion", "created": 0, "model": args.model, "provider": args.provider,
                                              "choices": [{"index": 0, "finish_reason": "stop", "message": {"role": "assistant", "content": content}}], "usage": u})
    CUR["mock_step"] += 1
    st, surf = CUR["mock_step"], CUR["surface"]
    f = args.mock_fault
    if f == "http_400":
        e = RuntimeError("bad request")
        e.status_code = 400
        raise e
    if f == "http_400_ctx":                      # Stage C: a context-length refusal at the first request of every task (expected for K0 on gpt-oss)
        e = RuntimeError("Error code: 400 - This model's maximum context length is 131072 tokens. However, your request has 140000 input tokens. Please reduce the length of the input")
        e.status_code = 400
        raise e
    if f == "http_400_big" and st >= 3:           # A0 amendment test: the route refuses after the task's prompt grew to 150,000 tokens
        e = RuntimeError("bad request (simulated context refusal)")
        e.status_code = 400
        raise e
    if f == "http_402" and CUR["calls"] >= 1:
        e = RuntimeError("payment required")
        e.status_code = 402
        raise e
    if f == "timeout_always":
        raise TimeoutError("simulated timeout")
    some_noncore = next((n for n in sorted(surf.names) if n not in surf.core), "spotify__show_playlist_library") if surf else None
    if args.arm in ("k0", "ks", "ps"):
        script = [("supervisor__show_profile", {}), ("supervisor__complete_task", {"status": "fail"})]
    elif ARRAY:
        script = [(SEARCH, {"query": some_noncore.replace("__", " ").replace("_", " ")}), (some_noncore, {}), (CALL, {"name": "no_such__tool", "arguments": {}}), ("supervisor__complete_task", {"status": "fail"})]
    else:
        script = [(SEARCH, {"query": "show profile of the user"}), (CALL, {"name": "supervisor__show_profile", "arguments": {}}),
                  (some_noncore, {}), (CALL, {"name": "no_such__tool", "arguments": {}}), (CALL, {"name": some_noncore, "arguments": "not json"}),
                  ("supervisor__complete_task", {"status": "fail"})]
    name, a = script[min(st, len(script)) - 1]
    prompt = (76000 if args.arm == "k0" else 150000 if f == "http_400_big" else 5200) + 300 * st
    cached = 0 if st == 1 else prompt - 200
    cost = round(((prompt - cached) * 0.70 + cached * 0.13 + 60 * 2.2) / 1e6, 8)
    usage = {"prompt_tokens": prompt, "completion_tokens": 60, "total_tokens": prompt + 60,
             "prompt_tokens_details": {"cached_tokens": cached}, "completion_tokens_details": {"reasoning_tokens": 20}, "cost": cost}
    if f == "cost_missing":
        usage.pop("cost")
    elif f == "cost_zero":
        usage["cost"] = 0
    elif f == "cost_negative":
        usage["cost"] = -5.0
    elif f == "cost_string":
        usage["cost"] = "0.05"
    d = {"id": f"mock-{st}", "object": "chat.completion", "created": 0, "model": args.model,
         "provider": {"other_provider": "SomeoneElse", "no_provider": None}.get(f, args.provider),
         "choices": [{"index": 0, "finish_reason": "tool_calls", "message": {"role": "assistant", "content": "", "reasoning": "x" * 40,
                      "tool_calls": [{"id": f"call_{st}", "type": "function", "function": {"name": name, "arguments": json.dumps(a)}}]}}]}
    if args.arm == "ca":
        code = ["print(apis.supervisor.show_profile())", "apis.supervisor.complete_task(status='fail')"][min(st, 2) - 1]
        d["choices"][0]["message"] = {"role": "assistant", "content": f"```python\n{code}\n```\n"}
        d["choices"][0]["finish_reason"] = "stop"
    if f != "usage_missing":
        d["usage"] = usage
    return ChatCompletion.model_validate(d)


def _get(*a, **kw):
    caller = _orig_get(*a, **kw)

    def wrapped(**ckw):
        if PHASE:
            if any(PHASE_STOP.parent.glob("STOP-*")):
                raise Stop(f"stop flag {PHASE_STOP.name} exists (a 429 on this model): wait, then the lead removes the flag and resumes with doubled spacing")
            if ledger_requests() >= PHASE_CFG["request_ceiling"]:
                raise Stop(f"the phase ledgers hold {ledger_requests()} requests; the human's ceiling is {PHASE_CFG['request_ceiling']}")
        else:
            total = ledger_total()
            if total + args.reserve > args.global_cap:
                raise Stop(f"ledger ${total:.4f} plus reserve ${args.reserve} would pass the global cap ${args.global_cap}")
            if ledger_requests() >= args.max_requests_total:
                raise Stop(f"the ScaDS ledger holds {ledger_requests()} requests; the cap is {args.max_requests_total} (AUTH-042)")
        if not args.mock and not PHASE:                     # pacing: at most one request every --min-interval seconds
            # AppWorld freezes the wall clock inside a task, so all pacing uses the harness clock now() (os.times based, not frozen); a frozen clock stalled the first attempt
            wait = args.min_interval - (now() - _LAST_SENT[0])
            if wait > 0 and _LAST_SENT[0] > 0:
                time.sleep(min(wait, args.min_interval))
            for _ in range(3):                              # sliding window on output tokens; at most 3 waits of about a minute, never an unbounded loop
                _OUT_WIN[:] = [(t_, c_) for t_, c_ in _OUT_WIN if now() - t_ < 60]
                if sum(c_ for _, c_ in _OUT_WIN) < args.out_tokens_per_min or not _OUT_WIN:
                    break
                time.sleep(min(65.0, max(1.0, 61 - (now() - _OUT_WIN[0][0]))))
            _LAST_SENT[0] = now()
        if CUR["task_spend"] + args.reserve / 2 > args.task_cap:
            raise TaskCap(f"task spend ${CUR['task_spend']:.4f} reached the per-task safety stop ${args.task_cap}")
        if CUR["calls"] >= args.max_calls:
            raise Stop(f"calls reached --max-calls {args.max_calls}")
        ntools = len(ckw.get("tools") or [])
        if args.arm == "k0":
            want = 469
        elif args.arm == "a1":
            want = 17
        elif args.arm == "ca":
            want = 0                              # no tool block at all: the agent writes code
        elif args.arm == "ta":
            want = 17 + len(CUR["appended"])
        elif POLICY:                             # the exposure predictor call (if any) carries no tools; the agent's calls carry core + declared + the two wrappers (+ appended definitions in the array layout)
            want = 0 if CUR["declared"] is None else 17 + len(CUR["seeds"]) + (len(CUR["appended"]) if ARRAY else 0)
        elif args.arm in ("a1m", "a1s", "a1sp"):
            want = 17 + len(CUR["seeds"]) if CUR["declared"] is not None else 17
        elif args.arm == "h":                    # the predictor call carries no tools; the agent's calls carry core + predicted + the two wrappers
            want = 0 if CUR["declared"] is None else 17 + len(CUR["seeds"])
        elif args.arm == "ks":
            want = CUR.get("expected") if CUR["declared"] is not None else None
        else:                                    # ps: the predictor call carries no tools; the agent's calls carry the predicted subset
            want = 0 if CUR["declared"] is None else CUR["declared"]
        if want is None:
            raise Stop("tool count rule unresolved for this request")
        if args.mock_fault == "ntools":
            want = -1
        if ntools != want:
            raise Stop(f"{ntools} tools declared in the request, expected {want} for {args.arm}")
        # ScaDS: no provider pin, no usage.include, no reasoning parameter (none of them exists on this route)
        if PRED_EXTRA and POLICY and CUR["declared"] is None and ntools == 0:      # WS7: the exposure predictor request only (no tools declared, before the agent's first request)
            ckw["extra_body"] = {**(ckw.get("extra_body") or {}), **PRED_EXTRA}
            CUR["pred_extra_sent"] = CUR.get("pred_extra_sent", 0) + 1
        ckw.setdefault("max_tokens", args.max_tokens)
        _SEQ[0] += 1
        rid = f"{args.tag}-{_SEQ[0]}"
        if args.dump_requests:      # local file: hash of the whole request body, the output cap, and the head of the last message (task text may appear)
            _m = ckw.get("messages") or []
            with open(RUN / "trace" / "requests.jsonl", "a") as f_:
                f_.write(json.dumps({"id": rid, "task": CUR["task"], "body_sha": hashlib.sha256(json.dumps({"m": _m, "t": ckw.get("tools"), "mt": ckw.get("max_tokens")}, sort_keys=True, default=str).encode()).hexdigest()[:16],
                                     "max_tokens": ckw.get("max_tokens"), "n_messages": len(_m), "n_tools": ntools, "last_role": (_m[-1] or {}).get("role") if _m else None,
                                     "last_head": str((_m[-1] or {}).get("content"))[:160] if _m else None}) + "\n")
        est = CUR["last_prompt"] * PRICE[0] + args.max_tokens * PRICE[2]
        _append({"kind": "pending", "id": rid, "est": round(est, 6), "task": CUR["task"], "ts": utc()})
        rec = {"task": CUR["task"], "run": args.tag, "arm": args.arm, "id": rid, "n_tools": ntools, "n_items": len(ckw.get("messages") or []),
               "tools_sha": hashlib.sha256(json.dumps(ckw.get("tools") or [], sort_keys=True).encode()).hexdigest()[:12],
               "prefix_sha": CUR.get("prefix_sha"), "ts": utc()}
        if "extra_body" in ckw:
            rec["extra_body_keys"] = sorted(ckw["extra_body"])      # WS7 audit: which extra fields this request carried
        if PHASE:                                       # the shared limiter: ceiling, requests/min, output tokens/min, parallel, spacing; per-process spacing as well
            wait_ = args.min_interval - (now() - _LAST_SENT[0])
            if wait_ > 0 and _LAST_SENT[0] > 0:
                time.sleep(min(wait_, args.min_interval))
            LIMITER.acquire(rid)
            _LAST_SENT[0] = now()
        t0 = now()
        try:
            r = _mock_response(ckw) if args.mock else caller(**ckw)
        except Exception as e:
            if PHASE:
                LIMITER.release(rid, 0)
            code = getattr(e, "status_code", None)
            if code == 429 and PHASE:
                ra = None
                try: ra = e.response.headers.get("retry-after")
                except Exception: pass
                PHASE_STOP.write_text(json.dumps({"ts": utc(), "task": CUR["task"], "retry_after": ra}) + "\n")
                _append({"kind": "done", "id": rid, "spend": 0.0, "failed": type(e).__name__, "http": 429, "retry_after": ra, "ts": utc()})
                raise Stop(f"HTTP 429 on {args.model}: stop flag written; no retry (AUTH rule: wait at least max(Retry-After, 120 s), resume once at doubled spacing)") from None
            if code == 429 and not args.mock:
                time.sleep(70)                              # the rate-limit window is one minute
            _append({"kind": "done", "id": rid, "spend": round(est if code not in (400, 401, 402, 403) else 0.0, 6), "failed": type(e).__name__,
                     "http": code, "ts": utc()})
            rec.update(status="error", error=type(e).__name__, http=code, latency_s=round(now() - t0, 2), prompt=0, cached=0, completion=0)
            with open(RUN / "trace" / "calls.jsonl", "a") as f:
                f.write(json.dumps(rec) + "\n")
            _msg = (str(e) + " " + str(getattr(e, "body", ""))).lower()
            _ctx = code == 400 and any(k in _msg for k in ("context length", "context_length", "maximum context", "too many tokens", "input is too long", "prompt is too long", "reduce the length"))
            if code == 400 and (_ctx or (not CUR.get("refused_prev") and (CUR.get("task_prompt") or 0) >= 100000)):      # a context-length refusal is a result of the arm (counted as a failed task), never a stop of the model
                raise TaskRefused(f"HTTP 400 ({'context-length message' if _ctx else 'after the prompt had grown'}), task prompt {CUR['task_prompt']} tokens") from None
            if code in (400, 401, 402, 403):
                raise Stop(f"endpoint refused with HTTP {code}") from None
            CUR["fail_streak"] += 1
            if CUR["fail_streak"] >= 2:
                raise Stop(f"two failed model calls in a row ({type(e).__name__}, HTTP {code})") from None
            raise
        CUR["fail_streak"] = 0
        d = r.model_dump() if hasattr(r, "model_dump") else dict(r)
        u = d.get("usage")
        prov = d.get("provider")
        anomaly = None
        cached_field = "absent"
        if not isinstance(u, dict):
            anomaly, prompt, cached, write, completion, computed, billed = "usage missing", 0, 0, 0, 0, est, None
        else:
            det, cdet = u.get("prompt_tokens_details") or {}, u.get("completion_tokens_details") or {}
            prompt, cached, completion = u.get("prompt_tokens") or 0, det.get("cached_tokens") if det.get("cached_tokens") is not None else (u.get("prompt_cache_hit_tokens") or 0), u.get("completion_tokens") or 0
            cached_field = "cached_tokens" if det.get("cached_tokens") is not None else ("prompt_cache_hit_tokens" if u.get("prompt_cache_hit_tokens") is not None else "absent")
            if (prompt + completion) == 0:
                anomaly = "usage empty (zero tokens)"
            write = det.get("cache_write_tokens") or 0
            computed = (prompt - cached - write) * PRICE[0] + cached * PRICE[1] + write * PRICE[0] + completion * PRICE[2]
            billed = u.get("cost")
            if not isinstance(billed, (int, float)) or isinstance(billed, bool) or not math.isfinite(billed) or billed <= 0:
                anomaly = None      # ScaDS reports no cost: the spend is the reference-unit computation
        spend = max(computed, billed if isinstance(billed, (int, float)) and math.isfinite(billed) and billed > 0 else 0.0)
        if anomaly:
            spend = max(spend, est)
        _append({"kind": "done", "id": rid, "spend": round(spend, 8), "billed": billed if isinstance(billed, (int, float)) else None,
                 "computed": round(computed, 8), "anomaly": anomaly, "provider": prov, "gen": d.get("id"), "ts": utc()})
        if PHASE:
            LIMITER.release(rid, completion)
        CUR["task_spend"] += spend
        CUR["run_spend"] += spend
        CUR["calls"] += 1
        CUR["last_prompt"] = max(CUR["last_prompt"] if CUR["calls"] > 1 else 0, prompt) or CUR["last_prompt"]
        CUR["task_prompt"] = prompt
        if CUR["declared"] is not None:      # lead 2026-12-13: the controller's token state counts agent requests only (the predictor call excluded), as in WS1's offline evaluation
            CUR["t_prompt"] += prompt
            CUR["t_cached"] += cached or 0
            CUR["t_out"] += completion
            CUR["t_last_out"] = completion
            CUR["agent_reqs"] += 1
        ch = (d.get("choices") or [{}])[0]
        msg = ch.get("message") or {}
        names = [((tc.get("function") or {}).get("name") or "") for tc in (msg.get("tool_calls") or [])]
        _OUT_WIN.append((now(), completion))
        rec.update(status="ok", cached_field=cached_field, model=d.get("model"), provider=prov, gen=d.get("id"), prompt=prompt, cached=cached, cache_write=write,
                   completion=completion, reasoning_tokens=(u or {}).get("completion_tokens_details", {}).get("reasoning_tokens") if isinstance(u, dict) else None,
                   reasoning_chars=len(str(msg.get("reasoning") or msg.get("reasoning_content") or "")),
                   cost=billed if isinstance(billed, (int, float)) else None, computed_cost=round(computed, 8), tool_calls=names,
                   finish_reason=ch.get("finish_reason"), latency_s=round(now() - t0, 2), anomaly=anomaly)
        with open(RUN / "trace" / "calls.jsonl", "a") as f:
            f.write(json.dumps(rec) + "\n")
        if anomaly:
            raise Stop(f"spend anomaly: {anomaly}; ledgered at ${spend:.4f}")
        # ScaDS: no provider pin to verify
        return r
    return wrapped


lmm.get_raw_lm_caller = _get
model_config = {"client_name": "openai", "api_type": "chat_completions", "name": args.model, "base_url": args.base,
                "temperature": args.temperature, "drop_reasoning_content": False, "seed": args.seed,
                "cost_per_token": {"input_cache_hit": PRICE[1], "input_cache_miss": PRICE[0], "input_cache_write": 0.0, "output": PRICE[2]},
                "retry_after_n_seconds": 15, "use_cache": False, "max_retries": args.max_retries}
P = os.environ["APPWORLD_EXPERIMENT_PROMPTS_PATH"]
agent_config = {
    "type": "v5_pilot_react_code" if args.arm == "ca" else "v5_pilot_function_calling",
    "model_config": {**model_config, "tool_choice": "auto", "parallel_tool_calls": True},
    "api_predictor_config": {"mode": "predicted" if args.arm in ("ps", "h") else "all", "model_config": dict(model_config), "prompt_file_path": P + "/api_predictor.txt",
                             "demo_task_ids": ["82e2fac_1", "29caf6f_1", "d0b1f43_1"], "max_predicted_apis": 20 if args.arm in ("ps", "h") else 1000},
    "appworld_config": {"random_seed": 100, "raise_on_extra_parameters": True, "include_direct_functions": True, "direct_function_separator": "__"},
    "logger_config": {"color": False, "verbose": True},
    "usage_tracker_config": {"max_cost_overall": 1000, "max_cost_per_task": 10, "max_output_tokens_per_task": 100000},
    "prompt_file_path": P + "/function_calling_agent/instructions.txt",
    "demo_messages_file_path": P + "/function_calling_agent/demos.json",
    "max_steps": 50, "log_lm_calls": True, "skip_if_finished": False,
}
if args.arm == "ca":       # the shipped ReAct code agent config (experiments/configs/simplified_react_code_agent/*): no tools, no predictor, as shipped
    agent_config = {"type": "v5_pilot_react_code", "model_config": dict(model_config),
                    "appworld_config": {"random_seed": 100, "raise_on_extra_parameters": True}, "logger_config": {"color": False, "verbose": True},
                    "usage_tracker_config": agent_config["usage_tracker_config"], "prompt_file_path": P + "/react_code_agent/instructions.txt",
                    "ignore_multiple_calls": True, "max_prompt_length": None, "max_output_length": None, "max_steps": 50, "log_lm_calls": True,
                    "skip_if_finished": False}
credit0 = provider_check("start") if live else None
meta = dict(tag=args.tag, arm=args.arm, model=args.model, base="(from the environment)", provider=args.provider, seed=args.seed, temperature=args.temperature,
            timeout=args.timeout, max_retries=args.max_retries, sdk_max_retries=0, max_tokens=args.max_tokens, k=args.k,
            surface_note=bool(args.surface_note), size=args.size, dist_seed=args.dist_seed,
            check_params=(dict(WASTE.DEFAULT, **CHECK_P) if CHECK else None), check_sha256=hashlib.sha256(pathlib.Path(WASTE.__file__).read_bytes()).hexdigest() if CHECK else None,
            mem_file_sha256=hashlib.sha256(open(args.mem_file, "rb").read()).hexdigest() if args.mem_file else None,
            memory_file_sha256=hashlib.sha256(open(args.memory_file, "rb").read()).hexdigest() if args.memory_file else None, price=args.price, global_cap=args.global_cap, task_cap=args.task_cap, reserve=args.reserve,
            reasoning_effort=args.reasoning_effort or None, reasoning_enabled=args.reasoning_enabled, predictor_extra_body=PRED_EXTRA or None,
            extra_body_provider={"order": [args.provider], "allow_fallbacks": False}, tasks=ids,
            task_file_sha256=hashlib.sha256(open(args.task_file, "rb").read()).hexdigest(), mock=args.mock, mock_fault=args.mock_fault,
            dry_run=args.dry_run, started=utc(), harness_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
            fixed_surface_sha256=hashlib.sha256(open(WS / "design/package-v5/tools/fixed_surface/fixed_surface.py", "rb").read()).hexdigest(),
            split=args.split, data_root=str(DATA), heldout=HELDOUT, need_available=NEED_OK, policy_harness=True,
            policy=dict(arm=args.arm, route=ROUTE, config=RUNCFG, components_on=COMP, sources=POLICY_SRC, history_sha256=HISTORY_SHA, loo_history=args.loo_history, max_declared=args.max_declared,
                        max_policy_errors=args.max_policy_errors) if POLICY else None,
            provider_usage_at_start=credit0[0] if credit0 else None, provider_usage_since_pilot_began=credit0[1] if credit0 else None)
(RUN / "run-meta.json").write_text(json.dumps(meta, indent=1))
if POLICY:
    policy_event({"kind": "config", "route": ROUTE, "config": RUNCFG, "components_on": COMP, "arm": args.arm, "sources": POLICY_SRC, "history_sha256": HISTORY_SHA, "model": args.model})
log(f"run {args.tag}: arm {args.arm}, model {args.model}, {len(ids)} tasks, dry_run {args.dry_run}, mock {args.mock}, ledger ${ledger_total():.4f}")
agent = Agent.from_dict(agent_config)
if args.dry_run:
    from appworld.task import Task
    docs = [d for d in Task.load(ids[0]).api_docs.function_calling() if not d["function"]["name"].startswith("api_docs__")]
    core = [d for d in docs if is_core(d["function"]["name"])]
    log(f"dry run: {len(docs)} definitions declared by k0, core {len(core)}; a1 declares {len(core) + 2}; {len(ids)} tasks; no call made")
    sys.exit(0)

stats = {"meta": meta, "tasks": {}}
exp = args.tag
agent.logger.initialize(experiment_name=exp, num_tasks=len(ids), num_processes=1, process_index=0)
code, streak = 0, 0
with AppWorld.initializer(update_defaults=True, experiment_name=exp, **agent.appworld_config):
    for i, tid in enumerate(ids, 1):
        if live:
            try:
                provider_check(f"task {i}")
            except Stop as e:
                log(f"STOP before task {i} ({tid}): {e}")
                stats["stopped"] = str(e)
                code = 3
                break
        CUR.update(task_prompt=0, task=tid, task_spend=0.0, called=[], queries=[], mock_step=0, surface=None, declared=None, declared_names=[], seeds=[], appended=[], expected=None, predicted_n=None,
                   ctl=None, ctl_calls=[], ctl_by_id={}, agent_reqs=0, t_prompt=0, t_cached=0, t_out=0, t_last_out=0, t0=now(), ctl_n={}, policy_info=None, guard=None, rechecked=False)
        t0, c0, s0 = now(), CUR["calls"], CUR["run_spend"]
        rec = {"index": i, "exception": None}
        try:
            agent.solve_task(tid)
        except Stop as e:
            log(f"STOP at task {i} ({tid}): {e}")
            rec["exception"] = "Stop"
            stats["tasks"][tid] = rec
            stats["stopped"] = str(e)
            code = 3
            break
        except PolicyStop as e:
            log(f"task {i} ({tid}) ended by a policy stop: {e}")
            rec["policy_stop"] = {"reason": str(e), "step": CUR["agent_reqs"]}
            policy_event({"kind": "policy_stop", "step": CUR["agent_reqs"], "reason": str(e)})
            streak = 0
        except TaskCap as e:
            log(f"task {i} ({tid}) ended by the per-task safety stop: {e}")
            rec["exception"] = "TaskCap"
        except TaskRefused as e:
            log(f"task {i} ({tid}) ended by a refusal of the route: {e}")
            rec["exception"] = "TaskCap"          # counted like a cap (a failed task with its spend), labelled below
            rec["refused_400"] = True
        except Exception as e:
            rec["exception"] = type(e).__name__
            print(traceback.format_exc())
            streak += 1
        else:
            streak = 0
        surf = CUR["surface"]
        called = list(CUR["called"])
        completed = "supervisor__complete_task" in called
        CUR["refused_prev"] = bool(rec.get("refused_400"))
        terminated = ("policy_stop" if rec.get("policy_stop") else "refused_400" if rec.get("refused_400") else "task_cap" if rec["exception"] == "TaskCap" else "exception" if rec["exception"] else "completed_called" if completed
                      else "step_cap" if agent.step_number >= 50 else "ended_without_complete")
        rec.update(steps=agent.step_number, seconds=round(now() - t0, 1), calls=CUR["calls"] - c0, spend=round(CUR["run_spend"] - s0, 6),
                   declared=CUR["declared"], tool_calls_total=len(called), needed=len(NEED[tid]) if NEED_OK else None, terminated=terminated,
                   called_names=sorted(set(called)), needed_names=sorted(NEED[tid]) if NEED_OK else None)
        if args.arm == "ca":      # code agent: the calls are names parsed from the code; their errors are not attributed
            rec.update(place_order_calls=called.count(PLACE_ORDER), place_order_errors=None)
        else:
            rec.update(run_hooks.place_order_summary(CUR["ctl_calls"]))      # the sqlmodel issue: every amazon place_order fails, in every arm
        if POLICY:
            rec["policy"] = {"layout": COMP["layout"], "components_on": COMP, "arm": args.arm, "config_exposure": RUNCFG["exposure"], "config_control": RUNCFG["control"], "info": CUR["policy_info"],
                             "control": dict(CUR["ctl_n"]), "policy_errors_so_far": POLICY_ERRORS[0]}
            policy_event({"kind": "task_summary", "policy": rec["policy"], "agent_requests": CUR["agent_reqs"], "policy_stop": rec.get("policy_stop"), **run_hooks.place_order_summary(CUR["ctl_calls"])})
        if args.arm in ("ks", "ps", "a1m", "h", "a1s", "a1sp") or POLICY:
            dn = set(CUR["declared_names"])
            rec.update(declared_needed=len(NEED[tid] & dn) if NEED_OK else None, declared_non_core=len([n for n in dn if not is_core(n)]), seeds=list(CUR["seeds"]),
                       seeds_called=len(set(CUR["seeds"]) & set(called)), seeds_needed=len(set(CUR["seeds"]) & NEED[tid]) if NEED_OK else None)
            if args.arm in ("ks", "ps", "h") or POLICY:
                rec.update(declared_names=sorted(dn))
            if args.arm == "h":
                rec.update(predicted_n=CUR.get("predicted_n"))      # AU5: the predictor's list size including core tools; `seeds` of an h record are the predicted NON-CORE tools declared next to the core tools
        if ARRAY:
            rec.update(appended=list(CUR["appended"]), appended_n=len(CUR["appended"]), native_calls=CUR.get("native_calls", 0))
        CUR["native_calls"] = 0
        if surf is not None:
            fc = surf.failure_counts()
            rec.update(surface=fc, searches=len(surf.searches), no_matches=surf.no_matches, shown=len(surf.shown),
                       shown_names=sorted(surf.shown), undiscovered_names=sorted(set(surf.undiscovered_calls)), recall=surf.recall(NEED[tid]) if NEED_OK else None,
                       routes=dict(collections.Counter(r for r, _ in surf.routes)),
                       friction_calls=fc["direct_attempts"] + fc["unknown_calls"] + fc["bad_args"], all_calls=len(called))
            with open(RUN / "queries.jsonl", "a") as f:     # model-written queries and the names returned (task-derived text): local only
                f.write(json.dumps({"task": tid, "searches": CUR["queries"]}) + "\n")
        else:
            rec.update(needed_called=len(NEED[tid] & set(called)) if NEED_OK else None)
        stats["tasks"][tid] = rec
        (RUN / "stats.json").write_text(json.dumps(stats, indent=1, default=str))
        log(f"task {i}/{len(ids)} {tid}: steps {rec['steps']}, requests {rec['calls']}, ${rec['spend']:.4f}, {terminated}, exception {rec['exception']}, "
            f"run ${CUR['run_spend']:.4f}, ledger ${ledger_total():.4f}")
        if streak >= 2:
            log("STOP: two tasks in a row ended with an exception")
            stats["stopped"] = "two exceptions"
            code = 4
            break
done = [t for t in ids if stats["tasks"].get(t, {}).get("exception") in (None, "TaskCap")]
ev = {"individual": {}, "per_task_errors": {}}
for t_ in done:
    try:
        ev["individual"][t_] = evaluate_tasks(task_ids=[t_], experiment_name=exp, suppress_errors=True, include_details=True,
                                              save_reports=True)["individual"][t_]
    except Exception as e:
        ev["per_task_errors"][t_] = f"{type(e).__name__}: {e}"
(RUN / "evaluation.json").write_text(json.dumps(ev, indent=1, default=str))
stats["finished"] = utc()
stats["spend"] = round(CUR["run_spend"], 6)
if live and not PHASE:
    try:
        c = credit()
        stats["provider_usage_at_end"] = c["usage"]
        stats["provider_usage_since_pilot_began"] = c["usage"] - BASE_USAGE
    except Stop:
        pass
(RUN / "stats.json").write_text(json.dumps(stats, indent=1, default=str))
log(f"run {args.tag} finished, exit {code}; run spend ${CUR['run_spend']:.4f}; requests {CUR['calls']}; ledger ${ledger_total():.4f}")
sys.exit(code)
