# D6 pilot on ATRBench: results (written 2026-11-28; AUTH-067, INT-T-096; protocol `D6-ATR-PILOT-PROTOCOL.md` with amendment 1)

**Status:** complete (1,136 of 1,136 results, 284 sessions x 4 conditions, no duplicate; 2026-11-27 19:44 to 2026-11-28 05:06 UTC). **Estimation only. The personas are synthetic and the recurrence is partly built in by the generator; nothing here is a result about real users or a token bill.** Model `deepseek-ai/DeepSeek-V4.1-Flash` on the university API, temperature 0, seed 100, `max_tokens` 4,000, one pass. About 1,200 requests were sent in all (1,136 results, 54 failed: 50 rate-limit, 4 timeouts, and the 10 discarded rows of the first attempt), below the 1,500 allowed. Numbers: `d6-atr-pilot-results.json` (`tools/d6_atr_pilot_analyze.py`, persona-clustered bootstrap, 20 clusters, 2,000 resamples). **Independent audit: pending at the time of writing.** Labels: **[F]** counted or computed from our records, **[I]** interpretation, **[U]** unknown.

## What happened in the run [F]
- **A driver bug, found and fixed:** when a request failed, the driver went on to the next item without retrying the failed one, yet printed "finished" and the watcher announced "DONE" at 1,084 of 1,136 rows. **I ran the analysis once on those 1,084 rows (it printed only a token-count line; no outcome figure was read), set its file aside (`local/d6/results-premature-1084-rows-not-used.json`), made the driver exit with a code (5) when any condition is missing, and reran the 52 missing conditions** (51 in the first rerun pass, the last one after a 10-minute wait). The analysis in this note is the one run on the complete file. The protocol says one analysis after the pilot is done: the first run was not on a finished file, which is why it is disclosed.
- **Answers cut at the limit (finish reason "length", no tool named):** A 4, B 4, C 4, D 2 of 284 each (14 rows, 1.2%); they count as misses in every rate below.
- **Prompt sizes [F]:** mean prompt tokens A 2,305; B and C 2,440 (the list adds about 135); D 487.

## Results [F]: share of sessions where the gold tool is among the 3 named (hit@3, primary) and where it is the first named (hit@1, secondary)
| Sessions | n | Condition | hit@3 | hit@1 |
|---|---|---|---|---|
| all | 284 | A (74-tool catalogue) | 0.810 | 0.070 |
| | | B (A + the user's own earlier tools) | 0.803 | 0.042 |
| | | C (A + another user's tools) | 0.799 | 0.039 |
| | | D (only the tools the benchmark offers the session; median 13) | 0.750 | 0.102 |
| rule has evidence in the learning sessions | 205 | A / B / C / D | 0.810 / 0.805 / 0.795 / 0.722 | 0.063 / 0.054 / 0.039 / 0.044 |
| rule has none (gold never in the own list, by construction) | 79 | A / B / C / D | 0.810 / 0.797 / 0.810 / 0.823 | 0.089 / 0.013 / 0.038 / 0.253 |

**Paired contrasts (difference of rates, 95% interval over 20 personas; "difference" only if the interval excludes 0, as the protocol fixes):**
| Contrast | Sessions | hit@3 (primary) | hit@1 (secondary) |
|---|---|---|---|
| B - A (own list against none) | all | -0.007 (-0.033 to 0.018): not resolved | -0.028 (-0.051 to -0.010): below 0 |
| | with evidence | -0.005 (-0.040 to 0.029): not resolved | -0.010 (-0.036 to 0.010): not resolved |
| | without | -0.013 (-0.039 to 0.000): not resolved (upper end 0.000) | -0.076 (-0.130 to -0.026): below 0 |
| B - C (own list against another user's) | all | 0.004 (-0.018 to 0.025): not resolved | 0.004 (-0.011 to 0.018): not resolved |
| | with evidence | 0.010 (-0.015 to 0.037): not resolved | 0.015 (0.000 to 0.030): not resolved (lower end 0.000) |
| | without | -0.013 (-0.039 to 0.000): not resolved | -0.025 (-0.074 to 0.024): not resolved |
| D - A (domain restriction against the whole catalogue) | all | **-0.060 (-0.088 to -0.033): below 0** | 0.032 (-0.004 to 0.064): not resolved |
| | with evidence | -0.088 (-0.126 to -0.054): below 0 | -0.020 (-0.057 to 0.010): not resolved |
| | without | 0.013 (-0.027 to 0.061): not resolved | 0.165 (0.093 to 0.238): above 0 |

## What this supports, and what it does not [I]
- **A list of the user's earlier tools did not help the model name the needed tool among 74: no detectable change** in hit@3 (all sessions -0.7 points, interval -3.3 to +1.8), **not even in the 205 sessions where the benchmark made the gold tool recur** (-0.5 points); and the own list was not better than another user's (+0.4 points, interval -1.8 to +2.5). On hit@1 (a measure the protocol calls structurally low) the own list is lower than none (-2.8 points all, -7.6 points where the gold tool is never in the list); the cause is not examined here [U].
- **The task is not at a ceiling but is easy without memory:** with the catalogue (74 tools, about 2,300 tokens) and the instruction alone the model names the gold tool within 3 in 81% of sessions. **The benchmark's search problem is small enough to read in one prompt, so a memory of names has little to add here;** this does not say what memory would do for the 469-tool catalogues of the main study, which this pilot does not test.
- **Restricting to the tools the benchmark offers lowered hit@3 by 6 points** (interval -8.8 to -3.3; -8.8 points where the rule has evidence), the opposite of a "ceiling" setting, and raised hit@1 only where the gold tool has no evidence in the user's history (+16.5 points). **The cause is unknown [U]** (the prompt of D has no catalogue, so the model sees descriptions of different tools; whether it names tools outside the offered set, or names helper tools before the gold one, was not examined); the "ceiling" label of the protocol is therefore not supported.
- **For the choice of source for D6 (the human's):** ATRBench carries a persistent user and ordered sessions, but in this pilot its tool-choice step is easy and history adds nothing detectable, so it is a weak instrument for telling memory policies apart; this is one model, one pass, synthetic users, first-named-tool scoring and our own prompt, so it does not show that history cannot help real users.
- **[U]** whether a second model changes the picture; whether history helps in the benchmark's own long-horizon metric (needs the learning phase with a simulated user and closed models; not run); why D's hit@3 is lower than A's; what the 19% misses in A are.

## Limits
Synthetic personas whose recurrence is partly built in; one model, one pass, free route (4-bit or other serving details of this model not checked); the catalogue prompt and scoring are ours; hit@1 is structurally low (the gold tool is the first required action but models list tools in workflow order); the intervals rest on 20 personas and undercover; analysis run twice (see above); outputs cut at the limit count as misses; no token-bill claim.

## Independent audit of this note
(pending)
