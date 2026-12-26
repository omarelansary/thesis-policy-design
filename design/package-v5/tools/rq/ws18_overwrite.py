"""INT-T-226: (a) a text is replaced although the run never read it: update_draft / update_note / update_file and similar with a body or content, on an item whose content no earlier result showed; (b) cards: supervisor's list has no ids. Version 3 on 279 tasks (WS14, WS15). Solved against failed, same task where possible. Offline."""
import collections, glob, json, re, sys
sys.path.insert(0, "/home/omar/Documents/thesis-policy-design/design/package-v5/tools/rq"); import ws18_faults as W
B = "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/pilot/local/"; T = collections.defaultdict(collections.Counter); EX = collections.defaultdict(list)
for f in sorted(glob.glob(B + "runs-ws1[45]/*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")) + sorted(glob.glob(B + "runs-ws18/*/experiments/outputs/*/tasks/*/logs/lm_calls.jsonl")):
    a = re.search(r"m[34]_rabk", f)
    if not a: continue
    last = None
    for l in open(f):
        if "Real Task Instruction" in l and '"tools"' in l: last = l
    if not last: continue
    ms = json.loads(last)["input"]["messages"]; i = max(i for i, q in enumerate(ms) if "Real Task Instruction" in str(q.get("content"))); w = f.split("/runs-")[1][:4]; m = f.split("/runs-")[1].split("/")[1][2:4]; t = f.split("/tasks/")[1].split("/")[0]
    try: ok = json.load(open(f.split("/experiments/")[0] + "/evaluation.json"))["individual"][t]["success"]
    except (OSError, KeyError): continue
    res = {q.get("tool_call_id"): str(q["content"]) for q in ms[i:] if q["role"] == "tool"}; seen = ""; hit = card = False; n_ = 0
    for q in ms[i:]:
        for c in q.get("tool_calls") or []:
            n, b = W.inner(c)[:2]; r = res.get(c["id"], ""); s = n.split("__")[-1]
            if re.match(r"update_", s) and isinstance(b, dict):
                txt = next((b[k] for k in ("body", "content", "text", "message") if isinstance(b.get(k), str)), None); idk = next((v for k, v in b.items() if k.endswith("_id")), None)
                if txt is not None and not r.startswith(("Execution", "Not run")):
                    n_ += 1; known = re.search(rf'"(draft|note|text_message|task|comment|review)_id": ?{idk}\b[^{{}}]*"(body|content|text|message|description)"', seen)
                    if not known: hit = True
            card |= "card_number already exists" in r or "card_name already exists" in r
            seen += " " + r
    k = (m, a[0], "WS18" if w == "ws18" else "279"); T[k]["runs"] += 1; T[k]["update a text"] += n_ > 0
    if hit: T[k]["text replaced unread, " + ("solved" if ok else "failed")] += 1; EX[k].append(t)
    if card: T[k]["card added that existed, " + ("solved" if ok else "failed")] += 1
for k in sorted(T): print(*k, dict(T[k]), sorted(EX[k])[:9])
