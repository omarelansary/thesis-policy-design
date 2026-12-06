# Option A0: index (AUTH-072, INT-T-113; 2026-12-05 to 2026-12-06)

| File | What it is |
|---|---|
| `A0-PROTOCOL.md` | The frozen design, estimands, reading grid, limits, and three dated amendments (cap 40; refused runaway task; bug fixes of the analysis: control bootstrap, request counts without 429 rows) |
| `A0-RESULTS.md` | The lead's reading of the results (revision 2, after both audits; section 2a, added 2026-12-06, is an exploratory post hoc line with the geometric mean and influence diagnostics); labels [F] [I] [U] |
| `a0-results.json`, `a0-results-listprice.json` | Output of `../../tools/a0_analyze.py` (reference-unit price; OpenRouter list-price view). Note: the `cells.*.requests_per_task` entries count unbilled 429 retry rows; use the `..._ok_only` entries |
| `G0.json`, `PINS.json`, `A0-CONTROL-TASKS.json` | Gate check, hashes of the pinned code and inputs, the 10 control tasks |
| `a0-ledger-scads-h.jsonl` | Copy of the request ledger (1,628 requests; every retry counted) |
| `A0-RAW-MANIFEST.json` | sha256 of the git-ignored raw run records (the folders themselves stay on the human's machine) |
| `audit/` | Two independent audits, verbatim, and the recomputation code |

Code: `../../tools/v5_pilot_scads_h.py`, `a0_plan.sh`, `a0_preflight.py`, `a0_resume.py`, `a0_analyze.py`, tests in `../../tools/tests/`. Decisions: `ops/DESIGN-DECISIONS.md` WD-132 to WD-134.
