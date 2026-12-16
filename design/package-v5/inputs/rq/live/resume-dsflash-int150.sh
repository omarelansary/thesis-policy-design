#!/bin/bash
# INT-T-150: resume DeepSeek at 2026-12-16T13:05:13Z (30 min after the human's answer) at the slow pace (resume6), watchdog handling any DeepSeek 429 (INT-T-149), count from the resume.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live
T0=$(date -d "2026-12-16T13:05:13Z" +%s); while [ "$(date +%s)" -lt "$T0" ]; do sleep 20; done
if pgrep -fa '^python3 -I design/package-v5/tools/rq/run_drive.py run' | grep -q dsflash; then echo "$(date -u +%FT%TZ) INT-T-150 resume: DeepSeek already running; nothing done" >> $L/auto-resume.log; exit 0; fi
rm -f "$L/HOLD-drive-heldout-dsflash.log.json"
for f in $L/phase-heldout-dsflash/STOP-*; do [ -e "$f" ] && mv "$f" "$L/phase-heldout-dsflash/cleared-20261216T1305Z-$(basename $f).json"; done
NOW=$(date -u +%FT%TZ)
python3 -I -c "
import json
p='$L/auto-resume-plans-short429.json'; d=json.load(open(p))
d['drive-heldout-dsflash.log']={'since':'$NOW','max_retry_after':3600,'max_per_hour':3,'source':'INT-T-149 (any DeepSeek 429), count from the INT-T-150 resume'}
json.dump(d,open(p,'w'),indent=1)"
echo "=== scheduled resume (INT-T-150) $NOW, resume6: 1 process, 70 s" >> $L/drive-heldout-dsflash.log
setsid nohup python3 -I design/package-v5/tools/rq/run_drive.py run $L/heldout-dsflash-resume6.json --models dsflash >> $L/drive-heldout-dsflash.log 2>&1 < /dev/null &
echo "$NOW INT-T-150 resume: DeepSeek restarted from resume6" >> $L/auto-resume.log
