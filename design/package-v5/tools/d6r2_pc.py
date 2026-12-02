"""D6 agent, round 2, pilot P-C driver (protocol inputs/d6-agent/D6R2-02-PC-PROTOCOL.md; derived from the P-B driver d6c_notepilot.py). Phase W: a model writes one note per needed learning session, TOLD TO NAME THE TOOLS (resumable).
Phase R: six arms per ATRBench non-core-gold test session (N core only, M rule seeds, X placebo seeds, C seeds converted from tool names in the 10 nearest notes, T the same notes as text, R the raw earlier sessions as text), sessions in a fixed pseudo-random order;
the model names up to 3 tools or SEARCH; a deterministic TF-IDF search answers SEARCH entries (K = 3, at most 2 queries) and the model is asked once more. Results appended per (sid, arm, rep, step): resumable.
Run through tools/d6r2_run.sh (loads only the university API key and base URL into a scrubbed environment). Offline: --mock. Key only from the environment, popped after use, never printed or written.
Exit codes: 0 done, 3 request cap, 4 fatal or two failures in a row, 5 something missing, 9 stop file."""
import argparse
import datetime
import importlib.util
import json
import os
import pathlib
import re
import sys
import time
import zlib

ap = argparse.ArgumentParser()
ap.add_argument("--out", required=True)
ap.add_argument("--model", default="deepseek-ai/DeepSeek-V4.1-Flash")
ap.add_argument("--min-interval", type=float, default=12.0)
ap.add_argument("--max-requests", type=int, default=5000)
ap.add_argument("--limit", type=int, default=0, help="only the first N sessions (tests)")
ap.add_argument("--reps", default="1", help="replicates to run, e.g. 1 or 1,2")
ap.add_argument("--arms", default="NMXCTR")
ap.add_argument("--note-max-tokens", type=int, default=8000)
ap.add_argument("--phase", default="both", choices=["both", "write", "read"])
ap.add_argument("--max-tokens", type=int, default=4000)
ap.add_argument("--mock", action="store_true")
args = ap.parse_args()
HERE = pathlib.Path(__file__).resolve().parent
if not args.mock and (args.max_requests > 5000):
    sys.exit("the protocol allows at most 5,000 requests per pilot (D6R2-02); nothing was run")
ATR = pathlib.Path(os.environ.get("D6A_ATR", "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/d6/atrbench"))
UNITS = HERE.parent / "inputs/pilot/local/d6a/seedpilot/units.json"
UNITS2 = HERE.parent / "inputs/pilot/local/d6a/notepilot/units2.json"
OUT = pathlib.Path(args.out)
OUT.mkdir(parents=True, exist_ok=True)
RES, LOG = OUT / "results.jsonl", OUT / "requests.log"
STOP = os.environ.get("D6_STOP_FILE")
spec = importlib.util.spec_from_file_location("base", HERE / "d6_atr_memory_policies.py")
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
import yaml  # noqa: E402

y = yaml.safe_load(open(ATR / "ontology/tools.yaml"))
tools = {}
for dom in y["domains"].values():
    for t in dom["tools"]:
        tools[t["name"]] = " ".join(t["description"].split())
for t in (y.get("base_tools") or {}).get("tools", []):
    tools[t["name"]] = " ".join((t.get("description") or "").split())[:200]
assert len(tools) == 74, len(tools)
U = json.load(open(UNITS, encoding="utf-8"))
U2 = json.load(open(UNITS2, encoding="utf-8"))
CORE = U["core"]
import hashlib  # noqa: E402
units = sorted((u for u in U["units"] if not u["gold_core"]), key=lambda u: hashlib.sha256((u["sid"] + "r2pc").encode()).hexdigest())[: args.limit or None]
U2U = {x["sid"]: x for x in U2["units"]}
LEARN = {l["lid"]: l for l in U2["learn"]}
NOTES = OUT / "notes.jsonl"
for u in units:
    u["near"], u["placebo"] = U2U[u["sid"]]["near"], U2U[u["sid"]]["placebo"]
TF = base.Tfidf([n.replace("_", " ") + " " + d for n, d in sorted(tools.items())])
TV = {n: TF.vec(n.replace("_", " ") + " " + d) for n, d in tools.items()}
FRAME = ("You are an assistant that acts for a user through tools. Tools available now:\n{avail}\n"
         "A search is also available: it returns up to 3 matching tools from a catalogue of 74 tools, and you can name those tools afterwards. Write a SEARCH entry only for a tool that a step of the request needs and that is not in the list above; if the listed tools are enough, do not search.\n"
         "User request: {instr}\nWhich tools would you call to carry out this request? Answer ONLY with a JSON list of at most 3 entries, most important first. "
         "Each entry is either a tool name from the list above or SEARCH: <short description of the tool you need>.")
AGAIN = "\nSearch results:\n{res}\nNow answer ONLY with a JSON list of at most 3 tool names from the tools available now and the search results, most important first."


NOTE_WRITE = ("You keep a memory for an assistant that acts for one user through tools. Below is one finished session. Write a memory note of this session, at most 60 words, "
              "that names the tools the assistant called and says what each was used for, so that it helps the assistant with this user's future requests. Answer with the note only.\nSession request: {req}\nDetails: {params}\nTools the assistant called, in order: {tools}")
NOTE_BLOCK = "Notes from earlier sessions (they may or may not be relevant to this request):\n{notes}\n"
RAW_BLOCK = "Earlier sessions (they may or may not be relevant to this request):\n{sessions}\n"
notes = {}


NAME_RE = {n: re.compile(r"(?<![A-Za-z0-9_])" + re.escape(n) + r"(?![A-Za-z0-9_])") for n in tools}


def seeds_c(u):
    """arm C: the rule of M (frequency among the 10 nearest, one count per note, ties by name) applied to the non-core tool names that appear in the 10 nearest notes"""
    cnt = {}
    for i in u["near"][:10]:
        for n, rx in NAME_RE.items():
            if n not in CORE and notes.get(i) and rx.search(notes[i]):
                cnt[n] = cnt.get(n, 0) + 1
    return [n for n, _ in sorted(cnt.items(), key=lambda kv: (-kv[1], kv[0]))[:3]]


def seeds_of(u, arm):
    if arm in ("M", "X"):
        return u["seeds"].get(arm, [])
    if arm == "C":
        return seeds_c(u)
    return []


def available(u, arm):
    return sorted(set(CORE) | set(seeds_of(u, arm)))


def raw_session(lid):
    L = LEARN[lid]
    return f"- Request: {L['request']} | Details: {L['params']} | Tools called: {', '.join(L['tools']) or '(none recorded)'}"


def prompt1(u, arm):
    p = FRAME.format(avail="\n".join(f"- {n}: {tools[n]}" for n in available(u, arm)), instr=u["instr"])
    if arm == "T":
        ids = [i for i in u["near"][:10] if notes.get(i)]
        if ids:
            p = p.replace("User request:", NOTE_BLOCK.format(notes="\n".join("- " + notes[i] for i in ids)) + "User request:", 1)
    elif arm == "R":
        p = p.replace("User request:", RAW_BLOCK.format(sessions="\n".join(raw_session(i) for i in u["near"][:10])) + "User request:", 1)
    return p


def search(query, exclude, k=3):
    qv = TF.vec(query)
    sc = sorted(((base.cos(qv, v), n) for n, v in TV.items() if n not in exclude), key=lambda x: (-x[0], x[1]))
    return [n for _, n in sc[:k]]


def parse(txt):
    m = re.search(r"\[.*\]", txt or "", re.S)
    try:
        v = json.loads(m.group(0)) if m else []
    except Exception:
        v = []
    return [x for x in v if isinstance(x, str)][:3]


def queries(entries):
    return [e.split(":", 1)[1].strip() if ":" in e else e[6:].strip() for e in entries if e.strip().upper().startswith("SEARCH")][:2]


def prompt2(u, arm, entries):
    av = set(available(u, arm))
    lines = []
    for q in queries(entries):
        for n in search(q, av):
            lines.append(f"- (for '{q}') {n}: {tools[n]}")
    return prompt1(u, arm) + AGAIN.format(res="\n".join(lines) if lines else "(no match)"), lines


def final_valid(u, arm, entries, lines):
    ok = set(available(u, arm)) | {re.search(r"\) (\S+):", l).group(1) for l in lines}
    return [e for e in entries if e in ok]


done = {}
if RES.exists():
    for l in open(RES):
        try:
            r = json.loads(l)
            done[(r["sid"], r["arm"], r["rep"], r["step"])] = r
        except Exception:
            pass
attempts = sum(1 for _ in open(LOG)) if LOG.exists() else 0
tries = {}
client = None
if not args.mock:
    from openai import OpenAI
    key = os.environ.pop("SCADS_API_KEY", "")
    url = os.environ.get("SCADS_BASE_URL", "")
    if not key or not url:
        sys.exit("SCADS_API_KEY or SCADS_BASE_URL is not set; nothing was run")
    client = OpenAI(api_key=key, base_url=url, timeout=300, max_retries=0)
    del key
last, fails = 0.0, 0


def now():
    return datetime.datetime.now(datetime.timezone.utc).replace(tzinfo=None).isoformat() + "Z"


def call(p, key, max_tokens=None):
    """one request; returns (text, usage dict) or None after a failure (logged)"""
    global last, fails, attempts
    if STOP and os.path.exists(STOP):
        print("stop file: stopping cleanly", file=sys.stderr)
        sys.exit(9)
    if attempts >= args.max_requests:
        print("request cap reached", file=sys.stderr)
        sys.exit(3)
    if args.mock:
        crc = zlib.crc32(repr(key).encode())
        txt = json.dumps(["SEARCH: need a tool for this"] if crc % 3 == 0 else ["place_order"])
        return txt, dict(prompt_tokens=len(p) // 4, completion_tokens=7, cached_tokens=0, finish="stop")
    wait = args.min_interval - (time.time() - last)
    if wait > 0:
        time.sleep(wait)
    last = time.time()
    attempts += 1
    with open(LOG, "a") as f:
        f.write(now() + "\n")
    try:
        r = client.chat.completions.create(model=args.model, messages=[{"role": "user", "content": p}], temperature=0, seed=100, max_tokens=max_tokens or args.max_tokens)
        det = getattr(r.usage, "prompt_tokens_details", None)
        ct = getattr(det, "cached_tokens", None) if det else None
        fails = 0
        return (r.choices[0].message.content or ""), dict(prompt_tokens=r.usage.prompt_tokens, completion_tokens=r.usage.completion_tokens, cached_tokens=ct, finish=r.choices[0].finish_reason)
    except Exception as ex:  # noqa: BLE001
        code = getattr(ex, "status_code", None)
        fails += 1
        print(f"request failed: {type(ex).__name__} {code}", file=sys.stderr, flush=True)
        if code in (400, 401, 402, 403) or fails >= 2:
            print("stopping: a fatal code or two failed calls in a row", file=sys.stderr)
            sys.exit(4)
        time.sleep(70 if code == 429 else 30)
        return None


def write(row):
    row["ts"] = now()
    done[(row["sid"], row["arm"], row["rep"], row["step"])] = row
    with open(RES, "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())


reps = [int(x) for x in args.reps.split(",")]
total = 0
need = sorted({i for u in units for i in u["near"][:10]})
if NOTES.exists():
    for l in open(NOTES):
        try:
            r = json.loads(l)
            notes[r["lid"]] = notes.get(r["lid"]) or r["note"].strip()
            tries[r["lid"]] = tries.get(r["lid"], 0) + 1
        except Exception:
            pass
if args.phase in ("both", "write"):
    for lid in need:
        if notes.get(lid) or tries.get(lid, 0) >= 2:
            continue
        L = LEARN[lid]
        got = call(NOTE_WRITE.format(req=L["request"], params=L["params"], tools=", ".join(L["tools"]) or "(none recorded)"), ("note", lid), max_tokens=args.note_max_tokens)
        if got is None:
            continue
        txt, us = got
        row = dict(lid=lid, pid=L["pid"], note=" ".join(txt.split()), **us)
        tries[lid] = tries.get(lid, 0) + 1
        notes[lid] = row["note"]
        with open(NOTES, "a") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            f.flush()
            os.fsync(f.fileno())
    print(f"notes: {sum(1 for i in need if notes.get(i))} of {len(need)} written (empty after two tries: {sum(1 for i in need if not notes.get(i) and tries.get(i, 0) >= 2)})", file=sys.stderr)
if args.phase == "write":
    sys.exit(0)
if args.phase == "both" and any(not notes.get(i) and tries.get(i, 0) < 2 for i in need):
    print("some notes are still missing (failed calls): the read phase starts only when every note is written or has had two tries; exit 5", file=sys.stderr)
    sys.exit(5)
for rep in reps:
    for u in units:
        for arm in args.arms:
            if arm in "MXC" and not seeds_of(u, arm):
                key = (u["sid"], arm, rep, 0)
                if key not in done:
                    write(dict(sid=u["sid"], pid=u["pid"], arm=arm, rep=rep, step=0, reused="N"))
                continue
            k1 = (u["sid"], arm, rep, 1)
            if k1 not in done:
                got = call(prompt1(u, arm), k1)
                if got is None:
                    continue
                txt, us = got
                write(dict(sid=u["sid"], pid=u["pid"], arm=arm, rep=rep, step=1, raw=txt, named=parse(txt), **us))
            r1 = done[k1]
            if queries(r1["named"]) and (u["sid"], arm, rep, 2) not in done:
                p2, lines = prompt2(u, arm, r1["named"])
                got = call(p2, (u["sid"], arm, rep, 2))
                if got is None:
                    continue
                txt, us = got
                write(dict(sid=u["sid"], pid=u["pid"], arm=arm, rep=rep, step=2, raw=txt, named=parse(txt), nsearch=len(lines), **us))
missing = []
for rep in reps:
    for u in units:
        for arm in args.arms:
            if arm in "MXC" and not seeds_of(u, arm):
                continue
            r1 = done.get((u["sid"], arm, rep, 1))
            if r1 is None or (queries(r1["named"]) and (u["sid"], arm, rep, 2) not in done):
                missing.append((u["sid"], arm, rep))
if missing:
    print(f"not finished: {len(missing)} (session, arm, replicate) cells are missing; exit 5", file=sys.stderr)
    sys.exit(5)
print("finished: every cell is in the results file", file=sys.stderr)
