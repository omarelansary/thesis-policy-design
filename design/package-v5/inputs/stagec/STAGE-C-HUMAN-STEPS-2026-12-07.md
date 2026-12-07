# Stage C: what only you can do (lead, 2026-12-07; AUTH-076, INT-T-126)

**Nothing has been sent.** The code refuses to send unless **you** have made the two phase files below; the key file from Stage 0 is reused. Two acts are yours (step 1 check, step 2 files); step 3 sends nothing; then you tell the lead "go" and the lead proceeds alone within the boundaries (C0, the gate, C1).

## What you are authorising by making the files (all fields can be changed by you before you save the file)
- DeepSeek-V4.1-Flash: **at most 10,700 attempts**; gpt-oss-120b: **at most 11,200** (21,900 in all), through **2026-12-11** (the last valid day), on `https://llm.scads.ai/v1` only.
- Rates (the lead's proposal, below the limits measured on 2026-11-16 of 60 and 20 requests/min, 6 and 4 parallel, 10,000 and 4,000 output tokens/min): DeepSeek 40 requests/min, 3 in flight, 6,000 output tokens/min, at least 1.5 s between any two sends; gpt-oss 12 requests/min, 3 in flight, 2,400 output tokens/min, at least 5 s between any two sends; at most 3 processes per model; at least 8 s between two requests of one process.
- Enforced in code across **all** processes of a model: the ceiling counts every attempt, AppWorld's own retries included (tested with three racing processes and with an HTTP 500 and its retry); an HTTP 429 writes a stop flag, nothing is retried by the harness, every process of that model stops.
- Not in the files and not authorised: money, other models or routes, confirmatory studies.

## Step 1. Check the key file from Stage 0 is still there (nothing to type if it is)
```
ls -l "$HOME/.e-probe/scads.key"
```
**Check:** `-rw-------`. If it is missing, make it again as in `inputs/e0e1a/STAGE0-AUTHORISATION-STEPS-FOR-THE-HUMAN-2026-12-06.md`, step 1.

## Step 2. Make the two phase files
```
cat > "$HOME/.e-probe/phaseC-dsflash.json" <<'EOF2'
{"auth": "AUTH-076", "stage": "C", "phase": true, "expires": "2026-12-11", "base_url": "https://llm.scads.ai/v1", "model": "deepseek-ai/DeepSeek-V4.1-Flash", "arms": ["a1", "ta", "a1s", "a1sp", "ks", "k0", "h"], "request_ceiling": 10700, "min_interval_floor_s": 8, "max_processes": 3, "max_requests_per_min": 40, "max_parallel": 3, "out_tokens_per_min": 6000, "aggregate_min_interval_s": 1.5, "phase_dir": "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/stagec/phase-dsflash"}
EOF2
cat > "$HOME/.e-probe/phaseC-gptoss.json" <<'EOF2'
{"auth": "AUTH-076", "stage": "C", "phase": true, "expires": "2026-12-11", "base_url": "https://llm.scads.ai/v1", "model": "openai/gpt-oss-120b", "arms": ["a1", "ta", "a1s", "a1sp", "ks", "k0", "h"], "request_ceiling": 11200, "min_interval_floor_s": 8, "max_processes": 3, "max_requests_per_min": 12, "max_parallel": 3, "out_tokens_per_min": 2400, "aggregate_min_interval_s": 5.0, "phase_dir": "/home/omar/Documents/thesis-policy-design/design/package-v5/inputs/stagec/phase-gptoss"}
EOF2
chmod 600 "$HOME/.e-probe/phaseC-dsflash.json" "$HOME/.e-probe/phaseC-gptoss.json"
```
(`ks` is the harness name of the X0 arm.)

## Step 3. Check without sending anything
```
python3 -I design/package-v5/tools/stagec_drive.py check dsflash
python3 -I design/package-v5/tools/stagec_drive.py check gptoss
```
**Check:** two lines starting `CHECK OK (no request sent)` with the ceilings and rates above. A line starting `REFUSED` says what is wrong (for example an expired date or a key file that others can read).

## Step 4. Say "go"
Then the lead, alone: starts C0 on both models in parallel (about 470 attempts each; the first responses' rate-limit headers are recorded), reads the C0 report against the declared criteria (operation and validity; **no exclusion on six tasks' accuracy**), starts C1 automatically when they hold, and reports to you at each chunk boundary in a few lines (progress, measured requests per task-pass, the projection and the unplanned-attempt rules, any stop). The lead brings a decision to you, and does not narrow the programme, if: the quota cannot support the base grid before the expiry (projected finish later than the expiry minus 6 hours), a total quota below the programme appears, a 429 recurs after the one allowed resume, a model disappears, or a validity criterion fails in a way that cannot be repaired.

## To stop at any time
Create a file named `STOP-manual` in a model's phase directory (`touch design/package-v5/inputs/stagec/phase-dsflash/STOP-manual`): every process of that model refuses to send its next request and ends. Or delete the phase file: nothing new starts. At the end of the phase, empty or delete the key file as you did after Stage A.
