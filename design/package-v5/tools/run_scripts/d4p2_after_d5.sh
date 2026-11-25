#!/bin/bash
# AUTH-063: D5 has priority. Wait until D5's driver reports "D5 DONE" (or D5 stops for good), then resume D4 pass 2 (d4p2_resume.sh). Safe to run once; it never starts anything while D5 is running.
# It only waits and then calls the resume command, which refuses to start a second copy. Stop it with: pkill -f d4p2_after_d5.sh   (from outside this file's own command line)
cd /home/omar/Documents/thesis-policy-design || exit 2
P5=design/package-v5/inputs/pilot/local/d5.progress
while true; do
  if grep -q "D5 DONE" "$P5" 2>/dev/null; then
    echo "$(date -u +%FT%TZ) D5 is done: resuming D4 pass 2" >> design/package-v5/inputs/pilot/local/d4p2.progress
    exec design/package-v5/tools/run_scripts/d4p2_resume.sh
  fi
  if grep -q "STOP PLAN" "$P5" 2>/dev/null && ! pgrep -f "run_scripts/d5_plan.sh" >/dev/null; then
    echo "$(date -u +%FT%TZ) D5 stopped with a report (not resumed here): D4 pass 2 stays paused; the lead decides" >> design/package-v5/inputs/pilot/local/d4p2.progress
    exit 0
  fi
  sleep 120
done
