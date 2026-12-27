#!/bin/bash
# WS21: resumes the paused final test. Works after a restart of the laptop and without a Claude session. Finished runs are never repeated.
#   ws21_resume.sh check    all checks, starts nothing
#   ws21_resume.sh          all checks, then starts the three models; the window must stay open
cd /home/omar/Documents/thesis-policy-design || exit 1
T=design/package-v5/tools/rq; L=design/package-v5/inputs/rq/ws21/live
exec 9> "$L/resume.lock"; flock -n 9 || { echo "The final test is already running. Nothing was started."; exit 1; }
pgrep -f "ws21_run.py run|v5_policy_final.py --model" > /dev/null && { echo "The final test is already running. Nothing was started."; exit 1; }
python3 -I $T/ws21_run.py check || exit 1
python3 -I $T/ws21_pause.py verify || exit 1
[ -r ~/.e-probe/scads.key ] && [ -x ~/r3-work/venv/bin/python ] || { echo "Key file or Python environment missing. Nothing was started."; exit 1; }
c=$(curl -s -m 10 -o /dev/null -w "%{http_code}" https://llm.scads.ai/v1/models); [ "$c" = 000 ] && { echo "The server cannot be reached: please connect the VPN. Nothing was started."; exit 1; }
[ "$(date +%F)" \> 2026-12-31 ] && { echo "The permission ended on 31 December. Nothing was started."; exit 1; }
echo "All checks passed (server answers)."; [ "$1" = check ] && exit 0
for f in "$L"/phase-*/STOP-PAUSE-BY-HUMAN; do [ -e "$f" ] && mv "$f" "$(dirname "$f")/cleared-$(date +%s)-PAUSE-BY-HUMAN"; done
echo "Resumed at $(date). Keep the laptop on, awake and on the VPN."
systemd-inhibit --what=sleep:idle --who="thesis final test" --why="WS21 runs" bash $T/ws21_watch.sh run dsflash glmflash gptoss
