#!/bin/bash
# Stop D5 cleanly: it finishes the task in flight (a few minutes), then stops. Resume later with d5_resume.sh. (A hard kill is also safe: at most the task in flight is lost.)
cd /home/omar/Documents/thesis-policy-design || exit 2
touch design/package-v5/inputs/pilot/local/D5-STOP
echo "stop file set: D5 stops after the task in flight. Check: d5_status.sh. Resume: d5_resume.sh (it removes the stop file)."
