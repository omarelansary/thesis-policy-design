"""D5 helper (DRAFT; AUTH-061): what is left of a cell, and how its last attempt ended. Usage: python3 -I d5_state.py CELL ID... -> prints "KIND COUNT id id ..." where
COUNT is the number of attempt folders that exist (CELL, CELL-r2, CELL-r3, ...) and the ids are those not yet DONE across ALL attempts.
DONE = the task is recorded in an attempt's stats.json with no exception (or the per-task cost stop) AND is scored in that attempt's evaluation.json. A task that was
in flight when a run was killed is not in any stats.json, so it is simply "not done": its partial request rows stay in the trace but the analysis counts rows only of recorded tasks.
KIND describes the LATEST attempt: none (no run yet, or it ended normally), interrupted (the process was killed or stopped without finishing: no "finished" key), stopfile (a clean stop),
infra (the provider or the network failed: errors flagged by the provider, an empty answer, a pair of failed calls that are connection errors, timeouts or 5xx/429, or two tasks that ended by such an error),
key (the key's headroom), other (anything else, including an unreadable record). The runs folder can be overridden with MAIN_RUNS (tests)."""
import glob
import json
import os
import re
import sys

cell, ids = sys.argv[1], sys.argv[2:]
RUNS = os.environ.get("MAIN_RUNS", "design/package-v5/inputs/pilot/local/runs-d5")


def attempts():
    out = []
    for d in glob.glob(f"{RUNS}/{cell}") + glob.glob(f"{RUNS}/{cell}-r[0-9]*"):
        m = re.fullmatch(re.escape(cell) + r"(?:-r(\d+))?", os.path.basename(d))
        if m and os.path.isdir(d):
            out.append((int(m.group(1) or 1), d))
    return sorted(out)


att = attempts()
done = set()
for _, d in att:
    try:
        st = json.load(open(f"{d}/stats.json"))["tasks"]
        ev = set(json.load(open(f"{d}/evaluation.json"))["scored"])      # D5: the scored ids only (no per-task outcome is stored)
    except Exception:  # noqa: BLE001
        continue
    done |= {t for t, r in st.items() if r.get("exception") in (None, "TaskCap") and t in ev}
rem = [i for i in ids if i not in done]
if not att:
    print("none", 0, *rem)
    sys.exit(0)
last = att[-1][1]
try:
    st = json.load(open(f"{last}/stats.json"))
except Exception:  # noqa: BLE001
    print("interrupted", len(att), *rem)      # a run folder without readable stats: it was killed before its first task ended
    sys.exit(0)
try:
    rows = [json.loads(l) for l in open(f"{last}/trace/calls.jsonl")]
except Exception:  # noqa: BLE001
    rows = []
if "finished" not in st:
    kind = "interrupted"
else:
    stopped = st.get("stopped") or ""
    lastrow = rows[-1] if rows else {}
    conn = ("APIConnectionError", "APITimeoutError", "ConnectError", "ReadTimeout", "TimeoutError", "ConnectionError", "RemoteProtocolError")
    err_like = lambda r: r.get("status") == "error" and (r.get("http") in (None, 429, 500, 502, 503, 504) or any(c in str(r.get("error") or "") for c in conn))
    failed = [(t, r) for t, r in st["tasks"].items() if r.get("exception") not in (None, "TaskCap")]
    infra = (("provider cost unusable (0)" in stopped and lastrow.get("finish_reason") == "error")
             or ("usage missing" in stopped and lastrow.get("finish_reason") in ("error", None) and lastrow.get("anomaly") == "usage missing")
             or ("two failed model calls in a row" in stopped and len(rows) >= 2 and all(err_like(r) for r in rows[-2:]))
             or (("two exceptions" in stopped or "two tasks in a row" in stopped) and len(failed) >= 2
                 and all(any(c in str(r.get("exception")) for c in conn + ("NotFoundError", "InternalServerError", "RateLimitError")) for _, r in failed[-2:]) and err_like(lastrow)))
    kind = ("none" if not stopped else "stopfile" if ("stop file" in stopped or "calls reached --max-calls" in stopped) else "key" if "key limit headroom" in stopped else "infra" if infra else "other")
print(kind, len(att), *rem)
