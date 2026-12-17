"""Pilot P, L2 (INT-T-156, "save the data even if we will not use it now"): the post-run lookup of OpenRouter's own record of every generation.
For every generation id in a run's trace/calls.jsonl (field `gen`, successful requests), fetch OpenRouter's per-request record (GET <base>/generation?id=...)
and store the response VERBATIM beside the run in trace/generations.jsonl. A lookup is not a model request and costs nothing, but it IS a network call: it
belongs to the live phase. THIS TOOL IS NOT RUN IN THE BUILD (AUTH-082 allows no network call); it is built and tested offline with a fake fetcher.
- fetch_run(run_dir, fetch, ...): `fetch(gen_id) -> (http_status, parsed_json_or_None)`. Resumes: ids already stored as ok are skipped. A 404 is retried
  (the record can appear a little after the response); other errors are stored as errors and the lookup goes on. Nothing is ever deleted or rewritten.
- The key is read from the environment variable named by --key-env, used only in the request header, and never printed or stored.
- CLI: needs --go-file (the lead's record of the human's written go; same gate as --credit: an AUTH row newer than AUTH-083), refuses mock run folders
  (their generation ids are fake) and does the network call only through the default fetcher.
The lookup's fields are NOT assumed here: the response is stored whole, so a later analysis can compare OpenRouter's own token counts and cost with the
logged usage (calls.jsonl `usage`, L1) and with the ledger.
"""
import datetime
import json
import os
import sys
import time

sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

OUT_NAME = "generations.jsonl"
RETRY_STATUS = (404,)


def utc():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def gen_ids(run_dir):
    """[(task, request index in the task, gen id)] of the successful requests with a generation id, in file order."""
    out, n = [], {}
    with open(os.path.join(run_dir, "trace", "calls.jsonl")) as f:
        for line in f:
            if not line.strip():
                continue
            c = json.loads(line)
            n[c["task"]] = n.get(c["task"], 0) + 1
            if c.get("status") == "ok" and c.get("gen"):
                out.append((c["task"], n[c["task"]], c["gen"]))
    return out


def stored(path):
    """{gen id: record} of what is already stored (the last record of an id wins)."""
    got = {}
    if os.path.exists(path):
        with open(path) as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    got[r["gen"]] = r
    return got


def fetch_run(run_dir, fetch, out_path=None, retries=3, wait=2.0, sleeper=time.sleep, log=print):
    out_path = out_path or os.path.join(run_dir, "trace", OUT_NAME)
    done = stored(out_path)
    todo = [x for x in gen_ids(run_dir) if not (x[2] in done and done[x[2]].get("ok"))]
    n_ok = n_err = 0
    with open(out_path, "a") as f:
        for task, i, gid in todo:
            status, body, err = None, None, None
            for attempt in range(retries + 1):
                try:
                    status, body = fetch(gid)
                    err = None
                except Exception as e:  # noqa: BLE001
                    status, body, err = None, None, type(e).__name__
                if err is None and status not in RETRY_STATUS:
                    break
                if attempt < retries:
                    sleeper(wait * (attempt + 1))
            ok = err is None and status == 200 and body is not None
            f.write(json.dumps({"gen": gid, "task": task, "n": i, "ok": ok, "http": status, "error": err, "fetched_utc": utc(), "response": body}) + "\n")
            f.flush()
            n_ok += ok
            n_err += (not ok)
    log(f"generation lookup: {len(todo)} requested ({n_ok} ok, {n_err} not), {len(gen_ids(run_dir)) - len(todo)} already stored; file {out_path}")
    return {"requested": len(todo), "ok": n_ok, "not_ok": n_err, "total_ids": len(gen_ids(run_dir))}


def default_fetcher(base, key):
    import urllib.error
    import urllib.parse
    import urllib.request

    def fetch(gid):
        req = urllib.request.Request(base.rstrip("/") + "/generation?" + urllib.parse.urlencode({"id": gid}), headers={"Authorization": "Bearer " + key})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                return r.status, json.load(r)
        except urllib.error.HTTPError as e:
            # INT-T-157 / audit CP3: keep the error body and the response headers (a 404 that says "not yet", a rate-limit notice, ...), never the request headers
            try:
                text = e.read().decode("utf-8", "replace")[:4000]
            except Exception:  # noqa: BLE001
                text = None
            hdr = {str(k).lower(): str(v)[:300] for k, v in dict(e.headers or {}).items() if str(k).lower() not in ("set-cookie", "authorization")}
            return e.code, {"error_body": text, "error_headers": hdr}
    return fetch


if __name__ == "__main__":
    import argparse
    import mp_go as MPG
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--run-dir", default=None, help="one run directory")
    ap.add_argument("--runs-root", default=None, help="every non-mock run directory under this folder (after a session of runs)")
    ap.add_argument("--go-file", required=True)
    ap.add_argument("--key-env", default="OPENROUTER_API_KEY")
    ap.add_argument("--base", default="https://openrouter.ai/api/v1")
    ap.add_argument("--retries", type=int, default=3)
    a = ap.parse_args()
    if bool(a.run_dir) == bool(a.runs_root):
        sys.exit("give exactly one of --run-dir and --runs-root; nothing was fetched")
    dirs = [a.run_dir] if a.run_dir else sorted(os.path.join(a.runs_root, n) for n in os.listdir(a.runs_root) if os.path.exists(os.path.join(a.runs_root, n, "trace", "calls.jsonl")))
    for d in dirs:
        with open(os.path.join(d, "stats.json")) as f:
            meta = json.load(f).get("meta") or {}
        if meta.get("mock"):
            sys.exit(f"REFUSED: {os.path.basename(d)} is a mock run folder and has no real generation ids; nothing was fetched")
    ws = os.path.abspath(__file__)
    for _ in range(5):                                   # mp -> tools -> package-v5 -> design -> the workspace root
        ws = os.path.dirname(ws)
    try:
        with open(a.go_file) as f:
            go = json.load(f)
        with open(os.path.join(ws, "ops", "AUTHORIZATIONS.md")) as f:
            table = f.read()
    except Exception as e:  # noqa: BLE001
        sys.exit(f"REFUSED: the go file or the authorization table cannot be read ({type(e).__name__}); nothing was fetched")
    bad = MPG.check_go(go, helper=True, auth_table=table)
    if bad:
        sys.exit("REFUSED by the live gate: " + ", ".join(bad) + "; nothing was fetched")
    key = os.environ.get(a.key_env)
    if not key:
        sys.exit(f"REFUSED: ${a.key_env} is not set; nothing was fetched")
    fetcher = default_fetcher(a.base, key)
    for d in dirs:
        fetch_run(d, fetcher, retries=a.retries)
