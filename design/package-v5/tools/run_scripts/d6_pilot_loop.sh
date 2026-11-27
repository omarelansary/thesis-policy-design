#!/bin/bash
# D6 pilot loop (AUTH-067): runs the pilot until every (session, condition) is in the results file; after a stop caused by the API (exit 4) it waits 10 minutes and tries again, up to 12 times. A stop file (D6_STOP_FILE) ends it cleanly (exit 9); the request cap (exit 3) ends it.
# Usage: design/package-v5/tools/run_scripts/d6_pilot_loop.sh   (progress: design/package-v5/inputs/pilot/local/d6.progress; stop: touch design/package-v5/inputs/pilot/local/D6-STOP)
cd /home/omar/Documents/thesis-policy-design || exit 2
P=design/package-v5/inputs/pilot/local/d6.progress; export D6_STOP_FILE=${D6_STOP_FILE:-design/package-v5/inputs/pilot/local/D6-STOP}
OUT=${D6_OUT:-design/package-v5/inputs/pilot/local/d6/pilot-atr}
note(){ echo "$(date -u +%FT%TZ) $*" >> $P; }
for try in $(seq 1 12); do
  [ -e "$D6_STOP_FILE" ] && { note "stop file present: stopping before attempt $try"; exit 9; }
  design/package-v5/tools/run_scripts/d6_pilot_run.sh --out $OUT "$@" 2>> $P; rc=$?
  note "attempt $try ended with exit $rc; results so far: $(wc -l < $OUT/results.jsonl 2>/dev/null) of 1136"
  case $rc in 0) note "D6 PILOT DONE"; exit 0;; 9) exit 9;; 3) note "STOP: request cap reached"; exit 3;; 2|6) note "STOP: the runner refused (exit $rc)"; exit $rc;; esac
  sleep 600
done
note "STOP: 12 attempts used"; exit 4
