# Stage 0: what only you can do, in order (lead, 2026-12-06; AUTH-073, INT-T-122)

**Nothing has been sent.** Stage 0 is 9 synthetic requests per model on four university-route models: **36 attempts in all**, 9 per plan, **no retries**. The code refuses to send unless **you** have made the four authorisation files below. Steps 1 and 2 are yours; step 3 sends nothing; the lead then runs step 4 once you say "go" (or you can run it yourself). Work from `/home/omar/Documents/thesis-policy-design` on branch `v5-roadmap`. Run the blocks one at a time.

## Step 1. Put your university key in a private file (hidden input; the lead never sees it)
```
mkdir -p "$HOME/.e-probe" && chmod 700 "$HOME/.e-probe"
read -rs -p "ScaDS key: " K; echo; printf '%s' "$K" > "$HOME/.e-probe/scads.key"; unset K; chmod 600 "$HOME/.e-probe/scads.key"
ls -l "$HOME/.e-probe/scads.key"
```
**Check:** the file shows `-rw-------`. The harness refuses a key file that others can read or one inside the repository. The plans carry the base URL `https://llm.scads.ai/v1` from the October probes; if your endpoint differs, tell the lead before step 3.

## Step 2. Make the four authorisation files (the act the code requires of you)
Each states the AUTH id, the plan hash, the route label, the ceiling (9) and an expiry. The hashes are those in `plans/HASHES.tsv` today; if the lead changes a plan they change and the old file is refused.
```
cat > "$HOME/.e-probe/auth-s0-dsflash.json" <<'EOF'
{"auth": "AUTH-073", "protocol_sha256": "6f88d751f200c3a66fdebcd2955e44a615415a5f7c849bda4f05027c26476232", "request_ceiling": 9, "route_label": "ScaDS-dsflash-stage0", "expires": "2026-12-09"}
EOF
cat > "$HOME/.e-probe/auth-s0-minimax.json" <<'EOF'
{"auth": "AUTH-073", "protocol_sha256": "df7d7db35b17b6eb0719e2b282ad8525ca3cb0769f6e3942e6f582bf8d2dc402", "request_ceiling": 9, "route_label": "ScaDS-minimax-stage0", "expires": "2026-12-09"}
EOF
cat > "$HOME/.e-probe/auth-s0-gptoss.json" <<'EOF'
{"auth": "AUTH-073", "protocol_sha256": "9885884e710c94052d02cbe5a3f0155be7a17a2f825d56e95d284bbbc651ab20", "request_ceiling": 9, "route_label": "ScaDS-gptoss-stage0", "expires": "2026-12-09"}
EOF
cat > "$HOME/.e-probe/auth-s0-glm.json" <<'EOF'
{"auth": "AUTH-073", "protocol_sha256": "54dc195f09d91deaafb79ba419e31da6a5f04d27a3d2d3d4e972ec77dbb2fe30", "request_ceiling": 9, "route_label": "ScaDS-glm-stage0", "expires": "2026-12-09"}
EOF
```
Then `ls -l "$HOME/.e-probe"` should list `scads.key` and four `auth-s0-*.json`.

## Step 3. Check without sending anything
```
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-dsflash.json" python3 -I design/package-v5/tools/e_probe.py check design/package-v5/inputs/e0e1a/plans/s0-dsflash.json --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-minimax.json" python3 -I design/package-v5/tools/e_probe.py check design/package-v5/inputs/e0e1a/plans/s0-minimax.json --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-gptoss.json" python3 -I design/package-v5/tools/e_probe.py check design/package-v5/inputs/e0e1a/plans/s0-gptoss.json --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-glm.json" python3 -I design/package-v5/tools/e_probe.py check design/package-v5/inputs/e0e1a/plans/s0-glm.json --key-file "$HOME/.e-probe/scads.key"
```
**Check:** four lines starting `CHECK OK (no request sent)`, each with ceiling 9 and the pacing (20 s; 40 s for GLM-5.3). A line starting `REFUSED` says what is wrong.

## Step 4. Run (the lead, when you say "go")
Order: DeepSeek, MiniMax, gpt-oss, then GLM-5.3 (known rate limit, last). The ledger folder is `design/package-v5/inputs/e0e1a/stage0/`.
```
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-dsflash.json" python3 -I design/package-v5/tools/e_probe.py run design/package-v5/inputs/e0e1a/plans/s0-dsflash.json --ledger design/package-v5/inputs/e0e1a/stage0/ledger-dsflash.jsonl --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-minimax.json" python3 -I design/package-v5/tools/e_probe.py run design/package-v5/inputs/e0e1a/plans/s0-minimax.json --ledger design/package-v5/inputs/e0e1a/stage0/ledger-minimax.jsonl --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-gptoss.json" python3 -I design/package-v5/tools/e_probe.py run design/package-v5/inputs/e0e1a/plans/s0-gptoss.json --ledger design/package-v5/inputs/e0e1a/stage0/ledger-gptoss.jsonl --key-file "$HOME/.e-probe/scads.key"
E_PROBE_AUTH_FILE="$HOME/.e-probe/auth-s0-glm.json" python3 -I design/package-v5/tools/e_probe.py run design/package-v5/inputs/e0e1a/plans/s0-glm.json --ledger design/package-v5/inputs/e0e1a/stage0/ledger-glm.jsonl --key-file "$HOME/.e-probe/scads.key"
```
Each plan takes a few minutes (9 requests at 20 s or 40 s spacing plus the in-plan gaps). On any HTTP 429 the run stops at once and is not retried. A stopped plan is **not** resumed inside AUTH-073; the lead reports and you decide.

## What you get back
A short report per model (reachability; whether cached and created counts are reported; whether the cache was seen at the stage-0 gap; measured tokens per size class and the per-size scale that brings the classes to about 5k, 20k and 70k tokens), the ledgers, and the lead's decision whether to propose Stage A with boundaries. **Stage A is not authorised by anything above.**
