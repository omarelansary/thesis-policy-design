#!/bin/bash
# Lead's decision (restart cap is the lead's rule; the human's 429 rule was not reached: 2 DeepSeek 429s in the hour): resume DeepSeek at 2026-12-16T20:02:50Z on resume8, same rules.
cd /home/omar/Documents/thesis-policy-design || exit 1
L=design/package-v5/inputs/rq/live
T0=$(date -d "2026-12-16T20:02:50Z" +%s); while [ "$(date +%s)" -lt "$T0" ]; do sleep 20; done
if pgrep -fa '^python3 -I design/package-v5/tools/rq/run_drive.py run' | grep -q dsflash; then echo "$(date -u +%FT%TZ) lead resume: DeepSeek already running; nothing done" >> $L/auto-resume.log; exit 0; fi
rm -f "$L/HOLD-drive-heldout-dsflash.log.json"
for f in $L/phase-heldout-dsflash/STOP-*; do [ -e "$f" ] && mv "$f" "$L/phase-heldout-dsflash/cleared-20261216T2002Z-$(basename $f).json"; done
NOW=$(date -u +%FT%TZ)
echo "=== resume by the lead after the restart cap (2 DeepSeek 429s in the hour, 19:27:56Z and 19:30:56Z) $NOW, resume8" >> $L/drive-heldout-dsflash.log
setsid nohup python3 -I design/package-v5/tools/rq/run_drive.py run $L/heldout-dsflash-resume8.json --models dsflash >> $L/drive-heldout-dsflash.log 2>&1 < /dev/null &
echo "$NOW lead resume: DeepSeek restarted from resume8 after the restart-cap hold" >> $L/auto-resume.log
