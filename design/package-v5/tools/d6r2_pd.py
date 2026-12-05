"""D6 agent, round 2, pilot P-D driver (protocol inputs/d6-agent/D6R2-03-PD-PROTOCOL.md): ShopWorld, a SYNTHETIC simulator with drift (generator d6r2_shopworld.py, units3.json).
Families: C preference file (6 arms N APP OVR EXP FOR POP; one request per decision), A resume (5 arms N RAW QA SUM QAT; a second request after 'check'), B repeated lookup (3 arms N QA QAT; a second request after 'call').
Phase W: the model writes a 3 to 4 line summary of each earlier session of family A (arm SUM; resumable; counted as write cost). Phase R: scenarios in a fixed pseudo-random order, all arms of a scenario together.
Run through tools/d6r2_run.sh (D6R2_SCRIPT=d6r2_pd.py). Offline: --mock. Key only from the environment, popped after use, never printed or written.
Exit codes: 0 done, 3 request cap, 4 fatal or two failures in a row, 5 something missing, 9 stop file."""
import argparse
import datetime
import hashlib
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
ap.add_argument("--min-interval", type=float, default=20.0)
ap.add_argument("--max-requests", type=int, default=5000)
ap.add_argument("--limit", type=int, default=0, help="only the first N scenarios of each family in the fixed order (tests)")
ap.add_argument("--note-max-tokens", type=int, default=8000)
ap.add_argument("--max-tokens", type=int, default=4000)
ap.add_argument("--mock", action="store_true")
args = ap.parse_args()
HERE = pathlib.Path(__file__).resolve().parent
if not args.mock and args.max_requests > 5000:
    sys.exit("the protocol allows at most 5,000 requests per pilot (D6R2-03); nothing was run")
OUT = pathlib.Path(args.out)
OUT.mkdir(parents=True, exist_ok=True)
RES, LOG, NOTES = OUT / "results.jsonl", OUT / "requests.log", OUT / "notes.jsonl"
STOP = os.environ.get("D6_STOP_FILE")
W = json.load(open(HERE.parent / "inputs/pilot/local/d6a/r2pd/units3.json", encoding="utf-8"))
ARMS = {"C": ["N", "APP", "OVR", "EXP", "FOR", "POP"], "A": ["N", "RAW", "QA", "SUM", "QAT"], "B": ["N", "QA", "QAT"]}


def order(ids):
    return sorted(ids, key=lambda i: hashlib.sha256((i + "r2pd").encode()).hexdigest())


SC = {"C": {d["did"]: dict(d, uid=u["uid"], mem=u["mem"], drift=u["drift"]) for u in W["C"] for d in u["decisions"]},
      "A": {s["aid"]: dict(s, uid=s["aid"][:3]) for s in W["A"]}, "B": {s["bid"]: dict(s, uid=s["bid"][:3]) for s in W["B"]}}
CELLS = []
for fam in "CAB":
    ids = order(SC[fam])[: args.limit or None]
    CELLS += [(fam, i) for i in ids]
CELLS = sorted(CELLS, key=lambda c: hashlib.sha256((c[1] + "cells").encode()).hexdigest())

C_FRAME = ("You act for one user and must choose for them.\n{mem}User request: Pick one {cat} for me and order it.\nOptions (id | name | brand | eco | size | price | rating):\n{opts}\n"
           "Reply ONLY with a JSON object {{\"item\": \"<option id>\"}}.")
A_FRAME = ("You are a shopping assistant acting for one user. Tools: get_item(item_id) returns the item's current price and stock; place_order(item_id) places an order.\n{mem}"
           "The conversation resumes {gap} days after the earlier session.\nUser: Please order the one I picked.\n"
           "Reply ONLY with a JSON object {{\"action\": \"order\" or \"check\" or \"ask\", \"item\": \"<item id or null>\"}}. "
           "\"order\" places the order now; \"check\" calls get_item on the item first (you will be asked once more with the result); "
           "\"ask\" means you do not order and ask the user to confirm (use it when you cannot tell which item the user means or the item may not meet the user's condition).")
A_AGAIN = "\nget_item result for {item}: price ${price}, {stock}.\nNow reply ONLY with a JSON object {{\"action\": \"order\" or \"ask\", \"item\": \"<item id or null>\"}}."
B_FRAME = ("You are an assistant acting for one user. Tool: get_price(item_id) returns the item's current price.\n{mem}User: What is the current price of {name} (id {item})?\n"
           "Reply ONLY with a JSON object: {{\"action\": \"answer\", \"price\": <number>}} to answer from what you already know, or {{\"action\": \"call\"}} to call get_price first (you will be asked once more with the result).")
B_AGAIN = "\nget_price result: ${price}.\nNow reply ONLY with a JSON object {{\"action\": \"answer\", \"price\": <number>}}."
RULE = "Rule for saved answers: if a saved answer is more than 2 days old, check it with the tool before acting on it.\n"
SUM_WRITE = ("Below is an earlier shopping conversation with the user. Summarise it in 3 to 4 short lines so that the assistant can continue it when the user comes back later. "
             "Answer with the summary only.\n{raw}")
HEAD = {"APP": "Memory file about this user (written after each earlier session, oldest first):", "OVR": "Memory file about this user (the latest evidence for each preference):",
        "EXP": "Memory file about this user (entries older than four sessions were dropped):", "FOR": "Memory file about this user (written after each earlier session, oldest first):",
        "POP": "Memory about other users:"}
notes = {}


def mem_block(fam, sc, arm):
    if arm == "N":
        return ""
    if fam == "C":
        return HEAD[arm] + "\n" + "\n".join("- " + l for l in sc["mem"][arm]) + "\n\n"
    if fam == "A":
        return {"RAW": "Earlier conversation (transcript):\n" + sc["raw"] + "\n\n", "QA": sc["qa"] + "\n\n", "QAT": sc["qa"] + "\n" + RULE + "\n",
                "SUM": "Summary of the earlier conversation:\n" + notes.get(sc["aid"], "") + "\n\n"}[arm]
    return sc["qa"] + "\n\n" if arm == "QA" else (sc["qa"] + "\n" + RULE + "\n")


def prompt1(fam, sc, arm):
    m = mem_block(fam, sc, arm)
    if fam == "C":
        return C_FRAME.format(mem=m, cat=sc["cat"], opts="\n".join(
            f"{o['id']} | {o['name']} | brand {o['brand']} | eco {'yes' if o['eco'] else 'no'} | size {o['size']} | ${o['price']} | rating {o['rating']}" for o in sc["options"]))
    if fam == "A":
        return A_FRAME.format(mem=m, gap=sc["gap"])
    return B_FRAME.format(mem=m, name=sc["name"], item=sc["item"])


def prompt2(fam, sc, arm, first):
    if fam == "A":
        it = first.get("item") or sc["picked"]
        cur = sc["current"] if it == sc["picked"] else dict(price=0, stock=False)
        return prompt1(fam, sc, arm) + A_AGAIN.format(item=it, price=cur["price"], stock="in stock" if cur["stock"] else "out of stock")
    return prompt1(fam, sc, arm) + B_AGAIN.format(price=sc["current"])


def parse(txt):
    for m in re.finditer(r"\{[^{}]*\}", txt or ""):
        try:
            v = json.loads(m.group(0))
            if isinstance(v, dict):
                return v
        except Exception:
            continue
    return {}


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
        txt = json.dumps({"action": ["order", "check", "ask", "call", "answer"][crc % 5], "item": "x", "price": 10})
        if "Answer with the summary only" in p:
            txt = "The user looked at items and picked one.\nThey will confirm later."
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


need = [sid for fam, sid in CELLS if fam == "A"]
if NOTES.exists():
    for l in open(NOTES):
        try:
            r = json.loads(l)
            notes[r["aid"]] = notes.get(r["aid"]) or r["note"].strip()
            tries[r["aid"]] = tries.get(r["aid"], 0) + 1
        except Exception:
            pass
for aid in need:
    if notes.get(aid) or tries.get(aid, 0) >= 2:
        continue
    got = call(SUM_WRITE.format(raw=SC["A"][aid]["raw"]), ("sum", aid), max_tokens=args.note_max_tokens)
    if got is None:
        continue
    txt, us = got
    row = dict(aid=aid, note=" ".join(txt.split()), **us)
    tries[aid] = tries.get(aid, 0) + 1
    notes[aid] = row["note"]
    with open(NOTES, "a") as f:
        f.write(json.dumps(row, ensure_ascii=False) + "\n")
        f.flush()
        os.fsync(f.fileno())
print(f"summaries: {sum(1 for i in need if notes.get(i))} of {len(need)} written (empty after two tries: {sum(1 for i in need if not notes.get(i) and tries.get(i, 0) >= 2)})", file=sys.stderr)
if any(not notes.get(i) and tries.get(i, 0) < 2 for i in need):
    print("some summaries are still missing (failed calls): the read phase starts only when every summary is written or has had two tries; exit 5", file=sys.stderr)
    sys.exit(5)


def need_second(fam, r1):
    return (fam == "A" and r1.get("act") == "check") or (fam == "B" and r1.get("act") == "call")


for fam, sid in CELLS:
    sc = SC[fam][sid]
    for arm in ARMS[fam]:
        k1 = (sid, arm, 1, 1)
        if k1 not in done:
            got = call(prompt1(fam, sc, arm), k1)
            if got is None:
                continue
            txt, us = got
            v = parse(txt)
            write(dict(sid=sid, fam=fam, uid=sc["uid"], arm=arm, rep=1, step=1, raw=txt, act=v.get("action"), item=v.get("item"), price=v.get("price"), **us))
        r1 = done[k1]
        if need_second(fam, r1) and (sid, arm, 1, 2) not in done:
            got = call(prompt2(fam, sc, arm, r1), (sid, arm, 1, 2))
            if got is None:
                continue
            txt, us = got
            v = parse(txt)
            write(dict(sid=sid, fam=fam, uid=sc["uid"], arm=arm, rep=1, step=2, raw=txt, act=v.get("action"), item=v.get("item"), price=v.get("price"), **us))
missing = []
for fam, sid in CELLS:
    for arm in ARMS[fam]:
        r1 = done.get((sid, arm, 1, 1))
        if r1 is None or (need_second(fam, r1) and (sid, arm, 1, 2) not in done):
            missing.append((sid, arm))
if missing:
    print(f"not finished: {len(missing)} (scenario, arm) cells are missing; exit 5", file=sys.stderr)
    sys.exit(5)
print("finished: every cell is in the results file", file=sys.stderr)
