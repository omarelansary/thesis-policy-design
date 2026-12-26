# Why is version 5 dearer on DeepSeek and GLM, and is it overfitted to gpt-oss?
Lead, 2026-12-26 (AUTH-110, INT-T-237). Stored runs only. Exploratory: every cut below was made after the results were known. Scripts `tools/rq/ws20_why.py`, `ws20_why_calls.py`, `ws20_why_parts.py`; numbers `why.json`, `why-both.json`. Bills with nothing carried over; intervals from resampling kinds.

## 1. How much is chance? Version 3 against itself [F]
Version 3 had already run on the same 60 tasks a day earlier (WS14, WS15).
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| version 3, second round against first | +7% [-7, +26] | +14% [-4, +35] | +6% [-4, +18] |
| version 5 against version 3 of the same day | +9% [-6, +31] | +16% [-12, +47] | -28% [-43, -7] |
| **version 5 against the mean of both rounds** | +13% [+1, +30] | +23% [-3, +53] | -26% [-40, -5] |
| the same without the one dearest task | +8% [-1, +18] | +8% [-11, +26] | - |

The same policy moves by 6 to 14% between two rounds, so one round cannot show a difference of 9 or 16%. But version 5 lies above both rounds, so "only chance" is not shown either. What is left is about +8% on both, uncertain.

## 2. Suspected causes, each checked [F]
| Suspect | Result |
|---|---|
| One extreme task | **yes, the largest part:** 5 of 13 points on DeepSeek (`2a163ab_2`), 15 of 23 on GLM (`f86d850_1`, stuck inside one answer, problem 19) |
| Longer start text | **yes, small:** about 780 and 710 tokens, 2.2% and 0.7% of the bill; the names of other tools are most of it |
| Names in view make the agent look around | **no:** the same number of apps used (220 against 222, 185 against 184) |
| DeepSeek runs tools it never looked up (new habit: 313 calls in 37 runs; version 3: 3 and 9 calls) | real, but **not the cause:** typical task with it +4% [-9, +21], without it +18% [-6, +46] |
| More steps with a single call | mostly the list itself on GLM (it packs several calls into one); on DeepSeek partly open |

## 3. Is it overfitted to gpt-oss? [I]
**One-sided, yes.** The main new part, the list, removes a weakness that only gpt-oss has:
| | DeepSeek | GLM | gpt-oss |
|---|---|---|---|
| steps in which version 3 sends several calls at once | 450 of 1,087 | 265 of 649 | **0 of 1,323** |
| runs of version 5 that use the list | 24 | 34 | 32 |
| stop before an order fires | 0 | 7 | 15 |
| version 5's bill on tasks where list or stop took part | +14% [+5, +21] | +14% [-13, +40] | **-32% [-46, -10]** |
| on the other tasks | +12% [-7, +47] | +41% [-16, +166] | +7% [-10, +19] |

DeepSeek and GLM already send several changes in one step, so the list has nothing to save there. 126 of the 194 failed runs from which the repairs were derived were gpt-oss's, so the design leaned to that side. Even on gpt-oss the gain sits in long tasks (typical task -41% [-49, -30]); short ones are +12% [-8, +48]. (Typical task = geometric mean of the ratios; the other figures are totals.)

**Overfitted to the 60 tasks:** cannot be ruled out here; they had been used to find causes. Only untouched tasks can tell.

## 4. Several objectives at once [I]
Per model two results: solved tasks and bill. They are not added up and not averaged over models.
| | solved, version 3 / 5 | bill of version 5 | reading |
|---|---|---|---|
| gpt-oss | 29 / 36 | lower | version 5 better on both |
| DeepSeek | 47 / 47 | probably some percent higher | nothing gained; a small toll likely |
| GLM | 44 / 45 | unclear | not decided |

So version 5 is an insurance: a small charge for every model, a large payment for the model that needs it. It is the better single policy if the worst model matters most, and version 3 if only DeepSeek and GLM are used. The condition is a behaviour (does the model send one call per step?), which a few requests show for any model; it is not a model's name.

## 5. What follows
- No version 6: the fixed text explains 1 to 2 points; removing it cannot remove the rest, and practice tasks can no longer show an effect of that size.
- The final test has 276 tasks instead of 60; its intervals should be about half as wide [I, by the square root of the number].
- Later idea, not built: show the list's text only after the agent has sent the same change in two steps in a row; then models that do not need it pay nothing.

## Comparable runs
`compare_check.py`, version 3 of WS20 against version 3 of WS14 and WS15, 60 common tasks: **NOT COMPARABLE AS IT IS** on all three models: start text found in the cache 89 against 69% (DeepSeek), 69 against 58% (GLM; 3 tasks with a repeated attempt), cache effect 4 points (gpt-oss). Hence the bill with nothing carried over. The rounds are up to a day apart.

## Limits
One round of version 5; two of version 3 on different days; tasks partly picked for failing; many cuts were looked at, so single intervals are too narrow.
