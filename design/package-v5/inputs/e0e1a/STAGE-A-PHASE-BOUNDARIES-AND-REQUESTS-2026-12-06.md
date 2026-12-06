# Stage A (E0 + E1a) on DeepSeek-V4.1-Flash and gpt-oss-120b: proposed phase boundaries and aggregate requests (lead, 2026-12-06; INT-T-123, AUTH-073 am. 1)

**Status.** Prepared, **not authorised, nothing sent**. The models are available until 2026-12-11 (your statement); MiniMax-M3 and GLM-5.3 are not waited for. This is the short version you asked for; method and validity rules are unchanged from `PROTOCOLS-E0-E1A-DRAFT-FOR-AUTHORISATION-2026-12-06.md` (addendum 9).

## 1. What changed since the draft, and why (each is a scientific or a defect correction)
- **Scheduler.** I simulated the draft's reactive scheduler at full size: with the draft's staggering, realised gaps were 3 to 130 times the planned 20 s and 60 s gaps (validity check V4 would have failed on every short-gap cell). Plans are now **slot-packed offline** (every request has its own 10 s or 20 s slot; gaps hit by construction; simulated and dry-run against the mock at full plan size: V1 to V5 pass).
- **Grid.** Variants 9 (added `edit_mid`, `remove_last`: the position law, and withdrawing a tool is a policy operation); sizes 5k, 20k, 70k tokens **per model scale** (the stage 0 tokenisers differ: scale 0.61/0.72/0.78 DeepSeek, 0.73/0.86/0.95 gpt-oss); gaps 20, 60, 300 s; warm sends 3, second probe, recheck.
- **Different grids.** gpt-oss gets **4 families per cell, DeepSeek 3**: gpt-oss was the one model in P0 that followed no prefix rule and may route bimodally, so its distribution needs more mass at the start; DeepSeek has no prior measurement and starts at the pilot level. Both extend by the replication rule (below). No variant, size or gap is dropped for either.
- **E1a.** Forced tool choice is untested on both models: a 17-request pilot per model decides forced against instruction-only (the fallback text is built and tested); gpt-oss may spend the 64-token cap on reasoning, which the pilot shows.
- **Order.** calibration (9) -> E1a pilot (17) -> E0 at 20k -> E0 at 5k -> E0 at 70k -> E1a full (306) -> extension. The calibration re-derives the per-size scales from observed tokens; plans are regenerated before the E0 blocks (no human step: the phase file does not bind plan hashes).

## 2. Aggregate request requirements (attempts, failures included)
| | DeepSeek-V4.1-Flash | gpt-oss-120b |
|---|---|---|
| calibration (+ one repeat if sizes are off) | 9 (+9) | 9 (+9) |
| E1a pilot (+ instruction-only repeat) | 17 (+17) | 17 (+17) |
| E0 grid (9 variants x 3 sizes x 3 gaps x families x 6 requests) | 1,458 (3 per cell) | 1,944 (4 per cell) |
| E1a full (3 sizes x 3 arms x 6 families) | 306 | 306 |
| **Base grid with contingencies** | **1,816** | **2,302** |
| extension reserve (replication rule, about 35% of the grid) | 620 | 790 |
| interruption reserve (families re-planned after a stop, about 8%) | 140 | 180 |
| **Proposed phase ceiling** | **2,600** | **3,300** |
Aggregate: **base about 4,100, ceiling 5,900 attempts**; planned time at the slots about 8.3 h (DeepSeek) and 10.4 h (gpt-oss) before extension, one process per model in parallel (separate cache namespaces and model buckets; one request in flight per model); about 4 h more if the reserve is used. No money is involved on this route to my knowledge.

## 3. Proposed boundaries (what the lead may do without asking; what comes back to you)
**Gate (code, human-made):** one phase file per model: model, base URL, kinds `e0` and `e1a`, the ceiling above counted over **every ledger in the model's phase directory**, per-plan cap 700, pacing floor 10 s, no retries, expiry 2026-12-11, ledgers only in that directory (offline-tested). Synthetic prompts only; key from your key file.
**The lead may, inside it:** regenerate or rescale plans after calibration; run blocks in the order above; add families to a cell whose family-bootstrap half-width of the median retention exceeds 0.10 (cells that matter: control, fresh, append_tool, append_defs_msg, append_turn, remove_last; the `edit_*` cells only to settle a disputed position law); add `reorder` and gaps of 600 and 1,800 s for the control only if a result is unexplained without them; re-plan an interrupted family with a new nonce; switch E1a to instruction-only if forced choice fails (recorded); slow the slot. Every change is logged with its reason; no cell is dropped.
**Rate limits:** 429 stops that model's process; no retry; I wait at least max(Retry-After, 120 s), resume once with doubled slots; a second 429 on the same model stops that model until I have reported to you. 400/401/403/404: one attempt, stop, diagnose. Three consecutive failures: stop.
**Back to you (stop and report):** a block fails V1 or V3 (route not measurable); 80% of a model's ceiling is used without the base grid complete; a model disappears or changes behaviour mid-run (V5); anything outside E0/E1a, another route or model, commercial spend, a margin, any retry policy change; expiry. At the end: a short results note per model with the validity line and the hours used.
**Not authorised by any of it:** commercial APIs, Stage B, E1b to E10, other models, other prompts than synthetic.

## 4. What only you do (two files; the key file from stage 0 is reused)
```
cat > "$HOME/.e-probe/phaseA-dsflash.json" <<'EOT'
{"auth": "AUTH-074", "phase": true, "expires": "2026-12-11", "base_url": "https://llm.scads.ai/v1", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "kinds": ["e0", "e1a"], "phase_request_ceiling": 2600, "per_plan_max": 700, "min_interval_floor_s": 10, "max_tries": 1, "phase_dir": "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/e0e1a/stageA/dsflash"}
EOT
cat > "$HOME/.e-probe/phaseA-gptoss.json" <<'EOT'
{"auth": "AUTH-074", "phase": true, "expires": "2026-12-11", "base_url": "https://llm.scads.ai/v1", "model": "openai/gpt-oss-120b", "kinds": ["e0", "e1a"], "phase_request_ceiling": 3300, "per_plan_max": 700, "min_interval_floor_s": 10, "max_tries": 1, "phase_dir": "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/e0e1a/stageA/gptoss"}
EOT
```
Edit any figure first if you disagree; the code enforces what is in the file. Say "approved" with the AUTH id you want recorded (I propose AUTH-074) and I record it, check both files (`check` sends nothing) and start with the calibration. Plans and their sizes: `plans/stageA/PLANS.tsv`.
