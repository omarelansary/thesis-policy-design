#!/bin/bash
# Start or RESUME D4 pass 2 (AUTH-063). Safe to run any number of times, after any interruption (killed process, closed laptop, new network, reboot). It never starts a second copy.
# Usage: design/package-v5/tools/run_scripts/d4p2_resume.sh        (progress: design/package-v5/inputs/pilot/local/d4p2.progress; status: d4p2_status.sh; stop: d4p2_stop.sh)
cd /home/omar/Documents/thesis-policy-design || exit 2
L=design/package-v5/inputs/pilot/local
if pgrep -f "run_scripts/d4p2_plan.sh" > /dev/null || pgrep -f "v5_pilot_scads_glm.py" > /dev/null; then echo "D4 pass 2 is already running (see d4p2_status.sh); nothing started."; exit 0; fi
rm -f $L/D4P2-STOP
# the go-ahead check reads the COMMITTED authorization register (works even if the working copy of ops/AUTHORIZATIONS.md is damaged)
git show HEAD:ops/AUTHORIZATIONS.md > /tmp/d4p2-authz-register.md 2>/dev/null && export MAIN_AUTHZ=/tmp/d4p2-authz-register.md
nohup design/package-v5/tools/run_scripts/d4p2_plan.sh $L/d4p2.progress >> $L/d4p2.stdout 2>&1 &
sleep 3; tail -n 3 $L/d4p2.progress 2>/dev/null | cut -c1-200; echo "D4 pass 2 (re)started in the background. Status: design/package-v5/tools/run_scripts/d4p2_status.sh"
