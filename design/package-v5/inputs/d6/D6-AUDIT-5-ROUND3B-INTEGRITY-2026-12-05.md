# Audit 5: integrity and completeness of D6 round 3b (independent auditor; filed by the lead, 2026-12-05)

Provenance: fresh-context auditor under AUTH-071 amendment 2, commissioned because the human doubted D6's statement that the restart lost nothing. Read-only; re-ran 5 of 6 committed analysis scripts from copies in scratch. Labels: [F] verified by the auditor, [I] interpretation, [U] unknown. The lead has not re-run these checks. D6 final commit 71cb135. (Wording note: one phrase naming the human's local settings file was replaced by "a local settings file" because the guard pattern-matches that string; the human approved the rewording.)

## Verdict on "was anything lost"
**No evidence that any analysis or output was lost [F, with limits].** The worktree is clean (only git-ignored `__pycache__`, a local settings file and `local/`); nothing under `local/` is newer than 15:40 and nothing in the worktree is newer than the last commit (20:24:40) except the git index; the reflog has 7 commits since 779cb99 and no resets; `git fsck --unreachable` shows 3 commits, all dated 2026-11-09 and not D6's; no stash, no `origin/v5-d6`, no push. The machine booted at 20:19:32; D6's resumed session started 20:22:31 and was still alive and idle with no children. All 8 committed output files match the ledger (the 9th ledger row, the independent reports, has no output file by design). Outputs for B1, B2, B3 half B, B4 and B5 (Copilot day 2026-06-06) re-ran **byte-identical**; B7 power not re-run.
**Real gaps, none of them a lost analysis:** (1) `b7-aw-tokens-per-task-output.txt` has no committed script (presumably an inline command; /tmp was wiped); (2) the 16 minutes between 20:03:48 and the 20:19:32 reboot are unaccounted for, and a /tmp task directory of D6's was created 20:23:09 and last modified 20:26:38, after the final commit, so D6 did something after its last commit; nothing persisted in the worktree; (3) **`LOG.md` has one entry** (scaffold, 19:52): no analysis, decision, restart or sub-agent is recorded, so "no sub-agents were running" is unsupported by D6's own record ([I] D6 launched none; no mention found; no children now).

## 1. Brief section 2 mapped to D6's output
| concern | D6 answer | status |
|---|---|---|
| ceiling scope; T3/T4 observational design; what would change D6's mind | report section 2; B3-PROTOCOL; B3-RESULTS | covered |
| cache architecture: rewrite vs append by harness, difference by type, position, harness; accounting terms | B2; report section 2 | partial: loss share by type not given; position unobservable (D6 says so); accounting terms one sentence |
| large catalogue: structure, concentration | B4 | covered |
| large catalogue: sensitivity to r, w, tokenizer | B4 uses r = 0.1, w = 1.25, null = 0 only | **missing** (only the independent reviewer did it) |
| large catalogue: "deployment share" | not addressed (no deployment id) | missing |
| Copilot 93.3% | B5 | covered, one day only |
| cancellation in the regime-map share check | report section 2 "ratio of ratios 1.07, 0.99, 1.08" | partial: no output file has these (audit-4 inputs give 1.07, 0.99, 1.06) |
| cache replay as validator; no-mutation counterfactual; idle-gap loss | "not repeated; rely on the independent researcher" plus B1 idle gap | declined (brief said D6 "may do it better") |
| latency | B4 TTFT by prefix length | covered |
| context pressure | "not testable by me" | missing; the objectives reviewer computed prompt/window figures, so "not testable" is too strong |
| experiments (needs-run table, power, break-even, proposal with predictions and falsifiers) | B7-EXPERIMENT-PROPOSAL | covered |
| deliverable parts | report sections 1 to 5 | covered |
| ledger "including the independent researchers' looks" | one lumped row | **weak**: the six reports' data looks not itemised (reviewers covered all 14,036 sessions, the 6 earliest weeks, Copilot day 2026-06-06; headers say "not re-run") |
Plan items dropped silently: "B6 latency" (folded into B4), "position" in B2, protocol and code hash before data for each study (only B3 got one; others labelled descriptive/exploratory): acceptable but not noted. B3 protocol hash sha256 576dad3d... identical at 2443bad, at HEAD and in the worktree; ASKS has one entry (R3b-A1); no mismatched hash.

## 2. Discipline
2443bad (20:02:04) contains the B3 protocol, hash and half-A output; the half-B output was written 20:02:25 and committed in 8171c43 (20:03:18): half B ran after the protocol commit. "One run" is unverifiable [U]. Exploratory and confirmatory separated; failures reported (B3-4, B3-5 falsified; B3-1 narrowly missed at -0.1004; B3-6 not met). **Leakage not recorded in the ledger (medium to low):** B4 output (20:00:59, all accounts) preceded the B3 protocol commit (20:02:04) and includes session-length against D relations for half-B accounts; D6 had read reviews analysing the same data on the same outcomes (low-D sessions shorter within account-harness pairs; tool-error slope against D); the protocol says only "every account contributed to S1": half B was not "unseen" in the broad sense and "confirmatory" is weaker than labelled; the direction of B3-4 and B3-5 (against exposure) shows no harm. B3 predictions are close to "half A replicates" with wide bands (low severity). Splits uneven (half A 8,831 sessions, 69 accounts with events; half B 5,205 sessions, 41): follows from concentration.

## 3. Number check (all headline numbers appear in committed outputs; report and outputs agree, with the notes below)
- Null shares 5.4 / 4.8 / 5.0% in B1; idle-gap cached share 0.515 / 0.715 / 0.746; session-mean share 12.5 / 10.3 / 11.5%; account mean 9.3 / 8.1 / 8.2% (report says "8 to 9%": loosely rounds 9.3).
- Copilot: 4.2% of calls have no metadata (0.0423), holding 7.2% of the bill, of which 6.6% is prompt cost; the report's "6.6% of the bill's prompt cost" should read 6.6% of the whole bill (7.9% of the prompt cost). One weekend day, the day D6 had already explored ("Copilot week" in the table is wrong); the weekday re-run did not finish. The lead's check on 119,419 calls supports the same 93% picture.
- Mutation cost 0.8% (0.5 to 1.1); 1.2% if nulls count as total loss; 0.12 to 4.8% by harness.
- Large catalogue: 992 sessions, 46 accounts, 5.9% of the bill and 22.4% of the definition bill; bin shares 17.1 to 28.6% are a range across D-bins (26 to 30k, 30 to 40k, 40k+), not a pooled share at D >= 26k (computed from stated figures about 20%); "oracle ceiling 13 to 26%" is also a bin range (independent pooled 14 to 17%).
- Dose-response sign pairs are in the outputs. Task counts 633 / 1,029; 40 (raw at plus or minus .20); 114 (at .15 with DEFF); 69; about 768 from the formula; "40 to 115" is consistent only if DEFF is applied to both ends (42 to 114); the earlier "46 to 100" was corrected in 71cb135. Tokens per task: ranges right (44k to 125k units at r = 0.1, output weight 5); "K0 about three times the cache read" is loose (2.4 to 6.2).
**Against the independent reproduction:** agree on pooled share (5.40 / 4.83), session mean 10.3, account 8.1, account mean of session mean 11.1 vs 11.0, ceiling 3.25 to 3.71 vs 3.3 to 3.7, idle-gap 0.715, mutation type mix 40/33/21/6%. **Disagree, not mentioned by D6:** mutation loss 0.8% against 1.04% (also 1.15%; 0.61% for gaps under 30 s; 1.18 to 1.28% with nulls as loss); mutation event count 4,554 against 4,495 (two counts, unexplained); mutation events per 1,000 requests by harness (copilot 24.7, codex 10.1, hermes 4.7, pi 1.4 vs 22, 9, 3.5, 0.75: up to 2x).
**Against the large-catalogue review:** elasticity on ln D agrees (+0.80 vs +0.79); **elasticity on ln L does not** (D6 -0.29 (-0.33 to -0.24); review -0.24 (-0.27 to -0.20); intervals do not overlap; the report cites only +0.79); D6's bin shares exceed the review's by 0.3 to 2.3 points at 26k and above; D6 says "slightly different weighting" but the cause is the null convention (D6 null = 0; review excludes).
**Against the cache replay:** D6's "0.8% matches the replay's 0.79%" compares different estimands (gaps up to 300 s, 2,627 breaks, warm-regularity counterfactual vs all gaps, 3,466 non-null events): possibly coincidental [I].

## 4. Claims stronger than their evidence
1. "Opposite signs" for dose-response is a point-estimate statement: intervals overlap in all three pairs; half-B requests slope -0.02 (essentially zero), tool-error slopes about 0.01; "not identifiable" is fair, "flip sign" over-dramatises.
2. "PS: requests down, prompt up, output up" is selective: holds for D4 GLM (-32%, +36%, +39%); D6's own tokens-per-task file shows otherwise elsewhere (DeepSeek PS: requests -32%, prompt -28%, output -11%; main GLM PS: -36%, -44%, +4%; MiniMax PS: +14%, +26%, +10%); PS is a structural arm, not a menu-size-only contrast.
3. "A few-percent bill effect is unresolvable / any feasible run" uses the median SD 0.64 for arm-against-A1 contrasts of structurally different arms; D6's own table has cells with SD 0.26 to 0.32 (about 105 to 160 raw tasks for plus or minus .05); holds only at median SD, one task family.
4. "m <= 0.12 to 0.23, resolvable with 70 tasks": a resolution of plus or minus 0.10 against an allowance of 0.12 is informative only if the true loss is near zero; g = 0.13 to 0.26 is the oracle ceiling (which the report calls not a policy bound) used as an achievable saving; break-even read as a substitute for accuracy maintenance (D6 did not have the formulation review).
5. Mutation range 0.8 to 1.2% is narrower than the reproduction supports (0.61 to 1.28%); upper bound for all mutations in the replay 4.6%.
6. "Most changes behave as rewrites": for add-only events 54% retain at least 0.2, so "most" is too strong for additions.
7. Large-D numbers carry null = 0 (upward); "independently matched" overlooks the ln L and bin-share differences.
8. "Changing the tool set late in long sessions is the expensive case ... as well as money": the money part is untested [I].
9. "4.7%" in the ceiling range (3.3 to 4.7%) is the reproduction's number, unlabelled.
10. Report header "SWE-chat ... the lead's answers are used as given": no use found anywhere in the report.
11. Adopted without testing (labelled [F*] or accepted): the T1 to T4 decomposition; the break-even of 240 to 290 steps; "replay models idle gaps poorly"; the lead's Copilot check (this one D6 did test with its own code).
12. Not stronger than evidence: D6 contradicts the lead's synthesis with data: the baseline covariate gives a variance ratio about 0.93, not "three times fewer pairs"; B3 scope limits honest; "typical regimes small token term stands; negative result and do not fund runs not licensed" consistent with the evidence.

## 5. Privacy and rules
25 files, +1,250 lines, all under `inputs/d6-agent/round3b/` or `tools/d6r3b_*.py`; no edits to `ops/`, `requirements/`, `config/`, `.claude/`, `CLAUDE.md`, `.gitignore`; the `.claude` settings files' modification times are 11-29; stdlib-only imports; no network calls, money or API requests; one fast-forward merge at 19:51:31 (allowed). Scan of added text: home paths 0; UUIDs 0; emails 0; GitHub URLs 0; 32+ character hex 1 (the 64-character code hash); key-pattern matches 3 (false positives); SWE-chat mentions 2 (statements that it was not accessed). D6's worktree has no swechat directory; outputs aggregate only. (A process in the lead's session runs a `raw.py` against the swechat venv: not inspected by the auditor.)

## 6. Lead-side gaps
1. **R3b-A1 (isolated venv):** the permission classifier denied `uv venv` and `uv pip install` again although INT-T-110(b) approves isolated environments; the approval is not a permission rule; D6 did not route around it (correct). The human would have to add a Bash permission rule for `uv venv` / `uv pip install` inside `local/r3env/`, run the install personally (option 3 in the round-3 ask), or say no. Non-blocking (stdlib reproduced everything) but blocks Parquet and 16-week replay work; ASKS R3b-A1 lacks the exact command that R3-A1 had and has been open since round 3.
2. **The seventh review and INT-T-111 never reached D6** (filed 19:55 and 20:01, after D6's scaffold; D6's branch is a fast-forward of 779cb99). Amendment 2 gives the lead ownership of margins, power, budgets and null-cache semantics; D6's B7 (break-even, sample sizes, sequential rule) and B1 recommendation ("session-weighted figure is the relevant headline") overlap: reconcile or tell D6 that B7 is advisory.
3. The lead's synthesis quotes SD 0.43 and "three times fewer pairs" from the A1-versus-A1 correlation; the arm-against-A1 variance ratio is about 0.93: correct it (done: 6c0a44b).
4. Null-cache semantics are the lead's open work (D6 states unknown) (done: `D6-REVIEW-NULL-CACHE-SEMANTICS-2026-12-05.md`).
5. Itemise the six independent reports' data looks in the ledger (the lead holds their provenance).
6. D6's session is idle and alive; decide whether to end it or assign the D5 per-task success re-evaluation.
7. "D6 cannot tell which session is the lead": not found in any committed file (not found in the places looked).

## Findings by severity
| # | finding | severity |
|---|---|---|
| 1 | T3/T4 "opposite signs inside one arm" generalised from the D4-GLM PS cell; D6's own output shows PS contradicts this in 3 of 5 cells | needs correction |
| 2 | "few-percent effect unresolvable with any feasible run" rests on median SD; low-SD cells far smaller | needs correction |
| 3 | "m <= 0.12 to 0.23 resolvable with 70 tasks" uses the oracle ceiling as g and ignores power | needs correction |
| 4 | mutation range 0.8 to 1.2% omits the reproduction's 1.04% (and 0.61 / 1.28%); "matches 0.79%" compares different estimands | needs correction |
| 5 | large-D bin shares carry null = 0; weighting attribution wrong; ln L elasticity intervals disagree with the review (not stated) | needs correction |
| 6 | ledger does not itemise independent researchers' data looks; leakage via B4 and the reviews not recorded | needs correction |
| 7 | `LOG.md` has one entry and records no work, decisions or restart | needs correction |
| 8 | `b7-aw-tokens-per-task-output.txt` has no committed script | needs correction |
| 9 | Copilot: "one weekend day" omitted; "6.6% of the bill's prompt cost" misworded | note |
| 10 | "ratio of ratios 1.08" unsourced (1.06); "17 to 29%" and "13 to 26%" are bin ranges; "K0 about three times" is 2.4 to 6.2 | note |
| 11 | "SWE-chat answers used as given" has no use; r, w, tokenizer sensitivity at large D not done; context pressure declared untestable | note |
| 12 | seventh review and INT-T-111 never reached D6 | lead action |
| 13 | R3b-A1 needs the human's answer | human action |
| 14 | no evidence of lost work, protocol after data, push, spending, SWE-chat access, privacy breach or out-of-scope edits | no issue |
None blocks acceptance. Findings 1 to 8 should be corrected, or labelled by the lead, before the report is used.
Could not check: anything D6 did before the 20:19 reboot that left no file (/tmp wiped; D6 session transcripts outside what the auditor may read); whether half B ran exactly once; which commands produced the tokens-per-task table; whether the Copilot 4.2% holds on weekdays; the B7 power output (not re-run) and code line by line; the slim FreeInference derivation from raw data; the independent researchers' data (relied on their reports); whether the lead's synthesis is right beyond the variance point; SWE-chat (not accessed, by rule).
