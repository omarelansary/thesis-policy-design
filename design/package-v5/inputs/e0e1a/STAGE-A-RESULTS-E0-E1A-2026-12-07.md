# Stage A results: E0 (cache retention under prompt changes) and E1a (mechanical discovery overhead), DeepSeek-V4.1-Flash and gpt-oss-120b (lead, 2026-12-07; AUTH-074)

Status: results of the base grid, as observed. **Observations [O]** are what the ledgers show; **interpretations [I]** are marked; **unknowns [U]** are listed. Nothing here is a policy, a threshold or a finding about accuracy. Both models were reached through the university route (`https://llm.scads.ai/v1`, a LiteLLM proxy) with synthetic prompts and 1 output token (E0) or up to 1,024 tokens (E1a). Method: `STAGE-A-METHOD-NOTES-2026-12-06.md` (N1 to N4); decisions WD-147 to WD-149.

## 1. Validity (declared criteria V1 to V5)
| block | DeepSeek | gpt-oss |
|---|---|---|
| E0 5k | V1 to V5 pass | V1 to V5 pass |
| E0 20k | V1 to V5 pass | V1 to V5 pass |
| E0 70k | **V4 failed** (77.5%; scheduler fault, N4); repair block (12 families) V1 to V4 pass, V5 not testable; repaired families gave the same values as the originals | V1 to V5 pass (first start stopped after 3 requests, old scheduler) |
| extension | none needed | one cell (append_turn, 70k, 20 s): 8 families added, V3 and V4 pass (V1, V2, V5 not testable: no controls) |
| E1a-full | pass (306 requests, 0 failures, every forced call honoured) | pass (306 requests, 0 failures, every forced call honoured) |
Interference between the two model processes (N2, pooled over blocks): **none detected** (control retention 1.0 solo and concurrent, no 429 in either window; DeepSeek 8 solo and 20 concurrent controls, gpt-oss 11 and 25). The latency comparison mixes prompt sizes between windows and is not relied on. No HTTP 429 and no 403 occurred in Stage A. One request failed locally (DNS resolution), not retried; its family was re-run.

## 2. E0: how much of the cached prefix survives a change (R_w), by model, prompt size, variant and idle gap
Variants: `control` (no change), `append_defs_msg` (definitions appended as a message at the end), `append_turn` (a turn appended), `append_tool` (a tool appended to the tool array), `edit_last` / `edit_mid` / `edit_first` (a tool description edited at that position), `remove_last` (last tool removed), `fresh` (a never-seen prefix; negative control). Gaps 20, 60, 300 s. Each family has its own random namespace. Tables: median R_w of the cell, n = families in the cell, min to max over the three gaps. Where n exceeds 3 or 4 the cell includes a repair or an extension.

### DeepSeek-V4.1-Flash: R_w (cached at probe / cached at last warm send); median per cell at gaps 20 / 60 / 300 s, n families per cell, min to max

| variant | 5k | 20k | 70k | labels |
|---|---|---|---|---|
| control | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/3/3; min-max 1.000-1.000) | preserved |
| append_defs_msg | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/3/3; min-max 1.000-1.000) | preserved |
| append_turn | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=3/3/3; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/3/3; min-max 1.000-1.000) | preserved |
| append_tool | 0.635/0.635/0.635 (n=3/3/3; min-max 0.635-0.635) | 0.695/0.695/0.695 (n=3/3/3; min-max 0.695-0.695) | 0.813/0.813/0.813 (n=3/3/3; min-max 0.813-0.813) | partial-consistent |
| edit_last | 0.624/0.635/0.635 (n=3/3/3; min-max 0.624-0.635) | 0.695/0.695/0.695 (n=3/3/3; min-max 0.692-0.695) | 0.812/0.812/0.812 (n=4/3/3; min-max 0.812-0.812) | partial-consistent |
| remove_last | 0.612/0.612/0.612 (n=3/3/3; min-max 0.612-0.612) | 0.686/0.686/0.686 (n=3/3/3; min-max 0.686-0.686) | 0.811/0.811/0.811 (n=5/3/3; min-max 0.811-0.811) | partial-consistent |
| edit_mid | 0.400/0.400/0.400 (n=3/3/3; min-max 0.400-0.400) | 0.375/0.375/0.375 (n=3/3/3; min-max 0.375-0.375) | 0.418/0.418/0.418 (n=5/3/3; min-max 0.418-0.418) | partial-consistent |
| edit_first | 0.141/0.141/0.141 (n=3/3/3; min-max 0.141-0.141) | 0.051/0.051/0.051 (n=3/3/3; min-max 0.051-0.051) | 0.020/0.020/0.020 (n=4/4/3; min-max 0.020-0.020) | broken |
| fresh | 0.000/0.000/0.000 (n=3/3/3; min-max 0.000-0.000) | 0.000/0.000/0.000 (n=3/3/3; min-max 0.000-0.000) | 0.000/0.000/0.000 (n=4/3/3; min-max 0.000-0.000) | broken |

### gpt-oss-120b: R_w (cached at probe / cached at last warm send); median per cell at gaps 20 / 60 / 300 s, n families per cell, min to max

| variant | 5k | 20k | 70k | labels |
|---|---|---|---|---|
| control | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | preserved |
| append_defs_msg | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | preserved |
| append_turn | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=4/4/4; min-max 1.000-1.000) | 1.000/1.000/1.000 (n=12/4/4; min-max 0.001-1.000) | mixed,preserved |
| append_tool | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |
| edit_last | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |
| remove_last | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |
| edit_mid | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |
| edit_first | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |
| fresh | 0.016/0.016/0.016 (n=4/4/4; min-max 0.015-0.016) | 0.004/0.004/0.004 (n=4/4/4; min-max 0.004-0.004) | 0.001/0.001/0.001 (n=4/4/4; min-max 0.001-0.001) | broken |

**[O] DeepSeek.** Appending a message, a turn or a tool-definition message keeps the whole cached prefix at every size and gap. Changing the tool array retains a share that grows with prompt size (append_tool or edit_last 0.64, 0.70, 0.81 at 5k, 20k, 70k; remove_last 0.61, 0.69, 0.81), which is consistent with retention of the prompt before the changed tool (the tool array sits at a fixed position in the prompt, so the retained share changes with the size of the rest). edit_mid keeps about 0.4. edit_first keeps 0.14, 0.05, 0.02 (the prompt before the first tool). Values are identical across gaps of 20, 60 and 300 s.
**[O] gpt-oss.** Appending a message, a turn or a tool-definition message keeps everything; **any** change to the tool array (append, edit anywhere, remove) leaves the cache at the level of the never-seen control (80 or fewer tokens cached), even when only the last tool changes. Identical at all gaps. One cold probe among 120 families expected to be preserved (a transient miss, followed by hits; section 5).
**[I]** On both models, an exposure policy that keeps the tool array byte-identical and delivers new definitions as appended messages keeps the cache; one that edits or appends to the tool array loses it on gpt-oss and part of it on DeepSeek. This holds for the university route and these two models; it is not a claim about vendor APIs or other models.
**[U]** Why gpt-oss loses the whole prefix on a change at the end of the tool array (a serving or template effect is plausible; not tested). Behaviour beyond 300 s (cache lifetime) was not part of the grid.

## 3. E1a: mechanical overhead of discovering a tool through a search step
Arms per family: X (the needed tool is available from the start), D_tools_append (a search tool is called, the found definition is appended to the tool array), D_msg_append (the found definition is appended as a message). Overhead is the extra cost of the D family over the X family, divided by the cost of one X request of the same size, i.e. in **request bills**. Two weightings: cached input at 0.1 of the uncached price (reference weights, not a vendor price list) and equal prices. The search request itself costs 0.89 to 1.03 request bills (gross). DeepSeek ran with thinking disabled (N3), so reasoning tokens are not in these figures. Six families per arm and size; the min to max over the six pairs (coverage of the median 96.9%).

### DeepSeek-V4.1-Flash: net overhead of discovery, paired by family index, min / median / max over 6 pairs, in request bills

| size | cached-price weights: definitions appended to the tool array | cached-price weights: definitions appended as a message | equal-price weights: tool array | equal-price weights: message |
|---|---|---|---|---|
| 5k | 1.50 / 2.59 / 2.65 | -0.09 / 0.99 / 1.22 | 0.70 / 0.86 / 0.87 | 0.88 / 1.04 / 1.07 |
| 20k | 3.74 / 3.78 / 3.83 | 1.05 / 1.15 / 1.21 | 0.97 / 0.98 / 0.98 | 1.01 / 1.01 / 1.02 |
| 70k | 2.83 / 3.01 / 3.05 | 0.87 / 1.06 / 1.19 | 0.98 / 0.99 / 1.00 | 0.99 / 1.00 / 1.02 |

### gpt-oss-120b: net overhead of discovery, paired by family index, min / median / max over 6 pairs, in request bills

| size | cached-price weights: definitions appended to the tool array | cached-price weights: definitions appended as a message | equal-price weights: tool array | equal-price weights: message |
|---|---|---|---|---|
| 5k | 3.20 / 5.31 / 6.99 | -0.26 / 1.95 / 4.23 | 0.78 / 1.11 / 1.43 | 0.69 / 1.20 / 1.70 |
| 20k | 7.86 / 8.79 / 10.30 | 0.97 / 1.43 / 1.82 | 0.91 / 1.00 / 1.13 | 0.99 / 1.04 / 1.09 |
| 70k | 11.62 / 11.83 / 12.23 | 1.13 / 1.20 / 1.50 | 1.00 / 1.02 / 1.05 | 1.01 / 1.02 / 1.04 |

**[O]** With equal prices the overhead is about one request bill (the search request) for both ways of delivering the definition. With cached-input weights, appending to the tool array costs 2.6 to 3.8 request bills on DeepSeek and 5.3 to 11.9 on gpt-oss (the cache is lost, matching E0); appending as a message costs 0.9 to 1.5 on DeepSeek and 1.2 to 1.9 on gpt-oss, with wide ranges at 5k (n = 6). The first question of a D family carries 19 to 193 fewer prompt tokens than that of an X family (the definition is not yet there). **[I]** For these two models the delivery position, not the search step, decides whether discovery costs about one extra request or several.
**[U]** Real vendor prices (Stage B); thinking-mode cost (E1b); behaviour of vendor-hosted tool search.

## 4. Resources used (AUTH-074)
DeepSeek 1,913 attempts of 2,600 (73.6%), about 9.0 hours of request time; gpt-oss 2,361 of 3,300 (71.5%), about 10.8 hours. The base grid is complete on both models. The reserve is not used for anything further: the extension demand was one cell (48 requests) and the repair 72 requests. The ceiling was not a target and nothing was run to use it.

## 5. Reported separately: evidence requirements not met inside E0 and E1a
1. MiniMax-M3 and GLM-5.3 are not reachable with this key (403): nothing is known about them from this phase.
2. Idle gaps above 300 s were not in the grid, so the cache lifetime is not measured.
3. The gpt-oss mechanism (section 2 [U]) is not explained; the transient cold probe (1 of 120 expected-preserved families; 70k, 20 s; probe and recheck cold, probe2 warm) is consistent with request routing but not shown to be.
4. E1a ran with thinking disabled on DeepSeek; whether the discovery step changes reasoning cost is E1b, outside this phase.
5. Accuracy is not measured in E0 or E1a (outside their purpose).
6. D6's ScaDS cache-experiment files have not been supplied; a comparison with them is pending.

## 6. Files
Plans `plans/stageA/`, ledgers `stageA/` (all failures, the stopped gpt-oss start, the first E1a pilot and the DeepSeek out-of-tolerance families are kept), scripts `scripts/`, analysis `tools/e_analysis.py`, `tools/e_probe.py analyze`.
