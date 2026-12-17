---
type: "design-draft"
status: "DRAFT: nothing here is decided, approved or registered; the human decides every open item and the registration itself"
authorization: "AUTH-082 (build, offline); rules R1 and R2 and logging L1 to L4 come from the human's chat approvals, INT-T-156"
---
# Pilot P: pre-registration draft (rules and open items), 2026-12-17

Label: pilot, mechanism level (E9). The habit of each constructed user is stipulated, not observed; realised recurrence is reported. Estimation only: no pass/fail rule,
no accuracy margin and no verdict is applied by any tool built for this pilot (INT-T-022; `tools/mp/mp_analysis.py`).

## 1. Rules the human approved (INT-T-156, "yes to the two fairness rules")
**R1. Cold start for every arm.** The primary bill prices the first successful request of every task as fully uncached (cached = 0), in every arm, because a real session
starts cold (AppWorld's persona is in each task's system message; probe: 12-13% cross-user reuse) and because the arm that runs later would otherwise get a warm first
request (RV-0030 S10; roughly up to 9% of an A1 task bill [N, auditor], against a simulated memory effect of -3% to +2%). Later requests use the measured cached tokens.
The raw measured figures are reported as secondary (`raw@r`). The order of the seeded arms is randomised per task, seeded and recorded (`tools/mp/mp_schedule.py`,
hash `schedule_sha256`); A1 runs first because the open-loop store needs it (recorded as `a1_first`). The request-1 cached share of every arm is printed beside every bill ratio.
**R2. Bill from tokens, one price list.** Primary bill per request = (prompt - cached) + r x cached + 4 x completion (DPR-0006), r = 0.08; r = 0.02 and r = 0.23 are
also reported (0.23 = cached/uncached price ratio of the provider pinned now; 0.02 about DeepSeek's own API). Completion tokens as the provider reports them; reasoning
tokens are recorded separately and not added. Provider dollars serve the budget guard and are reported beside, never as the primary bill.

## 2. Data kept for later (INT-T-156, "i would rather save data even if we wont use it now than loosing it")
- L1: every request in `trace/calls.jsonl` carries the provider's `usage` object verbatim, beside the extracted fields (built; test `test_l1_...`).
- L2: after a run, OpenRouter's own per-request record of every generation id is fetched into `trace/generations.jsonl` (`tools/mp/mp_genlookup.py`). It is a network call
  without a model request and without spend; it belongs to the live phase, needs the go file, and is not run in the build (tested with a fake response).
- L3: **the run folder `~/r3-work/mp-pilot` is backed up after each session of runs** (the ledger, `stats.json`, `trace/`, `events.jsonl`, `evaluation.json`, the
  generation file). The backup is the human's or the lead's step in the live phase; the build only states it.
- L4: two stale comments of the source harness are corrected in the generated copy (provider name, old cap).

## 3. Still open (the human decides; each is also in `BUILD-LOG.md`)
1. **Habit setting and cost:** one population at a strong habit within $15, or a strong and a no-habit population at about $25-30 (the auditor's figure). The checkpoint-3
   estimate (`tools/mp/mp_estimate.py`, `BUILD-LOG.md`) is the input to this decision; its price assumptions are listed there.
2. **Provider:** chosen before the live run, after looking at what OpenRouter offers (INT-T-156 (c)); the output price of the pinned provider is not in the notes.
3. **Store gate** "any normal end" vs "success" (checkpoint-1 S4); the auditor proposes "any normal end".
4. **Block mode:** definitions (primary in the plan) vs names only (optional arm).
5. **B2 vs A** as the primary scheme; which optional arms run live; the value of m; `--max-requests-total` (plan estimate about 8,400 requests).
6. **Placebo header:** the placebo arms carry the same header as the own-memory arms ("Tools you used in earlier sessions"); needed for a clean contrast, to be stated.
7. **Loopback test of the real HTTP body (S8)** before the live run; needs a test-only live path.
8. **Dropped seeds** (builder choice 13): a seed that cannot be placed stops a live run; whether to allow a recorded drop instead.
