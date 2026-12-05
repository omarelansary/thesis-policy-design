# ASKS round 3 (only decisions that AUTH-071 and the brief say must be escalated; work continues meanwhile)

## R3-A1 (2026-12-05) Isolated analysis environment with duckdb, pyarrow, numpy, pandas, zstandard (resources; not blocking)
- **What I tried:** `uv venv` in `design/package-v5/inputs/pilot/local/r3env/` and `uv pip install duckdb pyarrow numpy pandas zstandard` there (AUTH-071 (2) allows isolated environments inside git-ignored `local/` folders with versions recorded). The tool-permission classifier of my session **denied** it ("Undermining Oversight"). I did not try to route around it.
- **Why it matters:** the FreeInference release has its request tables as Parquet (8.4 GB), which stdlib Python cannot read; the same information is in the `traces/*.jsonl.zst` files (0.56 GB, no message text), which I can read with the `zstd` command-line tool and stdlib `json`. So the work continues on JSONL only (slower, no joins, no bootstrap library; a hand-written bootstrap is fine).
- **Cheapest options for the human:** (1) add a Bash permission rule allowing `uv venv` and `uv pip install` inside `design/package-v5/inputs/pilot/local/r3env/`; or (2) say "no", and I stay on stdlib; or (3) run the install yourself with `! cd design/package-v5/inputs/pilot/local/r3env && uv venv --python 3.12 .venv && uv pip install --python .venv/bin/python duckdb pyarrow numpy pandas zstandard`.
- **Status:** open; I proceed with stdlib.

## R3-A2 (2026-12-05) Per-task AppWorld vectors from the lead's raw logs (data access; not blocking)
- **Need:** for the power and design memo (brief section 7: "power under measured, not assumed, variance") the tau, rho, discordance and the A1-versus-A1 repeat need **per-task** numbers; the committed `*-results.json` files hold only per-cell aggregates (spend, passed, S, F). The raw logs are in `~/r3-work` (outside my worktree; the guard does not let me read it).
- **Content-free request to the lead (or the human):** one CSV per study (main MiniMax and GLM, DeepSeek, D4 pass 1 and 2, D5 pass 1 and 2, group B), with columns: study, model, design (A1, PS, CA, K0, H, KS), pass, task id (AppWorld training-split ids only; for D5 test_normal use hashed ids), passed (0/1), bill components in tokens (fresh input, cache write, cache read, output), requests, searches. No task text.
- **Cheapest alternative:** I use the committed aggregates (S, F, 57 tasks) for a rough power table and mark it "aggregate-based".
- **Status:** open.

## R3-A3 (2026-12-05) SWE-chat v2 content-free queries (data access; not blocking)
- **Need:** the brief asks me to check its SWE-chat numbers and to compare them with the new corpora; SWE-chat is outside my worktree (gated; the lead's copy).
- **Named content-free queries I would like the lead to run (aggregates only, no ids, no names):** (1) bill-weighted share of sessions of 1 to 15, 16 to 60 and 61 or more requests (the same bins as R3-P1 and R3-P2), and the pooled cached share of prompt tokens; (2) the share of the bill in the search (ToolSearch) response and in the search call, by the same length bins at (r, w) = (0.1, 1.25); (3) the share of sessions with a gap above 300 s and above 3,600 s between consecutive requests, and the cached share of the request after such a gap; (4) a rerun of `p24_corrected_accounting.py` with its stated seeds and the output saved as counts only.
- **Cheapest alternative:** I compare my corpora with the lead's published SWE-chat numbers only (`D6-SWECHAT-*.md`).
- **Status:** open.
