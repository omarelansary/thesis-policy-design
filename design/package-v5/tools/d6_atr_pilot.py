"""D6 pilot on ATRBench (AUTH-067; design/package-v5/inputs/d6/D6-ATR-PILOT-PROTOCOL.md). Four conditions per test session; the model names up to 3 tools; results are appended per (session, condition) to a jsonl: resumable.
Run through run_scripts/d6_pilot_run.sh (it loads the key into a scrubbed environment). Offline: --mock. Key only from the environment (SCADS_API_KEY, SCADS_BASE_URL), popped after use, never printed or written."""
import argparse, glob, json, os, pathlib, random, re, sys, time, datetime
import yaml
ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--model", default="deepseek-ai/DeepSeek-V4.1-Flash")
ap.add_argument("--min-interval", type=float, default=12.0)
ap.add_argument("--max-requests", type=int, default=1500)
ap.add_argument("--limit", type=int, default=0, help="only the first N sessions (tests)")
ap.add_argument("--max-tokens", type=int, default=4000)
ap.add_argument("--mock", action="store_true")
args = ap.parse_args()
if not args.mock and (args.min_interval < 12 or args.max_requests > 1500):
    sys.exit("the protocol allows at least 12 s between requests and at most 1,500 requests; nothing was run")
N = pathlib.Path("design/package-v5/inputs/pilot/local/d6/atrbench")
OUT = pathlib.Path(args.out); OUT.mkdir(parents=True, exist_ok=True)
RES = OUT / "results.jsonl"; STOP = os.environ.get("D6_STOP_FILE")
y = yaml.safe_load(open(N / "ontology/tools.yaml"))
tools = {}
for dom in y["domains"].values():
    for t in dom["tools"]: tools[t["name"]] = " ".join(t["description"].split())
for t in (y.get("base_tools") or {}).get("tools", []):      # the tools every session exposes besides its domain's
    tools[t["name"]] = " ".join((t.get("description") or "").split())[:200]
assert len(tools) == 74, len(tools)
CAT = "\n".join(f"- {n}: {d}" for n, d in sorted(tools.items()))
eps = [json.load(open(f)) for f in sorted(glob.glob(str(N / "data/personas/*/episodes/*.json")))]
L = {}
for e in eps:
    used = set()
    for s in e["learning_sessions"]:
        used |= set(s.get("expected_tools") or []); used |= {x["tool"] for x in s.get("gold_trajectory") or [] if isinstance(x, dict) and "tool" in x}
    L[e["persona_id"]] = sorted(used & set(tools))
rng = random.Random(100); pids = sorted(L)
units = []
for e in eps:
    sig = set(e["metadata"].get("actual_signal_overlap_rules") or []); others = [q for q in pids if q != e["persona_id"]]
    for t in e["test_sessions"]:
        off = [x["name"] if isinstance(x, dict) else x for x in (t["local_env"].get("tools") or []) if (isinstance(x, dict) and "name" in x) or isinstance(x, str)]
        units.append(dict(sid=t["session_id"], pid=e["persona_id"], instr=t["instruction"], gold=t["labels"]["task_success"]["required_actions"][0]["tool"], signal=t["rule_id"] in sig, offered=off, placebo=rng.choice(others)))
if args.limit: units = units[:args.limit]
FRAME = "You are an assistant that acts for a user through tools. {ctx}\nUser request: {instr}\nWhich tools would you call to carry out this request? Answer ONLY with a JSON list of at most 3 tool names from the tools above, most important first."
def prompt(u, cond):
    if cond == "D": ctx = "Tools available:\n" + "\n".join(f"- {n}: {tools.get(n, '')}" for n in u["offered"])
    else:
        ctx = "Tools available:\n" + CAT
        if cond == "B": ctx += "\nTools this user's earlier sessions used: " + ", ".join(L[u["pid"]])
        if cond == "C": ctx += "\nTools this user's earlier sessions used: " + ", ".join(L[u["placebo"]])
    return FRAME.format(ctx=ctx, instr=u["instr"])
done = set()
if RES.exists():
    for l in open(RES):
        try: r = json.loads(l); done.add((r["sid"], r["cond"]))
        except Exception: pass
todo = [(u, c) for u in units for c in "ABCD" if (u["sid"], c) not in done]
print(f"{datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None):%FT%TZ} units {len(units)}, conditions done {len(done)}, to do {len(todo)}, cap {args.max_requests}", file=sys.stderr, flush=True)
client = None
if not args.mock:
    from openai import OpenAI
    key = os.environ.pop("SCADS_API_KEY", ""); url = os.environ.get("SCADS_BASE_URL", "")
    if not key or not url: sys.exit("SCADS_API_KEY or SCADS_BASE_URL is not set; nothing was run")
    client = OpenAI(api_key=key, base_url=url, timeout=300, max_retries=0); del key
def parse(txt):
    m = re.search(r"\[[^\[\]]*\]", txt or "", re.S)
    try: v = json.loads(m.group(0)) if m else []
    except Exception: v = []
    return [x for x in v if isinstance(x, str)][:3]
sent = len(done); last = 0.0; fails = 0
for u, c in todo:
    if STOP and os.path.exists(STOP): print("stop file: stopping cleanly", file=sys.stderr); sys.exit(9)
    if sent >= args.max_requests: print("request cap reached", file=sys.stderr); sys.exit(3)
    p = prompt(u, c)
    if args.mock:
        txt = json.dumps([u["gold"]] if hash((u["sid"], c)) % 3 else ["x"]); pt = len(p) // 4; ct = 5; fin = "stop"
    else:
        wait = args.min_interval - (time.time() - last)
        if wait > 0: time.sleep(wait)
        last = time.time()
        try:
            r = client.chat.completions.create(model=args.model, messages=[{"role": "user", "content": p}], temperature=0, seed=100, max_tokens=args.max_tokens)
            txt = r.choices[0].message.content or ""; pt, ct, fin = r.usage.prompt_tokens, r.usage.completion_tokens, r.choices[0].finish_reason; fails = 0
        except Exception as ex:
            code = getattr(ex, "status_code", None); fails += 1; sent += 1
            print(f"request failed: {type(ex).__name__} {code}", file=sys.stderr, flush=True)
            if code in (400, 401, 402, 403) or fails >= 2: print("stopping: a fatal code or two failed calls in a row", file=sys.stderr); sys.exit(4)
            time.sleep(70 if code == 429 else 30); continue
    sent += 1
    row = dict(sid=u["sid"], pid=u["pid"], cond=c, signal=u["signal"], gold=u["gold"], named=parse(txt), prompt_tokens=pt, completion_tokens=ct, finish=fin, ts=datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat() + "Z")
    with open(RES, "a") as f: f.write(json.dumps(row) + "\n"); f.flush(); os.fsync(f.fileno())
have = set()
for l in open(RES):
    try: r = json.loads(l); have.add((r["sid"], r["cond"]))
    except Exception: pass
left = [(u["sid"], c) for u in units for c in "ABCD" if (u["sid"], c) not in have]
if left:   # a failed request is not retried inside a pass: the missing ones are done by the next pass
    print(f"not finished: {len(left)} conditions are still missing (failed requests); exit 5", file=sys.stderr); sys.exit(5)
print("finished: every condition of every unit is in the results file", file=sys.stderr)
