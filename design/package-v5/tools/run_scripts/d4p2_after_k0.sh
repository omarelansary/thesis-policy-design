#!/bin/bash
# AUTH-064: the human's explicit request (K0 held out) has priority over D4 pass 2. Wait until D5's driver reports "D5 DONE" a SECOND time (the first was the end of A1, PS and CA; the second is the end of K0),
# or stops for good, then resume D4 pass 2 (d4p2_resume.sh). It never starts anything while the K0 driver runs.
cd /home/omar/Documents/thesis-policy-design || exit 2
P5=design/package-v5/inputs/pilot/local/d5.progress
while true; do
  if [ "$(grep -c 'D5 DONE' "$P5" 2>/dev/null)" -ge 2 ]; then
    echo "$(date -u +%FT%TZ) K0 held out is done: resuming D4 pass 2" >> design/package-v5/inputs/pilot/local/d4p2.progress
    exec design/package-v5/tools/run_scripts/d4p2_resume.sh
  fi
  if tail -n 3 "$P5" 2>/dev/null | grep -q "STOP PLAN" && ! pgrep -f "run_scripts/d5_plan.sh" >/dev/null; then
    echo "$(date -u +%FT%TZ) the K0 run stopped with a report: D4 pass 2 stays paused; the lead decides" >> design/package-v5/inputs/pilot/local/d4p2.progress
    exit 0
  fi
  sleep 120
done
