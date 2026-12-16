#!/bin/bash
# INT-T-148: when the slow DeepSeek driver (resume6) halts gracefully at its plan ceiling (after chunk c55), start resume5 (3 processes, 16 s)
# and point the watchdog back at resume5. Acts only on that halt; any other halt is left to the watchdog and the lead.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live
while true; do
  sleep 30
  last=$(tail -1 $L/drive-heldout-dsflash.log)
  pgrep -fa '^python3 -I design/package-v5/tools/rq/run_drive.py run' | grep -q dsflash && continue
  case "$last" in *"driver finished: halted: ceiling:"*"11604"*) ;; *) continue;; esac
  ls $L/phase-heldout-dsflash/STOP-* >/dev/null 2>&1 && { echo "$(date -u +%FT%TZ) switch resume6->5: STOP flag present; left to the lead" >> $L/auto-resume.log; exit 0; }
  [ -e "$L/HOLD-drive-heldout-dsflash.log.json" ] && { echo "$(date -u +%FT%TZ) switch resume6->5: hold present; left to the lead" >> $L/auto-resume.log; exit 0; }
  python3 -I -c "
import json
p='$L/auto-resume-plans.json'; d=json.load(open(p)); d['drive-heldout-dsflash.log']='design/package-v5/inputs/rq/live/heldout-dsflash-resume5.json'; json.dump(d,open(p,'w'),indent=1)"
  NOW=$(date -u +%FT%TZ)
  echo "=== switch to resume5 after the slow c55 phase (INT-T-148) $NOW" >> $L/drive-heldout-dsflash.log
  setsid nohup python3 -I design/package-v5/tools/rq/run_drive.py run $L/heldout-dsflash-resume5.json --models dsflash >> $L/drive-heldout-dsflash.log 2>&1 < /dev/null &
  echo "$NOW switch resume6->5: DeepSeek restarted from resume5 (INT-T-148)" >> $L/auto-resume.log
  exit 0
done
