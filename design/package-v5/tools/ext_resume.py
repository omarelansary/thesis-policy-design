"""Helper for ext_plan.sh. Usage: python3 -I ext_resume.py TAG ID...  ->  prints "KIND id id ..." (ids not yet completed in the run TAG).
KIND: none (no stop), infra (a provider-side error: finish_reason "error" with cost 0 or no usage after good requests), key (key limit headroom), other (anything else)."""
import json
import sys

tag, ids = sys.argv[1], sys.argv[2:]
R = f"design/package-v5/inputs/pilot/local/runs/{tag}"
st = json.load(open(f"{R}/stats.json"))
stopped = st.get("stopped") or ""
done = {t for t, r in st["tasks"].items() if r.get("exception") in (None, "TaskCap")}
rows = [json.loads(l) for l in open(f"{R}/trace/calls.jsonl")]
kind = "none" if not stopped else "key" if "key limit headroom" in stopped else \
    "infra" if (("provider cost unusable (0)" in stopped or "usage missing" in stopped) and rows and rows[-1].get("finish_reason") == "error") else "other"
print(kind, *[i for i in ids if i not in done])
