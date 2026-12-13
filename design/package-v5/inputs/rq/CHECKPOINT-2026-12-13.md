# Checkpoint of the RQ programme (lead, 2026-12-13; AUTH-078)

**Superseded 2026-12-13 evening (WD-160):** all five workstreams finished and were committed; policy v0 is `POLICY-V0-2026-12-13.md`; the next step is the human's decision on `LIVE-REQUEST-2026-12-13.md`. The procedure below is kept for the record.

## State at the checkpoint
- Committed: Stage C closure (`33a195a`), programme start (`6f1489e`), ownership entry and thread (`e6e3144`), this checkpoint (next commit). Branch `v5-roadmap`; `thesis-v5-audit` fast-forwarded; nothing pushed.
- No model request has been made under AUTH-078 (only a GET of the route's model list). No live authorisation exists.
- Five workstream agents were running in the background with write access (WD-159). **Their outputs are not committed**: on resume they may be complete, partial or missing. Briefs, the lead's decisions and their early findings: `BRIEFS-AND-HANDBACKS-2026-12-13.md`.
- Thread `T-20261213-01` is open (`ops/threads/ACTIVE.json`, cap 12; 4 messages used).

## Resume procedure (any session)
1. Read `ops/STATE.md`, this file, `PROGRAMME-2026-12-13.md`, `BRIEFS-AND-HANDBACKS-2026-12-13.md`. Run `python tools/verify_workspace.py --quick`; expected FAILs: settings.local.json, large files, SUM-0045/46/47, and "agents and ownership entries differ" (WD-159).
2. If the agents of the earlier session are still reachable and running, wait for their hand-backs. Otherwise treat them as stopped (agent ids do not survive a new session).
3. For each workstream, check its deliverables:
   | WS | Complete when |
   |---|---|
   | WS1 | `inputs/rq/ws1/README.md` and `python3 -I tools/rq/tests/test_policy_control.py` prints ALL OK |
   | WS2 | `inputs/rq/ws2/README.md` and `tools/rq/tests/test_policy_exposure.py` ALL OK |
   | WS3 | `inputs/rq/ws3/README.md`, `ROUTES.md`, and `tools/rq/tests/test_policy_config.py` ALL OK |
   | WS4 | `inputs/rq/ws4/PROTOCOL-DRAFT.md`, `README.md`, and every `tools/rq/tests/test_eval_*.py` ALL OK |
   | WS5 | `inputs/rq/ws5/README.md`, `THROUGHPUT.md`, `tools/v5_policy.py`, and every `tools/rq/tests/test_harness_*.py` ALL OK |
   Complete: review it (numbers spot-checked against the stored runs), commit it. Partial: relaunch a fresh `general-purpose` agent with the brief from `BRIEFS-AND-HANDBACKS` plus "continue from the files already in your area; check each before trusting it; finish the missing deliverables". Missing: relaunch with the brief. Never commit an area whose tests fail; `wsN/scratch/` is never committed.
4. Messaging needs `ops/threads/ACTIVE.json`; a new session should close T-20261213-01 (SUMMARY.md) and open T-<date>-02 if it needs to message agents.

## Next steps after the workstreams (critical path)
1. Integrate: wire the real modules into `v5_policy.py`; policy v0 = config rule (WS3) + exposure variant (WS2) + control variant (WS1), each only if its out-of-fold evidence supports it (a component may be dropped).
2. **Write the consolidated live request** (`inputs/rq/LIVE-REQUEST-DRAFT.md`): (A) development pilot on train tasks with leave-one-scenario-out history (predictor-only calls for the operating curve; A1 and POL rollouts on a seeded train subset; both models; ScaDS only, no commercial spend); (B) held-out run on a seeded test_challenge subset per WS4's protocol (counts and hours from WS4 and WS5's throughput); ceilings, stop rules, the freeze-and-hash step between A and B.
3. **Decision for the human before B:** the sqlmodel `place_order` problem on test_challenge (every task needs Amazon or Gmail). Options from WS4: run as is with a pre-declared arm-symmetric sensitivity analysis, or approve pinning sqlmodel below 0.0.45 in the AppWorld venv (environment change) and check on train tasks.
4. Freeze the policy and protocol (hashes), run B, analyse with `eval_analyze.py`, independent audit, initial answer.

## Open questions held by the lead (not blocking offline work)
Accuracy margin (estimation until decided); whether a third model strengthens the answer; whether test_normal (used once by D5) could serve as a second held-out population if test_challenge proves unusable.
