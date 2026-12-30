#!/bin/bash
# WS32: waits until the university server can be reached (VPN), then resumes the practice runs. Finished task runs are never repeated. Keeps the laptop from falling asleep while it runs (closing the lid still works as set).
cd /home/omar/Documents/thesis-policy-design || exit 1
T=design/package-v5/tools/rq; L=design/package-v5/inputs/rq/ws32/live
exec 9> "$L/resume.lock"; flock -n 9 || { echo "already waiting or running"; exit 1; }
work() {
  for n in $(seq 1 2880); do      # at most eight hours of waiting
    c=$(curl -s -m 8 -o /dev/null -w "%{http_code}" https://llm.scads.ai/v1/models); [ "$c" != 000 ] && break; sleep 10
  done
  [ "$c" = 000 ] && { echo "server not reached in eight hours; nothing was started"; exit 1; }
  while pgrep -f "ws32_run.py run|v5_policy_ws32.py --model" > /dev/null; do sleep 3; done      # the runs that lost the connection end first
  python3 -I $T/ws32_run.py check main || exit 1
  echo "resumed $(date -u +%FT%TZ)"; bash $T/ws32_watch.sh run dsflash glmflash gptoss
}
export -f work; export T L
systemd-inhibit --what=sleep:idle --who="thesis practice runs" --why="WS32 runs" bash -c work
for m in dsflash glmflash gptoss; do tail -n 1 $L/run-run-$m.log; done
