---
type: "intake-text"
id: "INT-T-105"
authorization: "AUTH-070 amendment 1"
supplied_by: "human (user), typed message of 2026-12-05 in the lead session, answering the lead's request to install a parquet reader"
supplied_utc: "2026-12-05 (time of day not recorded)"
form: "message"
stated_nature: "Approval to install DuckDB (and, when technically justified, other lightweight research and data-analysis dependencies) in isolated Python environments inside the Git-ignored swechat folder, with resource limits and a record of versions; no system-wide changes, no sudo, no credentials exposed, no sensitive dataset content uploaded; the audit goes on and reports before any round-3 charter."
caveats: "Read by the lead as limited to isolated virtual environments inside `design/package-v5/inputs/pilot/local/swechat/` (or another Git-ignored `local/` folder), package installs from the public package index only, versions pinned and recorded in the manifest; it does not widen AUTH-070 (no experiment, no API request, no round 3, no push) and does not allow any install outside an isolated environment."
body_sha256: "4ce24d2a82e062ef31d578e8954f05da2726b19b157cb7e00d9170ca4b967d45"
---
<<<BEGIN-VERBATIM
Approved. Install DuckDB in an isolated Python environment inside the Git-ignored swechat directory and proceed.

I also authorize you to independently install additional lightweight research and data-analysis dependencies within isolated environments when technically justified. You do not need to interrupt me for routine, reversible technical decisions.

Maintain reasonable memory, CPU and disk usage. Configure temporary storage and resource limits appropriately to avoid exhausting system resources.

Record installed dependencies and versions for reproducibility. Do not make system-wide modifications, use sudo, expose credentials, or upload sensitive dataset content.

Your proposed profiling approach is acceptable, but treat it as a starting point rather than an exhaustive checklist. Independently investigate additional dimensions that could materially affect the dataset's scientific suitability for our research.

Proceed with the audit and report your evidence, limitations and recommendations before establishing the round-3 charter.
END-VERBATIM>>>
