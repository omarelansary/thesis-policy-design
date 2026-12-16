#!/bin/bash
# INT-T-147: resume DeepSeek at 06:00 UTC 2026-12-16 (plan resume5: 3 processes, 16 s) if it is not running; restore the watchdog's short-retry rule (INT-T-141) counting from the resume.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live
T0=$(date -d "2026-12-16T06:00:00Z" +%s); while [ "$(date +%s)" -lt "$T0" ]; do sleep 30; done
if pgrep -fa '^python3 -I design/package-v5/tools/rq/run_drive.py run' | grep -q dsflash; then echo "$(date -u +%FT%TZ) 06:00 resume: DeepSeek already running; nothing done" >> $L/auto-resume.log; exit 0; fi
rm -f "$L/HOLD-drive-heldout-dsflash.log.json"  # the human decided (INT-T-147)
for f in $L/phase-heldout-dsflash/STOP-*; do [ -e "$f" ] && mv "$f" "$L/phase-heldout-dsflash/cleared-20261216T0600Z-$(basename $f).json"; done
NOW=$(date -u +%FT%TZ)
python3 -I -c "
import json,sys
p='$L/auto-resume-plans-short429.json'; d=json.load(open(p))
d['drive-heldout-dsflash.log']={'since':'$NOW','max_retry_after':10,'max_per_hour':3,'source':'INT-T-141, restored by INT-T-147'}
json.dump(d,open(p,'w'),indent=1)"
echo "=== scheduled resume (INT-T-147) $NOW, resume5: 3 processes, 16 s" >> $L/drive-heldout-dsflash.log
setsid nohup python3 -I design/package-v5/tools/rq/run_drive.py run $L/heldout-dsflash-resume5.json --models dsflash >> $L/drive-heldout-dsflash.log 2>&1 < /dev/null &
echo "$NOW 06:00 resume: DeepSeek restarted from resume5 (INT-T-147)" >> $L/auto-resume.log
