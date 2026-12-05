"""D6 round 3c: shared helpers for the FreeInference (slim JSONL) analyses under the PER-PROVIDER null treatment of the lead's null-semantics review (D6-REVIEW-NULL-CACHE-SEMANTICS-2026-12-05). stdlib only; aggregates only.
Null provider cached count policies (ca is None):
  zero    : null counts as 0 cached (R3-R1 convention; all of the prompt is fresh)
  excl    : the request is dropped from numerators and denominators
  prov    : provider A, B, C: null = 0; provider E: null = 0 except in the weeks starting 2026-06-28 and 2026-07-05 (dropped); providers D, F, G, H, I, J, K (and any other): dropped
  prov_hi : as prov, but a dropped null gets the warm upper bound min(previous prompt, prompt) if the idle gap is under 300 s (else 0); with 'zero' this brackets the cached share of the undecided rows
The imputed variant of round 3b is retired (it imputes from survivors).
Provider letters are as in the data and are never named. Bill proxy: cached c* = min(ca, p) at R, the rest of the prompt at W, completion x5."""
import sys

sys.path.insert(0, "design/package-v5/tools")
from d6r3b_fi_common import R, W, GAPB, gap_bin, sessions, dtok, boot_ratio, fmt  # noqa: F401

BAD_E_WEEKS = ("2026-06-28", "2026-07-05")
POLICIES = ("zero", "excl", "prov", "prov_hi")


def eff_ca(q, prev, week, policy):
    """cached count to use for request q, or None if the request is dropped under the policy"""
    ca = q["ca"]
    if ca is not None:
        return min(ca, q["p"])
    if policy == "zero":
        return 0
    if policy == "excl":
        return None
    prov = q["prov"]
    zero_ok = prov in ("A", "B", "C") or (prov == "E" and not any(week.startswith(w) for w in BAD_E_WEEKS))
    if zero_ok:
        return 0
    if policy == "prov":
        return None
    # prov_hi: warm upper bound
    if prev is not None and prev["p"] is not None and q["s"] and prev["e"] and 0 <= (q["s"] - prev["e"]) / 1000.0 < 300:
        return min(prev["p"], q["p"])
    return 0


def walk(s, policy):
    """yield (i, q, prev, gap_seconds_or_None, ca_eff or None) for requests with a non-null prompt count; prev is the previous request of the record (null or not)"""
    prev = None
    for i, q in enumerate(s["reqs"]):
        if q["p"] is None:
            prev = q
            continue
        gap = None
        if prev is not None and q["s"] and prev["e"]:
            gap = max(0.0, (q["s"] - prev["e"]) / 1000.0)
        yield i, q, prev, gap, eff_ca(q, prev, s["week"], policy)
        prev = q


def bill_of(q, ca):
    p = q["p"]
    return ca * R + (p - ca) * W + 5 * (q["c"] or 0)
