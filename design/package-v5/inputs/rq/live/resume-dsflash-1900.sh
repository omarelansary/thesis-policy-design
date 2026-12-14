#!/bin/bash
# INT-T-142: resume DeepSeek at 19:00 UTC (3 processes, 16 s; plan resume4) if it is still stopped by a 429 flag and not running.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live
T0=$(date -d "2026-12-14T19:00:00Z" +%s); while [ "$(date +%s)" -lt "$T0" ]; do sleep 30; done
if pgrep -fa '^python3 -I design/package-v5/tools/rq/run_drive.py run' | grep -q dsflash; then echo "$(date -u +%FT%TZ) 19:00 resume: DeepSeek already running; nothing done" >> $L/auto-resume.log; exit 0; fi
for f in $L/phase-heldout-dsflash/STOP-*; do [ -e "$f" ] && mv "$f" "$L/phase-heldout-dsflash/cleared-20261214T1900Z-$(basename $f).json"; done
echo "=== scheduled resume (INT-T-142) $(date -u +%FT%TZ), resume4: 3 processes, 16 s" >> $L/drive-heldout-dsflash.log
setsid nohup python3 -I design/package-v5/tools/rq/run_drive.py run $L/heldout-dsflash-resume4.json --models dsflash >> $L/drive-heldout-dsflash.log 2>&1 < /dev/null &
echo "$(date -u +%FT%TZ) 19:00 resume: DeepSeek restarted from resume4 (INT-T-142)" >> $L/auto-resume.log
