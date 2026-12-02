#!/bin/bash
# D6 agent, P-B: runs the note pilot until every cell is done; after exit 4 (API stop) or 5 (cells missing) it waits 20 minutes and tries again, up to 30 times, BUT a 403 ends it at once (protocol: stop on 403).
# Usage: design/package-v5/tools/d6c_loop.sh TAG MODEL INTERVAL [extra driver args]     progress: inputs/pilot/local/d6a/TAG.progress   stop: touch inputs/pilot/local/d6a/TAG-STOP
TAG=$1; MODEL=$2; INT=$3; shift 3
cd /home/omar/Documents/thesis-d6 || exit 2
L=design/package-v5/inputs/pilot/local/d6a; P=$L/$TAG.progress; export D6_STOP_FILE=$L/$TAG-STOP; OUT=$L/${D6R2_DIR:-r2pc}/$TAG
note(){ echo "$(date -u +%FT%TZ) $*" >> $P; }
for try in $(seq 1 30); do
  [ -e "$D6_STOP_FILE" ] && { note "stop file present: stopping before attempt $try"; exit 9; }
  design/package-v5/tools/d6r2_run.sh $TAG --out $OUT --model $MODEL --min-interval $INT "$@" 2>> $P; rc=$?
  note "attempt $try ended with exit $rc; result rows so far: $(wc -l < $OUT/results.jsonl 2>/dev/null); notes: $(wc -l < $OUT/notes.jsonl 2>/dev/null); requests: $(wc -l < $OUT/requests.log 2>/dev/null)"
  case $rc in 0) note "DONE $TAG"; exit 0;; 9) exit 9;; 3) note "STOP: request cap reached"; exit 3;; 2|6) note "STOP: the runner refused (exit $rc)"; exit $rc;; esac
  tail -n 4 $P | grep -q "PermissionDeniedError 403" && { note "STOP: 403, as the protocol says; no retry"; exit 4; }
  sleep ${D6R2_WAIT:-1200}
done
note "STOP: 30 attempts used"; exit 4
