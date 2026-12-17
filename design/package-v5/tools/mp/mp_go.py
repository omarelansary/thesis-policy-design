"""Pilot P: the live gate of the harness copy (AUTH-082 allows building only; a live run needs the human's written go and a NEW AUTH row).
`check_go(go, **run)` returns the list of problems with a go file; an empty list admits the run. The go file is written by the lead from the human's
written go; it is not a record of authorisation by itself (the AUTH row is). AUTH-082 (build) and AUTH-083 (records) never admit a live run."""
import datetime
import math
import re
import sys

sys.dont_write_bytecode = True
NOT_A_GO = {"AUTH-082", "AUTH-083"}
HARD_CAP_MAX = 35.0       # INT-T-157 (2026-12-17): the human raised the hard cap; the report level is report-only


def check_go(go, *, arm=None, model=None, provider=None, base=None, hard_cap=None, task_file_sha256=None, seed_plan_sha256=None, seeded=False,
             today=None, helper=False, auth_table=None, m=None, block_mode=None, price=None, max_requests_total=None, harness_sha256=None):
    """helper=True (--init-ledger, --credit, --funds): only the human's authorisation fields are checked, not the run's own arguments.
    `auth_table` is the text of ops/AUTHORIZATIONS.md: the go's AUTH row must exist there and be newer than AUTH-083 (audit S3)."""
    p = []
    if not isinstance(go, dict):
        return ["the go file is not a JSON object"]
    today = today or datetime.date.today().isoformat()
    if go.get("phase") is not True:
        p.append("phase")
    a = str(go.get("auth", ""))
    if not re.fullmatch(r"AUTH-\d{3}", a):
        p.append("auth")
    elif a in NOT_A_GO or int(a[5:]) <= 83:
        p.append(f"{a} is the build or record row or older and never admits a live run (the row must be newer than AUTH-083)")
    elif auth_table is not None and not re.search(rf"^\| {a} \|", auth_table, re.M):
        p.append(f"{a} is not a row of ops/AUTHORIZATIONS.md")
    sc, hc = go.get("report_at"), go.get("hard_cap")
    caps_ok = all(isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v) and v > 0 for v in (sc, hc)) and hc <= HARD_CAP_MAX and sc <= hc
    if not caps_ok:
        p.append(f"caps (0 < report_at <= hard_cap <= {HARD_CAP_MAX:g})")
    if str(go.get("expires", "")) < today:
        p.append("expired")
    if helper:
        return p
    if go.get("model") != model:
        p.append("model")
    if go.get("provider") != provider:
        p.append("provider")
    if str(go.get("base_url", "")).rstrip("/") != str(base).rstrip("/"):
        p.append("base_url")
    if arm not in (go.get("arms") or []):
        p.append("arm")
    if caps_ok and hard_cap > hc:
        p.append("hard cap above the go file's hard cap")
    tf = go.get("task_file_sha256")
    tfs = [str(x).lower() for x in (tf if isinstance(tf, list) else [tf])]
    if str(task_file_sha256).lower() not in tfs:
        p.append("task_file_sha256")
    if seeded:
        sp = go.get("seed_plan_sha256")        # one hash or a list: the plans exist only after the shared A1 run, so the lead adds them then
        sps = [str(x).lower() for x in (sp if isinstance(sp, list) else [sp])]
        if str(seed_plan_sha256).lower() not in sps:
            p.append("seed_plan_sha256")
        if go.get("m") != m:
            p.append("m (the pre-registered seed cap)")
        if go.get("block_mode") != block_mode:
            p.append("block_mode")
    if go.get("price") != price or not price:
        p.append("price")
    rq = go.get("max_requests_total")
    if not (isinstance(rq, int) and not isinstance(rq, bool) and rq >= 0) or rq != max_requests_total:
        p.append("max_requests_total (0 = no request counter, the default; equal to --max-requests-total)")
    if str(go.get("harness_sha256", "")).lower() != str(harness_sha256).lower():
        p.append("harness_sha256")
    return p
