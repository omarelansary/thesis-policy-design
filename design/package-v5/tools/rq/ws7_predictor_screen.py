#!/usr/bin/env python3
"""WS7 (AUTH-082, part 1): predictor-only recall screen on train and dev tasks, where the true required APIs are known. No agent runs.
  python3 -I tools/rq/ws7_predictor_screen.py probe                       # which request parameter turns DeepSeek's reasoning off (a few tiny requests)
  python3 -I tools/rq/ws7_predictor_screen.py screen CANDIDATE [--workers 4]   # one candidate over all scored tasks (resumable; appends to the output file)
  python3 -I tools/rq/ws7_predictor_screen.py score                        # recall / precision / tokens per candidate (offline)
Candidates are defined in CANDIDATES (model + extra body). The prompt is the harness's predictor prompt, byte-identical: policy_exposure.render_predictor_prompt(
build_predictor_messages(instruction, catalogue, train-history-v0)) sent as one user message, temperature 0, seed 100, max_tokens 16384 (tools/v5_policy.py).
Scored tasks: dev (57) + train (90) minus the three demonstration tasks of the predictor prompt. Gold: ground_truth/required_apis.json, non-core.
Reads the key file ~/.e-probe/scads.key (never printed) and sends only to the university route. Output: inputs/rq/ws7/screen/<candidate>.jsonl."""
import concurrent.futures as cf, json, os, pathlib, sys, threading, time, urllib.request, urllib.error

PK = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(PK / "tools/rq"))
import policy_exposure as PE

BASE = "https://llm.scads.ai/v1"
DATA = pathlib.Path.home() / "r3-work/aw-root/data"
OUT = PK / "inputs/rq/ws7/screen"
HIST = PK / "inputs/rq/train-history-v0.json"
DEMOS = ("82e2fac_1", "29caf6f_1", "d0b1f43_1")
CEILING = 1200
DS, GEMMA = "deepseek-ai/DeepSeek-V4.1-Flash", "google/gemma-4-26B-A4B-it"
CANDIDATES = {
    "ds_reason": {"model": DS, "extra": {}},                                   # as run in phase B
    "ds_noreason": {"model": DS, "extra": None},                               # filled from the probe result (probe.json)
    "gemma": {"model": GEMMA, "extra": {}},
}
PROBES = [("none", {}), ("chat_template_kwargs.thinking=false", {"chat_template_kwargs": {"thinking": False}}),
          ("chat_template_kwargs.enable_thinking=false", {"chat_template_kwargs": {"enable_thinking": False}}),
          ("reasoning_effort=none", {"reasoning_effort": "none"}), ("thinking.type=disabled", {"thinking": {"type": "disabled"}}),
          ("reasoning.enabled=false", {"reasoning": {"enabled": False}})]
_lock = threading.Lock()
_count = [0]


def key():
    p = pathlib.Path.home() / ".e-probe/scads.key"
    return p.read_text().strip()


def count_used():
    n = 0
    for f in OUT.glob("*.jsonl"):
        n += sum(1 for _ in open(f))
    pf = OUT / "probe.json"
    if pf.exists():
        n += len(json.load(open(pf)).get("rows", []))
    return n


def post(model, messages, extra, max_tokens=16384, timeout=300):
    with _lock:
        if count_used() + _count[0] >= CEILING:
            raise SystemExit("ceiling reached")
        _count[0] += 1
    body = {"model": model, "messages": messages, "temperature": 0.0, "seed": 100, "max_tokens": max_tokens, **(extra or {})}
    req = urllib.request.Request(BASE + "/chat/completions", data=json.dumps(body).encode(), headers={"Authorization": "Bearer " + key(), "Content-Type": "application/json"})
    t0 = time.time()
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                d = json.load(r)
            break
        except urllib.error.HTTPError as e:
            msg = e.read().decode(errors="replace")[:300]
            if e.code == 429 and attempt < 2:
                time.sleep(120)
                continue
            return {"error": e.code, "msg": msg, "latency_s": round(time.time() - t0, 2)}
        except Exception as e:  # noqa: BLE001
            if attempt < 2:
                time.sleep(20)
                continue
            return {"error": type(e).__name__, "latency_s": round(time.time() - t0, 2)}
    u = d.get("usage") or {}
    m = (d.get("choices") or [{}])[0].get("message") or {}
    return {"content": m.get("content") or "", "reasoning_chars": len(str(m.get("reasoning_content") or m.get("reasoning") or "")),
            "prompt": u.get("prompt_tokens"), "cached": (u.get("prompt_tokens_details") or {}).get("cached_tokens"),
            "completion": u.get("completion_tokens"), "reasoning": (u.get("completion_tokens_details") or {}).get("reasoning_tokens"),
            "finish": (d.get("choices") or [{}])[0].get("finish_reason"), "latency_s": round(time.time() - t0, 2)}


def catalogue():
    cat = []
    for f in sorted((DATA / "api_docs/function_calling").glob("*.json")):
        if f.stem == "api_docs":
            continue
        cat += json.load(open(f))
    return cat


def tasks():
    ids = []
    for s in ("dev", "train"):
        ids += [l.strip() for l in open(DATA / f"datasets/{s}.txt") if l.strip()]
    return [t for t in ids if t not in DEMOS]


def prompt_for(t, cat, hist):
    ins = json.load(open(DATA / f"tasks/{t}/specs.json"))["instruction"]
    return PE.render_predictor_prompt(PE.build_predictor_messages(ins, cat, hist))


def gold(t):
    return {a.replace(".", "__") for a in json.load(open(DATA / f"tasks/{t}/ground_truth/required_apis.json"))} - {n for n in [] if n}


def probe():
    OUT.mkdir(parents=True, exist_ok=True)
    cat, hist = catalogue(), json.load(open(HIST))
    p = prompt_for(tasks()[0], cat, hist)
    rows = []
    for name, extra in PROBES:
        r = post(DS, [{"role": "user", "content": p}], extra)
        r.pop("content", None)
        rows.append({"probe": name, "extra": extra, **r})
        print(json.dumps(rows[-1]))
    json.dump({"task": tasks()[0], "rows": rows}, open(OUT / "probe.json", "w"), indent=1)


def screen(cand, workers):
    OUT.mkdir(parents=True, exist_ok=True)
    c = dict(CANDIDATES[cand])
    if c["extra"] is None:
        pr = json.load(open(OUT / "probe.json"))["rows"]
        ok = [r for r in pr if r["probe"] != "none" and not r.get("error") and (r.get("reasoning") or 0) == 0 and r.get("reasoning_chars", 0) == 0]
        if not ok:
            raise SystemExit("no probe turned reasoning off; ds_noreason cannot be screened")
        c["extra"] = ok[0]["extra"]
    of = OUT / f"{cand}.jsonl"
    done = {json.loads(l)["task"] for l in open(of)} if of.exists() else set()
    cat, hist = catalogue(), json.load(open(HIST))
    todo = [t for t in tasks() if t not in done]

    def one(t):
        r = post(c["model"], [{"role": "user", "content": prompt_for(t, cat, hist)}], c["extra"])
        pred = PE.parse_predictor_output(r.get("content", ""), cat) if not r.get("error") else []
        rec = {"task": t, "candidate": cand, "model": c["model"], "extra": c["extra"], "pred": pred, **{k: v for k, v in r.items() if k != "content"}, "content_head": r.get("content", "")[:400]}
        with _lock:
            with open(of, "a") as f:
                f.write(json.dumps(rec) + "\n")
        return rec

    with cf.ThreadPoolExecutor(workers) as ex:
        for i, rec in enumerate(ex.map(one, todo), 1):
            if i % 20 == 0:
                print(cand, i, "/", len(todo), flush=True)
    print(cand, "done", len(todo))


def score():
    out = {}
    W, R = 4.0, 0.08
    for f in sorted(OUT.glob("*.jsonl")):
        recs = [json.loads(l) for l in open(f)]
        hit = tot = fp = full = n = err = 0
        bill = []
        for r in recs:
            if r.get("error"):
                err += 1
                continue
            g = {x for x in gold(r["task"]) if not PE.is_core(x)}
            p = {x for x in r["pred"] if not PE.is_core(x)}
            if not g:
                continue
            n += 1; hit += len(g & p); tot += len(g); fp += len(p - g); full += g <= p
            pt, ca, co = r.get("prompt") or 0, r.get("cached") or 0, r.get("completion") or 0
            bill.append((pt - ca) + R * ca + W * co)
        out[f.stem] = {"n": n, "errors": err, "recall": round(hit / tot, 3) if tot else None, "full_recall_share": round(full / n, 3) if n else None,
                       "mean_predicted_noncore": round((hit + fp) / n, 2) if n else None, "precision": round(hit / (hit + fp), 3) if hit + fp else None,
                       "mean_bill_units": round(sum(bill) / len(bill)) if bill else None,
                       "mean_completion": round(sum(r.get("completion") or 0 for r in recs if not r.get("error")) / max(1, len(recs) - err)),
                       "mean_reasoning": round(sum(r.get("reasoning") or 0 for r in recs if not r.get("error")) / max(1, len(recs) - err))}
    json.dump(out, open(OUT / "score.json", "w"), indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "probe":
        probe()
    elif a[0] == "screen":
        screen(a[1], int(a[a.index("--workers") + 1]) if "--workers" in a else 4)
    elif a[0] == "score":
        score()
