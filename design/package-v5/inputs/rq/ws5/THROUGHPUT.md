# Throughput model and run-command drafts (WS5, 2026-12-13; offline, from Stage C stored headers and traces; no request)

Labels: [F] computed from stored files, [I] interpretation, [U] unknown until the first live responses. All rates are development-period observations of one shared key. Source and numbers:
`inputs/rq/ws5/throughput.json` (script `tools/rq/run_throughput.py`; reads `inputs/stagec/phase-*/limits-series.jsonl`, 6,445 DeepSeek and 19,874 gpt-oss responses, and 8,870 + 20,156 request lines of `scds-*`/`scgp-*` traces).

## 1. Limits seen (limit headers of every response) [F]
| Model | Limit set (requests/min, parallel, output tokens/min) | Share of responses | Where seen |
|---|---|---|---|
| DeepSeek-V4.1-Flash | 60, 6, 20,000 (full tier) | 91% | every UTC hour from 12-09 onward; also all night |
| | 12, 4, 80,000 | 7% | 22 UTC |
| | 6, 2, 40,000 | 2% | rare |
| | 2, 1, 20,000 | <0.1% (5 responses; 6 x 429 in all) | 12-08 to 12-11 daytime |
| gpt-oss-120b | 40, 6, 16,000 (full tier) | 68% | night and part of the day |
| | 10, 2, 4,000 (low tier) | 32% | 06 to 09, 11, 14 to 15, 17 to 19 UTC (hours vary by day: both tiers occur in the same clock hours on different days) |
[I] DeepSeek has been at the full tier for the last days; gpt-oss alternates, so a plan for gpt-oss must assume a blend of the two tiers. [U] whether today's limits equal these: the first live responses (headers) decide.

## 2. What was achieved (Stage C, at most 3 processes per model) [F]
Process count = mean number of live run folders per active minute (a run is live in a minute with a request in it or next to it); active hour = at least 20 requests.
| Model, tier | processes | active hours | requests/hour median | max |
|---|---|---|---|---|
| DeepSeek, 60/6/20k | 3 | 15 | 316 | 478 |
| DeepSeek, 60/6/20k | 2 | 3 | 262 | 311 |
| gpt-oss, 40/6/16k | 3 | 19 | 485 | 601 |
| gpt-oss, 40/6/16k | 2 | 11 | 366 | 485 |
| gpt-oss, 10/2/4k | 3 | 14 | 266 | 340 |
Per process: DeepSeek about 105 requests/hour, gpt-oss about 160 at the full tier (about 90 at the low tier: the parallel limit of 2, minus the limiter's one slot of headroom, leaves one request in flight).
Measured: mean output per request 1,065 tokens (DeepSeek; reasoning model) and 194 (gpt-oss); mean latency 6.5 s and 1.9 s; output tokens per minute in active hours: DeepSeek median 3,485, max 7,506; gpt-oss median 1,089, max 2,010.

## 3. Bounds the limiter can reach, and which one binds [F computed, I reading]
The Stage C limiter (kept unchanged in `v5_policy.py`) uses: requests/min x 0.7 when the limit is 4 or more; output tokens/min x 0.9 (never above the phase file); parallel - 1 slots; a minimum gap of max(aggregate interval, 63/rpm).
| Model, limit set | requests/hour: rpm bound | tokens bound | parallel bound | binds |
|---|---|---|---|---|
| DeepSeek 60/6/20k | 2,520 | 1,014 (789 with the phase file's 14,000/min) | 2,786 | **output tokens/min** |
| DeepSeek 12/4/80k | 504 | 4,055 | 1,672 | requests/min |
| gpt-oss 40/6/16k | 1,680 | 4,465 | 9,626 | requests/min (not reached: processes bind first) |
| gpt-oss 10/2/4k | 420 | 1,116 | 1,925 | requests/min |
[I] DeepSeek at the full tier is output-token bound at about 790 to 1,010 requests/hour; observed 316 median with 3 processes, so with 3 processes the processes (agent latency, AppWorld start-up per task), not the limit, bind. gpt-oss is process-bound at the full tier and request-bound at the low tier.

## 4. Planning rates and expected hours [I; the 6-process rates are extrapolations, U until measured]
Planning rate (requests/hour, both models running in parallel, each with its own limits; the 6-process rates need the human to raise `max_processes` and `max_parallel` in the phase file):
- DeepSeek: 3 processes **320** (observed median), 6 processes **500** (about 105 per process x 6 = 630 bounded by the 789 token bound and by a margin for the shared key).
- gpt-oss: 3 processes **400** (blend of 485 full tier and 266 low tier by hours), 6 processes **600** (full tier about 780, low tier stays about 270 because the parallel limit is 2).
Requests per task-pass used: DeepSeek 13, gpt-oss 27 (dev medians; 1.15 x for `pol` arms: predictor request and discovery; held-out tasks are harder: [U] until the pilot).
| Run | DeepSeek requests | hours at 3 / 6 proc | gpt-oss requests | hours at 3 / 6 proc |
|---|---|---|---|---|
| Pilot: 24 train tasks x (a1, pol, pol_noexp, pol_nocon), 1 pass | 1,390 | 4.3 / 2.8 | 2,880 | 7.2 / 4.8 |
| Held-out 100 tasks x (a1, pol, best simple fixed alternative), 1 pass | 4,100 | 12.8 / 8.2 | 8,500 | 21 / 14 |
| Held-out 200 tasks x 3 arms, 1 pass | 8,200 | 25.6 / 16.4 | 17,000 | 42.5 / 28 |
| Held-out 200 tasks x 3 arms + ablations (2 arms) on 60 tasks | 10,000 | 31 / 20 | 20,700 | 52 / 35 |
[I] The programme's feasibility line (8,000 to 12,000 DeepSeek and 15,000 to 20,000 gpt-oss requests, 20 to 40 hours per model) is consistent with these numbers only with 6 processes per model; with 3 processes gpt-oss needs 42 to 52 hours for 200 tasks. Cutting to 100 tasks or one model at 6 processes are the levers. Hours for a different N: N / rate. A single 429 stops the model (`STOP-*` flag); the limiter derates when the observed limits are lower than the phase file.
Ceilings in the drafts: pilot 2,500 (DeepSeek) and 5,000 (gpt-oss), held-out 14,000 and 26,000 (about 1.4 and 1.25 times the largest row). The harness counts every `ledger-*.jsonl` in the phase directory, including the watcher's probe ledgers (Stage C had those): use a separate `phase_dir` per phase and keep probe ledgers out of it.

## 5. Drafts of the run commands (no keys; the human creates the phase files and the key file `~/.e-probe/scads.key`, mode 600; nothing here sends a request)
Files drafted here: `phase-file-DRAFT-{pilot,heldout}-{dsflash,gptoss}.json` (stage "RQ", split, ceilings; the human fills `auth` and `expires` and copies them to `~/.e-probe/rq-{pilot,heldout}-{dsflash,gptoss}.json`), `plan-{pilot,heldout}-DRAFT.json` (driver plans), `pilot-train-tasks-DRAFT.json` (24 train tasks: seeded draw of 8 of the 30 train scenarios, seed 20261214; ids only).

**Development pilot (train tasks), after the lead freezes the modules and builds the train history:**
```
cd /home/omar/Documents/thesis-policy-design
# 0. train history (WS2) -> JSON; the harness refuses a history whose source_split is not "train"
python3 -I -c "import sys,json; sys.path.insert(0,'design/package-v5/tools/rq'); import policy_exposure as P; json.dump(P.build_history('/home/omar/r3-work/aw-root/data'), open('design/package-v5/inputs/rq/ws5/live/history-train.json','w'))"
# 1. offline checks (no AppWorld, no request): split, gate, modules, route
~/r3-work/venv/bin/python design/package-v5/tools/v5_policy.py --check-only --tag chk --arm pol --model deepseek-ai/DeepSeek-V4.1-Flash --base https://llm.scads.ai/v1 \
   --split train --task-file design/package-v5/inputs/rq/ws5/pilot-train-tasks-DRAFT.json --loo-history --history-file design/package-v5/inputs/rq/ws5/live/history-train.json \
   --route-r 0.08 --route-output-weight 4.0 --phase-auth ~/.e-probe/rq-pilot-dsflash.json
# 2. offline test suite (about 4 minutes)
python3 -I design/package-v5/tools/rq/tests/test_harness_policy.py
# 3. plan, then run (both models in parallel; resumable; halts per model on a stop)
python3 -I design/package-v5/tools/rq/run_drive.py plan   design/package-v5/inputs/rq/ws5/plan-pilot-DRAFT.json
python3 -I design/package-v5/tools/rq/run_drive.py run    design/package-v5/inputs/rq/ws5/plan-pilot-DRAFT.json --models dsflash gptoss
python3 -I design/package-v5/tools/rq/run_drive.py status design/package-v5/inputs/rq/ws5/plan-pilot-DRAFT.json
```
**Held-out run (test_challenge), only after the policy modules, the protocol and the task file are frozen and hashed:**
```
# 0. the frozen task file: WS4's sampler reads the id list only; the sha256 goes into the phase files (task_file_sha256) and the plan
python3 -I design/package-v5/tools/rq/eval_sample.py --ids ~/r3-work/aw-root-tn/data/datasets/test_challenge.txt --seed-from <frozen files> --scenarios G --out <frozen task file>   # then convert to {"tasks": [...]} with run_split.make_task_file
sha256sum <frozen task file>
# 1. check (reads id lists and the task file only; refuses dev/train ids, a wrong hash, oracle arms, --mock, --dry-run)
~/r3-work/venv/bin/python design/package-v5/tools/v5_policy.py --check-only --tag chk --arm pol --model openai/gpt-oss-120b --base https://llm.scads.ai/v1 \
   --split test_challenge --task-file <frozen task file> --task-file-sha256 <sha256> --route-r 0.08 --route-output-weight 4.0 --history-file <train history> --phase-auth ~/.e-probe/rq-heldout-gptoss.json
# 2. run
python3 -I design/package-v5/tools/rq/run_drive.py run design/package-v5/inputs/rq/ws5/plan-heldout-DRAFT.json --models dsflash gptoss
```
The driver interleaves arms by chunk of 3 consecutive tasks (arm order rotated), so a run cut short leaves matched tasks. Tags follow `sc{ds|gp}-c1-{arm}-p{pass}-c{chunk}[-rK]` so `tools/stagec_analysis.load` finds them (point `STAGEC_RUNS` at the plan's `runs_root`).
