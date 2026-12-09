#!/usr/bin/env python
"""[ScaDS + H COPY (AUTH-072, INT-T-113, Option A0 of design/package-v5/19-provisional-experimental-designs.md). Source 1: design/package-v5/tools/v5_pilot_scads.py (sha256 309eff835a69a78e8c7dae912aa536d3945f1bcd9dcc2165d702debeb6cf0b1b), the pinned harness of the DeepSeek study. Source 2: the group-B diff of design/package-v5/tools/v5_pilot_gb.py against v5_pilot.py (arm `h`, the staged hybrid of AUTH-047 including the AU5 corrections), applied by patch (seven clean hunks; the docstring and the OpenRouter cap hunks are replaced by the changes below). Changes against the ScaDS harness: (1) the new arm `h`: stage 1 is the benchmark's predictor (one billed call, up to 20 tools, as in ps), stage 2 is A1's fixed surface (15 core tools, tools__search, tools__call) plus the predicted non-core tools, constant within a task; a failed predictor call stops the run (AU5); (2) its own ledger `local/ledger-scads-h.jsonl` and a request ceiling of 2,400 (AUTH-072). No other arm's code path is changed.]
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
import argparse, collections, datetime, hashlib, json, math, os, pathlib, random, re, sys, time, traceback

WS = pathlib.Path(__file__).resolve().parents[3]
AW = pathlib.Path(os.path.expanduser("~/r3-work"))
sys.path.insert(0, str(WS / "design/package-v5/tools/fixed_surface"))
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
ap.add_argument("--arm", choices=["k0", "a1", "ks", "ps", "a1m", "ca", "h", "ta", "a1s", "a1sp"], help="h the staged hybrid (predictor, then A1's surface plus the predicted tools; AUTH-047); ca the benchmark's ReAct code agent (no tools declared); k0 all declared; a1 fixed surface; ks catalogue of --size (core + required + random distractors); ps benchmark predicted subset; a1m a1 + seeds from --memory-file")
ap.add_argument("--size", type=int, default=0, help="ks only: declared tools in total")
ap.add_argument("--dist-seed", type=int, default=20261111, help="ks only: constant of the per-task distractor permutation")
ap.add_argument("--phase-auth", default=os.environ.get("E_PHASE_AUTH_FILE", ""), help="Stage C live runs: the human's phase authorisation file (JSON; see inputs/stagec/)")
ap.add_argument("--pad-file", default="", help="a1sp only: JSON {task id: total number of declared non-core tools (needed plus distractors), at most 12}")
ap.add_argument("--memory-file", default="", help="a1m only: JSON {task id: [seed tool names]} built by build_memory_seeds.py")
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
live = not (args.dry_run or args.mock or args.init_ledger or args.credit or args.funds)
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
PHASE = False
PHASE_CFG = {}
PHASE_STOP = None
if live:      # Stage C: a live run needs the human's phase authorisation file; the legacy caps of AUTH-042/044/072 (reference units, OpenRouter credit, a 2,400 request cap) do not apply to this copy
    if not args.phase_auth:
        sys.exit("a live run of the Phase C harness needs --phase-auth (or E_PHASE_AUTH_FILE): the human's phase authorisation file; nothing was run")
    try:
        PHASE_CFG = json.load(open(args.phase_auth))
    except Exception as e:
        sys.exit(f"the phase authorisation file cannot be read ({type(e).__name__}); nothing was run")
    _c = PHASE_CFG
    _bad = []
    if _c.get("phase") is not True or _c.get("stage") != "C" or _c.get("auth") != "AUTH-076": _bad.append("phase/stage/auth")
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
    _pd.mkdir(parents=True, exist_ok=True)
    args.ledger = str(_pd / f"ledger-{args.tag}.jsonl")
    PHASE_STOP = _pd / ("STOP-" + re.sub(r"[^A-Za-z0-9]+", "-", args.model))      # a 429 on this model writes this flag; every process of the model refuses to send while it exists
if live and False:
    if args.key_headroom < 0.10:
        sys.exit("--key-headroom must be at least 0.10; nothing was run")
    if args.min_interval < 6.0 or args.max_requests_total > 2400 or args.out_tokens_per_min > 8000:
        sys.exit("live ScaDS runs need --min-interval >= 6 (at most 10 requests per minute), --max-requests-total <= 2400 (AUTH-072; AUTH-044 allowed 7500 for the DeepSeek study) and --out-tokens-per-min <= 8000 (the key limit is 10,000); nothing was run")
    if args.reserve < 0.10 or args.task_cap > 0.75 or args.max_calls > 800 or args.max_tokens > 16384:
        sys.exit("live runs need reserve >= 0.10, task-cap <= 0.75, max-calls <= 800, max-tokens <= 16384; nothing was run")
    if pathlib.Path(args.ledger).resolve() != DEFAULT_LEDGER.resolve():
        sys.exit("live runs use the default ledger only; nothing was run")
    if not args.price:
        sys.exit("--price is required for live runs (reference units; nothing was run)")
    if not args.base:
        sys.exit("SCADS_BASE_URL is not set; nothing was run")
    if not DEFAULT_LEDGER.exists():
        sys.exit("the live ledger does not exist: create it once with --init-ledger (a missing ledger must not reset the cap); nothing was run")
    if args.mock_fault != "none":
        sys.exit("--mock-fault is for --mock only; nothing was run")
if args.mock or args.dry_run:
    args.ledger = str(pathlib.Path(args.ledger).with_name("ledger-mock.jsonl"))
LEDGER = pathlib.Path(args.ledger)
LEDGER.parent.mkdir(parents=True, exist_ok=True)
if PHASE and not LEDGER.exists():
    LEDGER.write_text(json.dumps({"kind": "init", "note": "Stage C phase ledger"}) + "\n")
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
RUN = PILOT / RUNS_DIR / args.tag
if RUN.exists():
    sys.exit(f"{RUN} already exists: every run needs a new tag; nothing was run")
DATA = AW / "aw-root" / "data"
task_doc = json.load(open(args.task_file))
allowed = task_doc["tasks"]
dev = {l.strip() for l in open(DATA / "datasets" / "dev.txt") if l.strip()}
assert set(allowed) <= dev, "the pilot tasks must be dev tasks"
ids = args.ids or allowed
bad = [t for t in ids if t not in set(allowed)]
if bad:
    sys.exit(f"not pilot tasks: {bad}; nothing was run")
if args.limit:
    ids = ids[: args.limit]
(RUN / "trace").mkdir(parents=True)
os.symlink(DATA, RUN / "data")     # train and dev only; the test_normal root is never referenced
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


NEED = {t: {a.replace(".", "__") for a in json.load(open(DATA / "tasks" / t / "ground_truth" / "required_apis.json")) if not is_core(a)} for t in ids}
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
       "declared": None, "appended": [], "mock_step": 0, "last_prompt": 80000, "events": 0, "gaps": []}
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

NAME_OK = re.compile(r"^[a-z][a-z0-9_]*__[a-z][a-z0-9_]*$")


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
        CUR["prefix_sha"] = hashlib.sha256(json.dumps(self.messages[:1], sort_keys=True).encode()).hexdigest()[:16]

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
            event({"type": "result", "step": step - 1, "name": o.metadata.get("function_name"), "chars": len(c),
                   "error": ("Traceback" in c) or c.startswith("Execution failed") or c.startswith("error:")})
        inputs, usage, status = super().second_onwards_execution_inputs_usage_and_status(last_execution_outputs)
        calls = {tc.get("call_id", tc.get("id")): tc for tc in (self.messages[-1].get("tool_calls") or [])} if self.messages else {}
        for ei in inputs:
            name = ei.metadata["function_name"]
            CUR["called"].append(name)
            ev = {"type": "call", "step": step, "name": name}
            if not NAME_OK.match(name):      # never splice an odd model-written name into code (either arm)
                ei.content = "print('error: invalid tool name')"
                ev["route"] = "invalid_name"
                event(ev)
                continue
            if self.surface is None:
                ev["route"] = "declared"
                event(ev)
                continue
            self.surface.assert_request_tools(self.functions[:len(self.functions) - len(CUR["appended"])] if args.arm == "ta" else self.functions)   # a1: the array actually sent is the constant surface (V5-R12); ta: its prefix is the constant surface and only appended definitions follow
            try:
                parsed = json.loads(calls[ei.metadata["id"]]["function"]["arguments"])
            except Exception:
                parsed = None
            if args.arm == "ta" and name in CUR["appended"]:      # a native call of an appended definition: the base class has already built print(name(**arguments))
                ev["route"] = "native_appended"
                ev.update(shown_before=True, needed=name in NEED[CUR["task"]])
                CUR["native_calls"] = CUR.get("native_calls", 0) + 1
                event(ev)
                continue
            p = self.surface.plan(name, parsed)
            ev["route"] = p["kind"]
            if args.arm == "ta" and p["kind"] == "search":
                got = list(self.surface.searches[-1][1]) if self.surface.searches else []
                new = [n for n in got if n not in CUR["appended"] and n in self._cleaned_by_name]
                for n in new:
                    self.functions.append(json.loads(json.dumps(self._cleaned_by_name[n])))     # the definition goes into the tools array, at the end
                    CUR["appended"].append(n)
                p["text"] = ("Added to your tool list (call them directly by their own names): " + ", ".join(got)) if got else p["text"]
            if p["kind"] == "search":
                q = str((parsed or {}).get("query", ""))[:300]
                names = list(self.surface.searches[-1][1]) if self.surface.searches else []
                CUR["queries"].append({"query": q, "returned": names})
                ev["returned"] = len(names)
            if p["kind"] == "run":
                inner = p["inner"]
                ev.update(inner=inner, shown_before=inner in self.surface.shown or inner in self.surface.core, needed=inner in NEED[CUR["task"]])
                if not NAME_OK.match(inner) or not isinstance(p["args"], dict):
                    ei.content = "print('error: invalid tool call')"
                else:
                    ei.content = f"print({inner}(**{p['args']!r}))"
            else:
                ei.content = f"print({p['text']!r})"
                ev["error_text"] = p["kind"] == "text"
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
    if args.arm in ("ps", "h") and not ckw.get("tools") and CUR["declared"] is None:       # the predictor call: a text answer, not a tool call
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
    elif args.arm == "ta":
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
        ckw.setdefault("max_tokens", args.max_tokens)
        _SEQ[0] += 1
        rid = f"{args.tag}-{_SEQ[0]}"
        est = CUR["last_prompt"] * PRICE[0] + args.max_tokens * PRICE[2]
        _append({"kind": "pending", "id": rid, "est": round(est, 6), "task": CUR["task"], "ts": utc()})
        rec = {"task": CUR["task"], "run": args.tag, "arm": args.arm, "id": rid, "n_tools": ntools, "n_items": len(ckw.get("messages") or []),
               "tools_sha": hashlib.sha256(json.dumps(ckw.get("tools") or [], sort_keys=True).encode()).hexdigest()[:12],
               "prefix_sha": CUR.get("prefix_sha"), "ts": utc()}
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
            memory_file_sha256=hashlib.sha256(open(args.memory_file, "rb").read()).hexdigest() if args.memory_file else None, price=args.price, global_cap=args.global_cap, task_cap=args.task_cap, reserve=args.reserve,
            reasoning_effort=args.reasoning_effort or None, reasoning_enabled=args.reasoning_enabled,
            extra_body_provider={"order": [args.provider], "allow_fallbacks": False}, tasks=ids,
            task_file_sha256=hashlib.sha256(open(args.task_file, "rb").read()).hexdigest(), mock=args.mock, mock_fault=args.mock_fault,
            dry_run=args.dry_run, started=utc(), harness_sha256=hashlib.sha256(open(__file__, "rb").read()).hexdigest(),
            fixed_surface_sha256=hashlib.sha256(open(WS / "design/package-v5/tools/fixed_surface/fixed_surface.py", "rb").read()).hexdigest(),
            provider_usage_at_start=credit0[0] if credit0 else None, provider_usage_since_pilot_began=credit0[1] if credit0 else None)
(RUN / "run-meta.json").write_text(json.dumps(meta, indent=1))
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
        CUR.update(task_prompt=0, task=tid, task_spend=0.0, called=[], queries=[], mock_step=0, surface=None, declared=None, declared_names=[], seeds=[], appended=[], expected=None, predicted_n=None)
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
        terminated = ("refused_400" if rec.get("refused_400") else "task_cap" if rec["exception"] == "TaskCap" else "exception" if rec["exception"] else "completed_called" if completed
                      else "step_cap" if agent.step_number >= 50 else "ended_without_complete")
        rec.update(steps=agent.step_number, seconds=round(now() - t0, 1), calls=CUR["calls"] - c0, spend=round(CUR["run_spend"] - s0, 6),
                   declared=CUR["declared"], tool_calls_total=len(called), needed=len(NEED[tid]), terminated=terminated,
                   called_names=sorted(set(called)), needed_names=sorted(NEED[tid]))
        if args.arm in ("ks", "ps", "a1m", "h", "a1s", "a1sp"):
            dn = set(CUR["declared_names"])
            rec.update(declared_needed=len(NEED[tid] & dn), declared_non_core=len([n for n in dn if not is_core(n)]), seeds=list(CUR["seeds"]),
                       seeds_called=len(set(CUR["seeds"]) & set(called)), seeds_needed=len(set(CUR["seeds"]) & NEED[tid]))
            if args.arm in ("ks", "ps", "h"):
                rec.update(declared_names=sorted(dn))
            if args.arm == "h":
                rec.update(predicted_n=CUR.get("predicted_n"))      # AU5: the predictor's list size including core tools; `seeds` of an h record are the predicted NON-CORE tools declared next to the core tools
        if args.arm == "ta":
            rec.update(appended=list(CUR["appended"]), appended_n=len(CUR["appended"]), native_calls=CUR.get("native_calls", 0))
        CUR["native_calls"] = 0
        if surf is not None:
            fc = surf.failure_counts()
            rec.update(surface=fc, searches=len(surf.searches), no_matches=surf.no_matches, shown=len(surf.shown),
                       shown_names=sorted(surf.shown), undiscovered_names=sorted(set(surf.undiscovered_calls)), recall=surf.recall(NEED[tid]),
                       routes=dict(collections.Counter(r for r, _ in surf.routes)),
                       friction_calls=fc["direct_attempts"] + fc["unknown_calls"] + fc["bad_args"], all_calls=len(called))
            with open(RUN / "queries.jsonl", "a") as f:     # model-written queries and the names returned (task-derived text): local only
                f.write(json.dumps({"task": tid, "searches": CUR["queries"]}) + "\n")
        else:
            rec.update(needed_called=len(NEED[tid] & set(called)))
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
