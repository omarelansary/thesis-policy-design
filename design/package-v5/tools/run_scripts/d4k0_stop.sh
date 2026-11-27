#!/bin/bash
# Stop D4 K0 cleanly: it finishes the task in flight (a few minutes), then stops. Resume later with d4k0_resume.sh. (A hard kill is also safe: at most the task in flight is lost.)
cd /home/omar/Documents/thesis-policy-design || exit 2
touch design/package-v5/inputs/pilot/local/D4K0-STOP
echo "stop file set: D4 K0 stops after the task in flight. Check: d4k0_status.sh. Resume: d4k0_resume.sh (it removes the stop file)."
