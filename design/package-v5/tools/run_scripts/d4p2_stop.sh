#!/bin/bash
# Stop D4 pass 2 cleanly: it finishes the task in flight (a few minutes), then stops. Resume later with d4p2_resume.sh. (A hard kill is also safe: at most the task in flight is lost.)
cd /home/omar/Documents/thesis-policy-design || exit 2
touch design/package-v5/inputs/pilot/local/D4P2-STOP
echo "stop file set: D4 pass 2 stops after the task in flight. Check: d4p2_status.sh. Resume: d4p2_resume.sh (it removes the stop file)."
