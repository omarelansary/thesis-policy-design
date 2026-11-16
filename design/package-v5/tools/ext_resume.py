"""Helper for ext_plan.sh and main_plan.sh. Usage: python3 -I ext_resume.py TAG ID...  ->  prints "KIND id id ..." (ids not yet completed in the run TAG).
KIND: none (no stop), infra (a provider-side error: finish_reason "error" with cost 0 or no usage after good requests), key (key limit headroom), other (anything else,
including a run record that cannot be read). The runs folder can be overridden with MAIN_RUNS (tests)."""
import json
import os
import sys

tag, ids = sys.argv[1], sys.argv[2:]
R = os.path.join(os.environ.get("MAIN_RUNS", "design/package-v5/inputs/pilot/local/runs"), tag)
try:
    st = json.load(open(f"{R}/stats.json"))
    rows = [json.loads(l) for l in open(f"{R}/trace/calls.jsonl")]
except Exception:  # noqa: BLE001
    print("other", *ids)
    sys.exit(0)
stopped = st.get("stopped") or ""
done = {t for t, r in st["tasks"].items() if r.get("exception") in (None, "TaskCap")}
last = rows[-1] if rows else {}
# infra = a provider-side failure of ONE request: an answer flagged finish_reason "error" with cost 0 or no usage, an empty answer (no usage, no finish reason) after a long wait, or two server errors (HTTP 500, 502, 503, 504) in a row
infra = (("provider cost unusable (0)" in stopped and last.get("finish_reason") == "error")
         or ("usage missing" in stopped and last.get("finish_reason") in ("error", None) and last.get("anomaly") == "usage missing")
         or ("two failed model calls in a row" in stopped and len(rows) >= 2 and all(r.get("status") == "error" and r.get("http") in (500, 502, 503, 504) for r in rows[-2:])))
kind = "none" if not stopped else "key" if "key limit headroom" in stopped else "infra" if infra else "other"
print(kind, *[i for i in ids if i not in done])
